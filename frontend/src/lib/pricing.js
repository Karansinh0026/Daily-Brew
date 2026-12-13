// Cart maths as plain functions (no React), so they are easy to test with `node --test`.
// All amounts are whole rupees; discounts are rounded to the nearest rupee.
import {
  COD_MAX,
  FIRST_ORDER_CODE,
  FIRST_ORDER_DISCOUNT_PCT,
  FREE_SHIPPING_ABOVE,
  SHIPPING_FEE,
  SUBSCRIPTION_DISCOUNT_PCT,
} from './storeRules.js'

/** Price of one unit: the subscription price is 10% off (kb-015). */
export function unitPrice(price, isSubscription) {
  return isSubscription ? Math.round((price * (100 - SUBSCRIPTION_DISCOUNT_PCT)) / 100) : price
}

/** Same product + same option + same purchase type = same cart line. */
export function lineKey(slug, optionId, subscriptionWeeks) {
  return `${slug}|${optionId || ''}|${subscriptionWeeks || 0}`
}

/** Trim and upper-case a typed code, so " brew15 " still works. */
export function normalizeCode(code) {
  return (code || '').trim().toUpperCase()
}

/** Check a discount code. Returns { ok, message }. Only BREW15 exists (kb-014). */
export function checkCoupon(code) {
  const c = normalizeCode(code)
  if (!c) return { ok: false, message: '' }
  if (c === FIRST_ORDER_CODE) {
    return { ok: true, message: `${FIRST_ORDER_CODE} applied: ${FIRST_ORDER_DISCOUNT_PCT}% off (first order only).` }
  }
  return { ok: false, message: 'Sorry, that code is not valid.' }
}

/**
 * Totals for the cart. Shipping is decided on the amount after the discount, because
 * that is what the customer actually pays for the goods.
 */
export function summarize(lines, couponCode = '') {
  const itemCount = lines.reduce((n, l) => n + l.qty, 0)
  const subtotal = lines.reduce((sum, l) => sum + l.unitPrice * l.qty, 0)
  const coupon = checkCoupon(couponCode).ok ? FIRST_ORDER_CODE : null
  const discount = coupon ? Math.round((subtotal * FIRST_ORDER_DISCOUNT_PCT) / 100) : 0
  const afterDiscount = subtotal - discount
  let shipping = 0
  if (itemCount > 0 && afterDiscount <= FREE_SHIPPING_ABOVE) shipping = SHIPPING_FEE
  const total = afterDiscount + shipping
  return {
    itemCount,
    subtotal,
    coupon,
    discount,
    shipping,
    total,
    codAllowed: total <= COD_MAX,
    // How much more to add for free shipping (0 when already free or the cart is empty).
    toFreeShipping: shipping > 0 ? FREE_SHIPPING_ABOVE + 1 - afterDiscount : 0,
  }
}
