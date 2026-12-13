import { BREW_STEPS } from '../../data/content'
import { Reveal } from './Reveal'

/** Three-step cold brew guide (from kb-002). */
export function BrewGuide() {
  return (
    <section className="section section--dark" id="brew-guide" aria-labelledby="brew-title">
      <Reveal className="section__head">
        <p className="eyebrow">Brew guide</p>
        <h2 id="brew-title" className="section__title">Cold brew at home in three steps</h2>
      </Reveal>

      <ol className="steps">
        {BREW_STEPS.map((s, i) => (
          <Reveal as="li" key={s.step} className="step" delay={i * 120}>
            <span className="step__num">{s.step}</span>
            <h3 className="step__title">{s.title}</h3>
            <p className="step__text">{s.text}</p>
          </Reveal>
        ))}
      </ol>
    </section>
  )
}
