import { useChatContext } from '../../context/ChatContext'
import { SUGGESTED_QUESTIONS } from '../../data/content'

/** One-tap starter questions, shown only before the first message. */
export function SuggestionChips() {
  const { send, isLoading } = useChatContext()

  return (
    <div className="chips" aria-label="Suggested questions">
      {SUGGESTED_QUESTIONS.map((q, i) => (
        <button
          key={q}
          type="button"
          className="chip"
          style={{ animationDelay: `${i * 70}ms` }}
          onClick={() => send(q)}
          disabled={isLoading}
        >
          {q}
        </button>
      ))}
    </div>
  )
}
