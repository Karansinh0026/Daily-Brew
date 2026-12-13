/**
 * Render the model's reply safely: keeps line breaks and turns **bold** into <strong>.
 * We build React elements ourselves (no dangerouslySetInnerHTML), so any HTML in a
 * reply is shown as plain text and can never run in the page.
 */
export function FormattedText({ text }) {
  const lines = text.split('\n')
  return (
    <p className="bubble__text">
      {lines.map((line, i) => (
        <span key={i}>
          {line.split(/(\*\*[^*]+\*\*)/g).map((part, j) =>
            part.startsWith('**') && part.endsWith('**') && part.length > 4
              ? <strong key={j}>{part.slice(2, -2)}</strong>
              : part,
          )}
          {i < lines.length - 1 && <br />}
        </span>
      ))}
    </p>
  )
}
