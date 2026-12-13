/**
 * Turn the chat's message list into the "history" the API expects, so Brew Buddy
 * understands follow-up questions ("how much is it?", or an order number after it asked
 * for one).
 *
 * - Leaves out the welcome message (it is not part of the conversation) and error
 *   bubbles (they were never answers from Brew Buddy).
 * - Maps our 'bot' role to the API's 'assistant'.
 * - Keeps only the last `max` messages: the server cuts to the same limit anyway, and
 *   sending less keeps the request small.
 */
export function buildHistory(messages, max) {
  return messages
    .filter((m) => !m.isWelcome && !m.isError)
    .map((m) => ({ role: m.role === 'bot' ? 'assistant' : 'user', content: m.text }))
    .slice(-max)
}
