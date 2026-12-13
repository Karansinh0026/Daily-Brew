import { useEffect, useRef } from 'react'
import { useChatContext } from '../../context/ChatContext'
import { MessageBubble } from './MessageBubble'
import { TypingIndicator } from './TypingIndicator'

/** Scrollable list of messages; keeps the newest message in view. */
export function MessageList() {
  const { messages, isLoading, isOpen } = useChatContext()
  const listRef = useRef(null)

  // Scroll the LIST (not the page) to the bottom when a message arrives,
  // when typing starts, or when the panel opens. scrollIntoView() would also
  // scroll the page behind the widget, so we set the list's own scroll position.
  useEffect(() => {
    const el = listRef.current
    if (el) el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' })
  }, [messages.length, isLoading, isOpen])

  return (
    // role="log" + aria-live: screen readers announce new replies as they arrive.
    <div ref={listRef} className="message-list" role="log" aria-live="polite" aria-label="Conversation">
      {messages.map((m) => <MessageBubble key={m.id} message={m} />)}
      {isLoading && <TypingIndicator />}
    </div>
  )
}
