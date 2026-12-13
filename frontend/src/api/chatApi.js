import { REQUEST_TIMEOUT_MS } from '../config'

const FALLBACK_ERROR = 'Sorry, I could not reach Brew Buddy. Please check your connection and try again.'

/**
 * Send one customer message to the Flask API and return the answer text.
 * `history` is the earlier chat ([{role: 'user'|'assistant', content}], oldest first),
 * so follow-up questions make sense. Called only when the user presses Send (never per
 * keystroke), and never retried automatically: a retry is always the user's choice.
 */
export async function askBrewBuddy(message, history = []) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS)

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, history }),
      signal: controller.signal,
    })
    // The server always replies with JSON: {answer} on success, {error} otherwise.
    const data = await res.json().catch(() => ({}))
    if (!res.ok || typeof data.answer !== 'string') {
      throw new Error(data.error || FALLBACK_ERROR)
    }
    return data.answer
  } catch (err) {
    if (err.name === 'AbortError') {
      throw new Error('Brew Buddy is taking too long to reply. Please try again.')
    }
    // Network failures (server down) come through as a TypeError from fetch.
    throw new Error(err instanceof TypeError ? FALLBACK_ERROR : err.message)
  } finally {
    clearTimeout(timer)
  }
}
