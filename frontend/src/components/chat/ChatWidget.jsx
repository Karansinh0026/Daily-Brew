import { ChatLauncher } from './ChatLauncher'
import { ChatPanel } from './ChatPanel'
import './chat.css'

/** The floating chat: a round launcher button plus the slide-up panel. */
export function ChatWidget() {
  return (
    <div className="chat-widget">
      <ChatPanel />
      <ChatLauncher />
    </div>
  )
}
