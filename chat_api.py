"""chat_api.py: Flask API for the Brew Buddy chat widget.

POST /api/chat  {"message": "...", "history": [{"role": "user"|"assistant", "content": "..."}]}
                ->  {"answer": "..."}
Runs the IMPROVED pipeline (improved.py). Customer-facing only: the response has
the answer text and nothing else (no tokens, model names or KB ids).

"history" (optional) is the earlier part of the chat, oldest first, so follow-up
questions make sense. The server keeps no chat state: the browser sends it. That means
a user can only change their OWN chat's history; the safety rules still run on every
request, and a faked hand-over message only triggers a harmless fixed reply.

If frontend/dist exists (after `npm run build`), the widget is served at "/" too,
so the whole app runs from this one command.
"""

import logging
import os

from flask import Flask, jsonify, request, send_from_directory

from brewbuddy import config
from brewbuddy.llm import RateLimitError
from improved import BrewBuddy

FRONTEND_DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend", "dist")

# Friendly messages for the customer. Details go to the server log, never to the UI.
BUSY_REPLY = "Brew Buddy is a little busy right now. Please try again in a minute."
ERROR_REPLY = "Sorry, something went wrong on our side. Please try again, or contact our support team."

app = Flask(__name__, static_folder=None)
# Built once: loads the KB index and opens the shared SQLite answer cache.
bot = BrewBuddy(cache_path=config.CACHE_DB_PATH)
log = logging.getLogger("chat_api")


HISTORY_ROLES = {"user", "assistant"}


def clean_history(raw) -> list[dict] | None:
    """Validate the history sent by the browser and trim it to our limits.

    Returns None if it is malformed (wrong types or roles). Otherwise keeps only the
    last CHAT_HISTORY_MAX_MESSAGES messages, each cut to CHAT_HISTORY_MAX_CHARS, so one
    request can never add more than a fixed number of input tokens.
    """
    if raw is None:
        return []
    if not isinstance(raw, list):
        return None
    cleaned = []
    for m in raw:
        if (not isinstance(m, dict) or m.get("role") not in HISTORY_ROLES
                or not isinstance(m.get("content"), str)):
            return None
        if m["content"].strip():  # skip empty messages instead of rejecting the request
            cleaned.append({"role": m["role"], "content": m["content"].strip()[: config.CHAT_HISTORY_MAX_CHARS]})
    return cleaned[-config.CHAT_HISTORY_MAX_MESSAGES:]


@app.post("/api/chat")
def chat():
    """Answer one customer message (with the earlier chat as context)."""
    data = request.get_json(silent=True) or {}
    message = data.get("message")
    if not isinstance(message, str) or not message.strip():
        return jsonify(error="Please type a question."), 400
    if len(message) > config.CHAT_MAX_CHARS:
        return jsonify(error=f"Please keep your message under {config.CHAT_MAX_CHARS} characters."), 400
    history = clean_history(data.get("history"))
    if history is None:
        return jsonify(error="Sorry, something went wrong with this chat. Please start over."), 400

    try:
        result = bot.answer(message.strip(), history)
    except RateLimitError:
        # Our LLM client already retried a few times; don't make the customer wait longer.
        return jsonify(error=BUSY_REPLY), 503
    except Exception:  # noqa: BLE001 - any failure must reach the customer as a polite message
        log.exception("chat request failed")
        return jsonify(error=ERROR_REPLY), 500
    return jsonify(answer=result["answer"])


@app.get("/api/health")
def health():
    return jsonify(status="ok")


@app.get("/")
@app.get("/<path:path>")
def frontend(path: str = "index.html"):
    """Serve the built React app (only if `npm run build` has been run)."""
    if not os.path.isdir(FRONTEND_DIST):
        return ("Frontend not built. Run `npm run build` in frontend/, "
                "or use `npm run dev` and open http://localhost:5173"), 404
    if not os.path.isfile(os.path.join(FRONTEND_DIST, path)):
        path = "index.html"
    return send_from_directory(FRONTEND_DIST, path)


if __name__ == "__main__":
    # debug=False: the debug reloader would build the bot twice and can expose a console.
    app.run(host="127.0.0.1", port=config.CHAT_API_PORT, debug=False)
