import { useEffect } from 'react'
import { useChatContext } from '../../context/ChatContext'
import { ChatHeader } from './ChatHeader'
import { ChatInput } from './ChatInput'
import { MessageList } from './MessageList'
import { SuggestionChips } from './SuggestionChips'

/** The chat window: header, scrollable messages, suggestions and the input box. */
export function ChatPanel() {
  const { isOpen, close, messages } = useChatContext()

  // Escape closes the panel (keyboard users).
  useEffect(() => {
    if (!isOpen) return
    const onKey = (e) => e.key === 'Escape' && close()
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [isOpen, close])

  // Only the welcome message so far -> offer one-tap suggestions.
  const showSuggestions = messages.length === 1

  return (
    <section
      id="brew-buddy-panel"
      className={`chat-panel ${isOpen ? 'is-open' : ''}`}
      role="dialog"
      aria-label="Brew Buddy chat"
      aria-hidden={!isOpen}
      // inert: when closed, nothing inside can be focused or clicked.
      inert={!isOpen}
    >
      <ChatHeader />
      <MessageList />
      {showSuggestions && <SuggestionChips />}
      <ChatInput />
    </section>
  )
}
