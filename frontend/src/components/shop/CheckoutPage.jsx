import { useRef, useState } from 'react'
import { useCart } from '../../context/CartContext'
import { useChatContext } from '../../context/ChatContext'
import { demoOrderNumber, validateCheckout } from '../../lib/checkout'
import { formatINR } from '../../lib/format'
import { checkCoupon } from '../../lib/pricing'
import { COD_MAX, DELIVERY_NOTE, PAYMENT_METHODS } from '../../lib/storeRules'

const EMPTY_FORM = { name: '', phone: '', email: '', address: '', city: '', pincode: '', payment: '' }

const FIELDS = [
  { id: 'name', label: 'Full name', autoComplete: 'name' },
  { id: 'phone', label: 'Mobile number', type: 'tel', autoComplete: 'tel', inputMode: 'tel' },
  { id: 'email', label: 'Email', type: 'email', autoComplete: 'email' },
  { id: 'address', label: 'Address (house, street, area)', autoComplete: 'street-address' },
  { id: 'city', label: 'City', autoComplete: 'address-level2' },
  { id: 'pincode', label: 'Pin code', autoComplete: 'postal-code', inputMode: 'numeric', maxLength: 6 },
]

/**
 * Demo checkout: validates the form and shows a confirmation. Nothing is sent to a server
 * and no payment is taken (the assignment's focus is the chat, not a real store backend).
 */
export function CheckoutPage() {
  const { lines, totals, clear } = useCart()
  const [form, setForm] = useState(EMPTY_FORM)
  const [errors, setErrors] = useState({})
  const [placed, setPlaced] = useState(null)
  const formRef = useRef(null)

  if (placed) return <OrderConfirmation order={placed} />

  if (lines.length === 0) {
    return (
      <section className="section page-message">
        <h1>Your cart is empty.</h1>
        <a href="#shop" className="btn">Browse coffee</a>
      </section>
    )
  }

  const update = (field) => (e) => {
    setForm((f) => ({ ...f, [field]: e.target.value }))
    if (errors[field]) setErrors((errs) => ({ ...errs, [field]: undefined }))
  }

  const submit = (e) => {
    e.preventDefault()
    const found = validateCheckout(form, { codAllowed: totals.codAllowed })
    setErrors(found)
    const firstBad = Object.keys(found)[0]
    if (firstBad) {
      // Move keyboard/screen-reader focus to the first problem.
      formRef.current?.querySelector(`[name="${firstBad}"]`)?.focus()
      return
    }
    setPlaced({ number: demoOrderNumber(), name: form.name.trim(), payment: form.payment, lines, totals })
    clear()
    window.scrollTo(0, 0)
  }

  return (
    <section className="checkout">
      <h1 className="checkout__title">Checkout</h1>
      <p className="notice">
        <strong>Demo store:</strong> no payment is taken and nothing is shipped. Your details stay in this
        browser tab and are not sent anywhere.
      </p>

      <div className="checkout__grid">
        <form ref={formRef} className="checkout__form" onSubmit={submit} noValidate>
          <fieldset className="form-group">
            <legend>Delivery details</legend>
            {FIELDS.map(({ id, label, ...attrs }) => (
              <div key={id} className="field">
                <label htmlFor={`f-${id}`}>{label}</label>
                <input id={`f-${id}`} name={id} type={attrs.type || 'text'} value={form[id]} onChange={update(id)}
                  autoComplete={attrs.autoComplete} inputMode={attrs.inputMode} maxLength={attrs.maxLength}
                  aria-invalid={Boolean(errors[id])} aria-describedby={errors[id] ? `e-${id}` : undefined} />
                {errors[id] && <p id={`e-${id}`} className="field__error">{errors[id]}</p>}
              </div>
            ))}
            <p className="field__hint">We currently deliver only within India.</p>
          </fieldset>

          <fieldset className="form-group" aria-describedby={errors.payment ? 'e-payment' : undefined}>
            <legend>Payment</legend>
            {PAYMENT_METHODS.map((m) => {
              const codBlocked = m.id === 'cod' && !totals.codAllowed
              return (
                <label key={m.id} className={`choice ${form.payment === m.id ? 'is-selected' : ''} ${codBlocked ? 'is-disabled' : ''}`}>
                  <input type="radio" name="payment" value={m.id} checked={form.payment === m.id}
                    onChange={update('payment')} disabled={codBlocked} />
                  {m.label}
                  {codBlocked && <span className="choice__note">Only for orders up to {formatINR(COD_MAX)}</span>}
                </label>
              )
            })}
            {errors.payment && <p id="e-payment" className="field__error">{errors.payment}</p>}
            {form.payment && form.payment !== 'cod' && (
              <p className="field__hint">In a real store you would pay on the next step. This demo skips it.</p>
            )}
          </fieldset>

          <button type="submit" className="btn btn--block">Place demo order · {formatINR(totals.total)}</button>
        </form>

        <OrderSummary />
      </div>
    </section>
  )
}

