import { useChatContext } from '../../context/ChatContext'
import { CloseIcon, CupIcon } from '../Icons'

/** Round button in the corner that opens and closes the chat panel. */
export function ChatLauncher() {
  const { isOpen, toggle, hasUnread } = useChatContext()

  return (
    <button
      type="button"
      className={`chat-launcher ${isOpen ? 'is-open' : ''}`}
      onClick={toggle}
      aria-expanded={isOpen}
      aria-controls="brew-buddy-panel"
      aria-label={isOpen ? 'Close Brew Buddy chat' : 'Open Brew Buddy chat'}
    >
      <span className="chat-launcher__icon chat-launcher__icon--cup"><CupIcon /></span>
      <span className="chat-launcher__icon chat-launcher__icon--close"><CloseIcon /></span>
      {hasUnread && !isOpen && <span className="chat-launcher__dot" aria-label="New reply" />}
    </button>
  )
}
