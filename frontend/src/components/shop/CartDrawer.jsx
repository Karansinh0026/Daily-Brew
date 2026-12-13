import { useEffect } from 'react'
import { useCart } from '../../context/CartContext'
import { formatINR } from '../../lib/format'
import { productHref } from '../../lib/route'
import { CloseIcon, TrashIcon } from '../Icons'
import { QuantityStepper } from './QuantityStepper'

/** Slide-in cart from the right. Closed = `inert`, so nothing inside can be focused. */
export function CartDrawer() {
  const { lines, totals, setQty, remove, isOpen, closeCart } = useCart()

  // Any page change (link, Back button) closes the drawer, so it never covers the new page.
  useEffect(() => {
    window.addEventListener('hashchange', closeCart)
    return () => window.removeEventListener('hashchange', closeCart)
  }, [closeCart])

  // Escape closes the drawer (keyboard users).
  useEffect(() => {
    if (!isOpen) return
    const onKey = (e) => e.key === 'Escape' && closeCart()
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [isOpen, closeCart])

  return (
    <>
      <div className={`drawer-backdrop ${isOpen ? 'is-open' : ''}`} onClick={closeCart} aria-hidden="true" />
      <aside id="cart-drawer" className={`drawer ${isOpen ? 'is-open' : ''}`} role="dialog" aria-modal="true"
        aria-label="Your cart" aria-hidden={!isOpen} inert={!isOpen}>
        <header className="drawer__head">
          <h2>Your cart</h2>
          <button type="button" className="icon-btn" onClick={closeCart} aria-label="Close cart"><CloseIcon /></button>
        </header>

        {lines.length === 0 ? (
          <div className="drawer__empty">
            <p>Your cart is empty.</p>
            <a href="#shop" className="btn" onClick={closeCart}>Browse coffee</a>
          </div>
        ) : (
          <>
            <ul className="cart-lines">
              {lines.map((l) => (
                <li key={l.key} className="cart-line">
                  <img src={l.image} alt="" className="cart-line__img" />
                  <div className="cart-line__info">
                    <a href={productHref(l.slug)} className="cart-line__name" onClick={closeCart}>{l.name}</a>
                    <p className="cart-line__meta">
                      {l.size}
                      {l.optionLabel && ` · ${l.optionLabel}`}
                      {l.subscriptionWeeks > 0 && ` · Subscribe, every ${l.subscriptionWeeks} weeks`}
                    </p>
                    <div className="cart-line__row">
                      <QuantityStepper value={l.qty} min={0} onChange={(q) => setQty(l.key, q)} label={`Quantity of ${l.name}`} />
                      <span className="cart-line__price">{formatINR(l.unitPrice * l.qty)}</span>
                      <button type="button" className="icon-btn" onClick={() => remove(l.key)} aria-label={`Remove ${l.name}`}>
                        <TrashIcon />
                      </button>
                    </div>
                  </div>
                </li>
              ))}
            </ul>

            <footer className="drawer__foot">
              <p className="drawer__row"><span>Subtotal</span><strong>{formatINR(totals.subtotal)}</strong></p>
              <p className="drawer__hint">
                {totals.toFreeShipping > 0
                  ? `Add ${formatINR(totals.toFreeShipping)} more for free shipping.`
                  : 'You get free shipping.'}
                {' '}Discount codes are applied at checkout.
              </p>
              <a href="#/checkout" className="btn btn--block" onClick={closeCart}>Checkout</a>
            </footer>
          </>
        )}
      </aside>
    </>
  )
}