/** Cart lines, discount code box and totals (right column on wide screens). */
function OrderSummary() {
  const { lines, totals, couponCode, setCouponCode } = useCart()
  const [codeInput, setCodeInput] = useState(couponCode)
  const [message, setMessage] = useState(couponCode ? checkCoupon(couponCode).message : '')

  const apply = (e) => {
    e.preventDefault()
    const result = checkCoupon(codeInput)
    setMessage(result.message)
    setCouponCode(result.ok ? codeInput : '') // kb-014: only one code per order
  }

  return (
    <aside className="summary" aria-label="Order summary">
      <h2>Order summary</h2>
      <ul className="summary__lines">
        {lines.map((l) => (
          <li key={l.key}>
            <span>
              {l.name} × {l.qty}
              <small>{[l.size, l.optionLabel, l.subscriptionWeeks > 0 && `every ${l.subscriptionWeeks} weeks`].filter(Boolean).join(' · ')}</small>
            </span>
            <span>{formatINR(l.unitPrice * l.qty)}</span>
          </li>
        ))}
      </ul>

      <form className="coupon" onSubmit={apply}>
        <label htmlFor="coupon" className="visually-hidden">Discount code</label>
        <input id="coupon" value={codeInput} onChange={(e) => setCodeInput(e.target.value)} placeholder="Discount code" autoComplete="off" />
        <button type="submit" className="btn btn--small btn--ghost">Apply</button>
      </form>
      {message && <p className={`coupon__msg ${totals.coupon ? 'is-ok' : 'is-bad'}`} role="status">{message}</p>}

      <dl className="totals">
        <div><dt>Subtotal</dt><dd>{formatINR(totals.subtotal)}</dd></div>
        {totals.discount > 0 && <div><dt>Discount ({totals.coupon})</dt><dd>−{formatINR(totals.discount)}</dd></div>}
        <div><dt>Shipping</dt><dd>{totals.shipping === 0 ? 'Free' : formatINR(totals.shipping)}</dd></div>
        <div className="totals__grand"><dt>Total</dt><dd>{formatINR(totals.total)}</dd></div>
      </dl>
    </aside>
  )
}

/** Shown after "Place demo order". The order lives only in this page's memory. */
function OrderConfirmation({ order }) {
  const { open } = useChatContext()
  const method = PAYMENT_METHODS.find((m) => m.id === order.payment)
  return (
    <section className="section page-message confirmation">
      <p className="confirmation__tick" aria-hidden="true">✓</p>
      <h1>Thanks, {order.name}!</h1>
      <p>Your demo order <strong>{order.number}</strong> for <strong>{formatINR(order.totals.total)}</strong> is placed.</p>
      <p>Payment: {method?.label}. This is a demo, so no payment was taken and nothing will be shipped.</p>
      <p className="confirmation__small">
        In the real store: {DELIVERY_NOTE} You'd get the courier name and tracking number (AWB) by SMS and email once it ships.
      </p>
      <div className="hero__actions confirmation__actions">
        <a href="#shop" className="btn">Continue shopping</a>
        <button type="button" className="btn btn--ghost" onClick={open}>Ask Brew Buddy</button>
      </div>
    </section>
  )
}
