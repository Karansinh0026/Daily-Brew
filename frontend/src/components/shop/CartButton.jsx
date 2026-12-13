import { useCart } from '../../context/CartContext'
import { CartIcon } from '../Icons'

/** Navbar cart button with an item count bubble. */
export function CartButton() {
  const { totals, openCart, isOpen } = useCart()
  const n = totals.itemCount
  return (
    <button type="button" className="cart-button" onClick={openCart}
      aria-expanded={isOpen} aria-controls="cart-drawer"
      aria-label={`Cart, ${n} ${n === 1 ? 'item' : 'items'}`}>
      <CartIcon />
      {/* key: the bubble re-mounts (and pops) every time the count changes */}
      {n > 0 && <span key={n} className="cart-button__count" aria-hidden="true">{n}</span>}
    </button>
  )
}
