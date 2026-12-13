import { STORAGE_TIPS } from '../../data/content'
import { Reveal } from './Reveal'

/** Storage tips as a sideways-scrolling row of cards (snaps card by card). */
export function StorageTips() {
  return (
    <section className="section" id="storage" aria-labelledby="storage-title">
      <Reveal className="section__head">
        <p className="eyebrow">Keep it fresh</p>
        <h2 id="storage-title" className="section__title">Storage tips</h2>
      </Reveal>

      <Reveal className="tip-scroller" tabIndex={0} aria-label="Storage tips, scroll sideways">
        {STORAGE_TIPS.map((tip) => (
          <article key={tip.title} className="tip-card">
            <h3 className="tip-card__title">{tip.title}</h3>
            <p className="tip-card__text">{tip.text}</p>
          </article>
        ))}
      </Reveal>
    </section>
  )
}
