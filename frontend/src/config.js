// Keep in sync with CHAT_MAX_CHARS in brewbuddy/config.py (the server enforces it too).
export const CHAT_MAX_CHARS = 500

// Keep in sync with CHAT_HISTORY_MAX_MESSAGES in brewbuddy/config.py: how many earlier
// messages are sent with each question so follow-ups make sense (the server trims too).
export const CHAT_HISTORY_MAX_MESSAGES = 6

// Show the character counter once the message gets close to the limit.
export const CHAR_COUNTER_FROM = 400

// The server may retry a rate-limited call a few times before answering,
// so allow generous time before giving up on one request.
export const REQUEST_TIMEOUT_MS = 90_000
