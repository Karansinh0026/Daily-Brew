import { useEffect, useRef, useState } from 'react'
import { CHAR_COUNTER_FROM, CHAT_MAX_CHARS } from '../../config'
import { useChatContext } from '../../context/ChatContext'
import { SendIcon } from '../Icons'

/**
 * Message box. Enter sends, Shift+Enter adds a new line.
 * Nothing is sent while typing: a request goes out only on Send / Enter.
 */
export function ChatInput() {
  const { send, isLoading, isOpen } = useChatContext()
  const [text, setText] = useState('')
  const inputRef = useRef(null)

  // Put the cursor in the box when the panel opens.
  useEffect(() => {
    if (isOpen) inputRef.current?.focus()
  }, [isOpen])

  // Grow the textarea with its content, up to the max height set in CSS.
  useEffect(() => {
    const el = inputRef.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = `${el.scrollHeight}px`
  }, [text])

  const canSend = text.trim().length > 0 && !isLoading

  const submit = (e) => {
    e.preventDefault()
    if (!canSend) return
    send(text)
    setText('')
  }

  const onKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) submit(e)
  }

  return (
    <form className="chat-input" onSubmit={submit}>
      <label htmlFor="brew-buddy-input" className="visually-hidden">Type your question</label>
      <textarea
        id="brew-buddy-input"
        ref={inputRef}
        className="chat-input__box"
        rows={1}
        value={text}
        maxLength={CHAT_MAX_CHARS}
        placeholder="Ask about brewing, storage, offers…"
        onChange={(e) => setText(e.target.value)}
        onKeyDown={onKeyDown}
      />
      {text.length >= CHAR_COUNTER_FROM && (
        <span className="chat-input__count" aria-live="polite">{text.length}/{CHAT_MAX_CHARS}</span>
      )}
      <button type="submit" className="chat-input__send" disabled={!canSend} aria-label="Send message">
        <SendIcon />
      </button>
    </form>
  )
}
