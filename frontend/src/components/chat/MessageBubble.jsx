import { useChatContext } from '../../context/ChatContext'
import { FormattedText } from './FormattedText'

const timeFormat = new Intl.DateTimeFormat(undefined, { hour: 'numeric', minute: '2-digit' })

/** One chat bubble. Error bubbles get a "Try again" button (manual retry only). */
export function MessageBubble({ message }) {
  const { retry, isLoading } = useChatContext()
  const { role, text, time, isError } = message

  return (
    <div className={`bubble-row bubble-row--${role}`}>
      <div className={`bubble bubble--${role} ${isError ? 'bubble--error' : ''}`}>
        <FormattedText text={text} />
        {isError && (
          <button type="button" className="bubble__retry" onClick={() => retry(message)} disabled={isLoading}>
            Try again
          </button>
        )}
      </div>
      <time className="bubble__time" dateTime={time.toISOString()}>{timeFormat.format(time)}</time>
    </div>
  )
}
