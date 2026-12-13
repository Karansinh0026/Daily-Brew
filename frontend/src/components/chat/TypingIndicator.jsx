/** Three bouncing dots while Brew Buddy is preparing a reply. */
export function TypingIndicator() {
  return (
    <div className="bubble-row bubble-row--bot">
      <div className="bubble bubble--bot typing" aria-label="Brew Buddy is typing">
        <span className="typing__dot" />
        <span className="typing__dot" />
        <span className="typing__dot" />
      </div>
    </div>
  )
}
