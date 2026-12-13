import { useEffect, useState } from 'react'
import { useChatContext } from '../../context/ChatContext'
import { CupIcon } from '../Icons'
import { CartButton } from '../shop/CartButton'

/** Sticky top bar; gains a shadow once the page is scrolled. */
export function Navbar() {
  const { open } = useChatContext()
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  return (
    <nav className={`navbar ${scrolled ? 'is-scrolled' : ''}`} aria-label="Main">
      <a href="#/" className="navbar__brand">
        <CupIcon size={24} />
        <span>Daily Brew</span>
      </a>
      <div className="navbar__links">
        <a href="#shop">Shop</a>
        <a href="#brew-guide">Brew guide</a>
        <a href="#help">Help</a>
        <CartButton />
        <button type="button" className="btn btn--small" onClick={open}>Chat with us</button>
      </div>
    </nav>
  )
}
