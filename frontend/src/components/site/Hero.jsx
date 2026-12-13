import { useChatContext } from '../../context/ChatContext'
import { HERO } from '../../data/content'

/** Opening section: headline, two actions, and a photo collage with floating beans. */
export function Hero() {
  const { open } = useChatContext()

  return (
    <header className="hero" id="top">
      <div className="hero__text">
        <p className="eyebrow hero__anim" style={{ animationDelay: '0ms' }}>{HERO.eyebrow}</p>
        <h1 className="hero__title hero__anim" style={{ animationDelay: '120ms' }}>{HERO.title}</h1>
        <p className="hero__lead hero__anim" style={{ animationDelay: '240ms' }}>{HERO.text}</p>
        <div className="hero__actions hero__anim" style={{ animationDelay: '360ms' }}>
          <a href="#shop" className="btn">{HERO.cta}</a>
          <button type="button" className="btn btn--ghost" onClick={open}>{HERO.secondary}</button>
        </div>
      </div>

      <div className="hero__art">
        <img className="hero__photo hero__photo--main" src="/images/hero-pour.jpg"
          alt="Coffee being poured from a glass carafe into a small glass, with roasted beans spilling from a tin" />
        <img className="hero__photo hero__photo--small" src="/images/hero-beans.jpg" alt="" />
        <span className="bean bean--1" aria-hidden="true" />
        <span className="bean bean--2" aria-hidden="true" />
        <span className="bean bean--3" aria-hidden="true" />
      </div>
    </header>
  )
}
