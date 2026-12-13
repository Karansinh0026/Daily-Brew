import { useChatContext } from '../../context/ChatContext'
import { CloseIcon, CupIcon, RestartIcon } from '../Icons'

export function ChatHeader() {
  const { close, isLoading, messages, reset } = useChatContext()
  // Only offer "start over" once there is a conversation (more than the welcome message).
  const hasConversation = messages.length > 1

  return (
    <header className="chat-header">
      <div className="chat-header__avatar"><CupIcon size={22} /></div>
      <div className="chat-header__text">
        <h2 className="chat-header__title">Brew Buddy</h2>
        <p className="chat-header__status">
          <span className={`chat-header__status-dot ${isLoading ? 'is-busy' : ''}`} />
          {isLoading ? 'Brewing a reply…' : 'Daily Brew assistant'}
        </p>
      </div>
      {hasConversation && (
        <button type="button" className="chat-header__close" onClick={reset} disabled={isLoading}
          aria-label="Start a new chat" title="Start a new chat">
          <RestartIcon />
        </button>
      )}
      <button type="button" className="chat-header__close" onClick={close} aria-label="Close chat">
        <CloseIcon />
      </button>
    </header>
  )
}
