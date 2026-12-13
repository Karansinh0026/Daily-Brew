import { useChatContext } from '../../context/ChatContext'
import { HELP_TOPICS } from '../../data/content'
import { Reveal } from './Reveal'

/** Cards for what Brew Buddy can help with; each can ask its question in one click. */
export function HelpTopics() {
  const { ask, isLoading } = useChatContext()

  return (
    <section className="section" id="help" aria-labelledby="help-title">
      <Reveal className="section__head">
        <p className="eyebrow">How can we help?</p>
        <h2 id="help-title" className="section__title">Ask Brew Buddy anything about your coffee</h2>
      </Reveal>

      <div className="topic-grid">
        {HELP_TOPICS.map((t, i) => (
          <Reveal as="article" key={t.title} className="topic-card" delay={i * 80}>
            <span className="topic-card__icon" aria-hidden="true">{t.icon}</span>
            <h3 className="topic-card__title">{t.title}</h3>
            <p className="topic-card__text">{t.text}</p>
            <button type="button" className="topic-card__ask" onClick={() => ask(t.question)} disabled={isLoading}>
              Ask: “{t.question}” <span aria-hidden="true">→</span>
            </button>
          </Reveal>
        ))}
      </div>
    </section>
  )
}
