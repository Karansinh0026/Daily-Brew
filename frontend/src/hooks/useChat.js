import { useCallback, useRef, useState } from 'react'
import { askBrewBuddy } from '../api/chatApi'
import { CHAT_HISTORY_MAX_MESSAGES } from '../config'
import { WELCOME_MESSAGE } from '../data/content'
import { buildHistory } from '../lib/chatHistory'

let nextId = 1
const makeMessage = (role, text, extra = {}) => ({
  id: nextId++,
  role, // 'user' | 'bot'
  text,
  time: new Date(),
  ...extra,
})
// isWelcome: the greeting is not part of the conversation, so it is never sent as history.
const welcomeList = () => [makeMessage('bot', WELCOME_MESSAGE, { isWelcome: true })]

/** Chat state: the message list, a loading flag, send(), a manual retry and reset(). */
export function useChat() {
  const [messages, setMessages] = useState(welcomeList)
  const [isLoading, setIsLoading] = useState(false)
  // A ref (not state) so send() always sees the latest value without re-creating itself.
  const busyRef = useRef(false)
  // Same idea for the messages: send() needs the current chat to build the history.
  const messagesRef = useRef(messages)
  messagesRef.current = messages

  const send = useCallback(async (rawText) => {
    const text = rawText.trim()
    // One request at a time: ignore extra clicks while waiting for an answer.
    if (!text || busyRef.current) return
    busyRef.current = true
    setIsLoading(true)
    // The earlier chat, built BEFORE adding the new question (the question is sent separately).
    const history = buildHistory(messagesRef.current, CHAT_HISTORY_MAX_MESSAGES)
    setMessages((prev) => [...prev, makeMessage('user', text)])

    try {
      const answer = await askBrewBuddy(text, history)
      setMessages((prev) => [...prev, makeMessage('bot', answer)])
    } catch (err) {
      // Keep the failed question so the user can retry it with one click.
      setMessages((prev) => [...prev, makeMessage('bot', err.message, { isError: true, retryText: text })])
    } finally {
      busyRef.current = false
      setIsLoading(false)
    }
  }, [])

  /** Retry a failed question: remove the error bubble and its question, then send again. */
  const retry = useCallback((errorMessage) => {
    if (busyRef.current) return
    const prev = messagesRef.current
    const i = prev.findIndex((m) => m.id === errorMessage.id)
    if (i > 0) {
      const remaining = [...prev.slice(0, i - 1), ...prev.slice(i + 1)]
      // Update the ref now so send() builds the history without the failed pair.
      messagesRef.current = remaining
      setMessages(remaining)
    }
    send(errorMessage.retryText)
  }, [send])

  /** Start a new chat: back to the welcome message, so no earlier context is sent. */
  const reset = useCallback(() => {
    if (busyRef.current) return
    setMessages(welcomeList())
  }, [])

  return { messages, isLoading, send, retry, reset }
}
