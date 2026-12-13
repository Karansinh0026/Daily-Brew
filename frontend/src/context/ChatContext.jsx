import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'
import { useChat } from '../hooks/useChat'

const ChatContext = createContext(null)

/**
 * Shares the chat with the whole page, so any section can open the widget
 * or ask Brew Buddy a question (e.g. the "Ask Brew Buddy" buttons on topic cards).
 */
export function ChatProvider({ children }) {
  const chat = useChat()
  const [isOpen, setIsOpen] = useState(false)
  const [hasUnread, setHasUnread] = useState(false)
  const seenCount = useRef(chat.messages.length)

  // Show an "unread" dot on the launcher if a reply arrives while the panel is closed.
  useEffect(() => {
    if (isOpen) {
      seenCount.current = chat.messages.length
      setHasUnread(false)
    } else if (chat.messages.length > seenCount.current) {
      setHasUnread(true)
    }
  }, [isOpen, chat.messages.length])

  const open = useCallback(() => setIsOpen(true), [])
  const close = useCallback(() => setIsOpen(false), [])
  const toggle = useCallback(() => setIsOpen((v) => !v), [])

  /** Open the panel and send a question in one step (only on a user click). */
  const ask = useCallback((question) => {
    setIsOpen(true)
    chat.send(question)
  }, [chat])

  const value = { ...chat, isOpen, hasUnread, open, close, toggle, ask }
  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>
}

export function useChatContext() {
  const ctx = useContext(ChatContext)
  if (!ctx) throw new Error('useChatContext must be used inside <ChatProvider>')
  return ctx
}
