import { SUPPORT_HOURS } from '../../data/content'

export function Footer() {
  return (
    <footer className="footer">
      <p className="footer__brand">Daily Brew</p>
      <p>{SUPPORT_HOURS}</p>
      <p className="footer__links">
        <a href="#shop">Shop</a> · <a href="#help">Help</a> · <a href="#/credits">Photo credits</a>
      </p>
      <p className="footer__note">
        Daily Brew is a made-up brand built for a take-home assignment. This is a demo store:
        no real orders or payments.
      </p>
    </footer>
  )
}
