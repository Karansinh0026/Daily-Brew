"""Shared answer cache (SQLite): if customer B asks what customer A already asked,
B gets A's answer with no LLM call.

"Same question" = the same set of meaningful words after our tokenizer (lowercase,
stopwords removed, simple stemming, word order ignored). So "How do I make cold
brew at home?" and "how to make cold brew at home" share one entry, but
"Is shipping free?" and "Is shipping not free?" do not ("not" is kept).

Safety: messages with personal data (emails, phone numbers, order/AWB ids) are never
stored or looked up. The pipeline (improved.py) additionally never caches medical
questions, complaints or order-status hand-overs.
"""

import hashlib
import os
import re
import sqlite3
import threading
import time
from contextlib import contextmanager

from brewbuddy import config
from brewbuddy.retrieval import tokenize

SECONDS_PER_DAY = 86_400

PERSONAL_DATA_PATTERNS = [
    r"[\w.+-]+@[\w-]+\.[\w.]+",   # email address
    r"\b[a-z]{2,4}\d{4,}\b",      # order / AWB ids like DB10231, DL883201
    r"\d{5,}",                    # phone numbers, pin codes, other long numbers
]


def contains_personal_data(text: str) -> bool:
    """True if the message looks like it carries a customer's personal details."""
    t = text.lower()
    return any(re.search(p, t) for p in PERSONAL_DATA_PATTERNS)


def cache_key(question: str) -> str:
    """Order-independent key built from the question's meaningful words."""
    return " ".join(sorted(set(tokenize(question))))


def make_version(*parts: str) -> str:
    """Short fingerprint of everything that shapes an answer (KB text, prompt, models).

    Stored with each answer; when any part changes, old answers stop matching.
    """
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()[:12]


class SqliteAnswerCache:
    """Answer cache in a SQLite file, shared by every request and kept across restarts."""

    def __init__(self, path: str = config.CACHE_DB_PATH, version: str = "",
                 max_entries: int = config.CACHE_MAX_ENTRIES,
                 ttl_days: float = config.CACHE_TTL_DAYS, clock=time.time):
        self.path = path
        self.version = version
        self.max_entries = max_entries
        self.ttl_s = ttl_days * SECONDS_PER_DAY
        self.clock = clock  # injectable so tests can fake "a week later"
        # ":memory:" (eval runs, tests): every new connection would be a NEW empty
        # database, so keep one connection and guard it with a lock.
        self._memory_conn = None
        self._lock = threading.Lock()
        if path == ":memory:":
            self._memory_conn = sqlite3.connect(":memory:", check_same_thread=False)
        elif os.path.dirname(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)

        with self._connection() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS answers (
                key TEXT PRIMARY KEY, question TEXT NOT NULL, answer TEXT NOT NULL,
                version TEXT NOT NULL, created_at REAL NOT NULL, hits INTEGER NOT NULL DEFAULT 0)""")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_answers_created ON answers (created_at)")
            # Answers made with an older KB/prompt can never be served again: drop them.
            conn.execute("DELETE FROM answers WHERE version != ?", (self.version,))

    @contextmanager
    def _connection(self):
        """One short-lived connection per operation (safe with Flask's threads)."""
        if self._memory_conn is not None:
            with self._lock, self._memory_conn:
                yield self._memory_conn
            return
        conn = sqlite3.connect(self.path, timeout=5)
        try:
            with conn:  # commits on success, rolls back on error
                yield conn
        finally:
            conn.close()

    def get(self, question: str) -> str | None:
        """Return a stored answer for the same question, or None."""
        key = cache_key(question)
        # An empty key (only punctuation/stopwords) must never match another message.
        if not key or contains_personal_data(question):
            return None
        oldest_allowed = self.clock() - self.ttl_s
        with self._connection() as conn:
            row = conn.execute(
                "SELECT answer FROM answers WHERE key = ? AND version = ? AND created_at >= ?",
                (key, self.version, oldest_allowed),
            ).fetchone()
            if row:
                conn.execute("UPDATE answers SET hits = hits + 1 WHERE key = ?", (key,))
        return row[0] if row else None

    def put(self, question: str, answer: str) -> None:
        """Store an answer (replacing any older one for the same key), then trim to max size."""
        key = cache_key(question)
        if not key or contains_personal_data(question):
            return
        with self._connection() as conn:
            conn.execute(
                """INSERT INTO answers (key, question, answer, version, created_at, hits)
                   VALUES (?, ?, ?, ?, ?, 0)
                   ON CONFLICT(key) DO UPDATE SET question = excluded.question,
                       answer = excluded.answer, version = excluded.version,
                       created_at = excluded.created_at, hits = 0""",
                (key, question, answer, self.version, self.clock()),
            )
            # Keep only the newest max_entries answers.
            conn.execute(
                "DELETE FROM answers WHERE key NOT IN "
                "(SELECT key FROM answers ORDER BY created_at DESC LIMIT ?)",
                (self.max_entries,),
            )

    def count(self) -> int:
        """Number of stored answers (for tests and checks)."""
        with self._connection() as conn:
            return conn.execute("SELECT COUNT(*) FROM answers").fetchone()[0]
