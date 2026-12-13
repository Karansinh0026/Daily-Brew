// Checkout form rules as plain functions, so they can be tested without a browser.
import { PAYMENT_METHODS } from './storeRules.js'

/** Indian mobile number: drop spaces, dashes, +91 or a leading 0, then expect 10 digits. */
export function normalizePhone(raw) {
  let digits = (raw || '').replace(/[\s-]/g, '')
  if (digits.startsWith('+91')) digits = digits.slice(3)
  else if (digits.length === 12 && digits.startsWith('91')) digits = digits.slice(2)
  else if (digits.length === 11 && digits.startsWith('0')) digits = digits.slice(1)
  return digits
}

/**
 * Return an object of field -> error message. Empty object = the form is valid.
 * `codAllowed` comes from the cart totals (kb-016: COD only up to ₹2,000).
 */
export function validateCheckout(form, { codAllowed }) {
  const errors = {}
  if ((form.name || '').trim().length < 2) errors.name = 'Please enter your full name.'
  // Indian mobile numbers start with 6, 7, 8 or 9.
  if (!/^[6-9]\d{9}$/.test(normalizePhone(form.phone))) errors.phone = 'Please enter a 10-digit mobile number.'
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test((form.email || '').trim())) errors.email = 'Please enter a valid email address.'
  if ((form.address || '').trim().length < 8) errors.address = 'Please enter your full address.'
  if (!(form.city || '').trim()) errors.city = 'Please enter your city.'
  // kb-019: India only. Indian pin codes are 6 digits and never start with 0.
  if (!/^[1-9]\d{5}$/.test((form.pincode || '').trim())) errors.pincode = 'Please enter a valid 6-digit pin code.'
  if (!PAYMENT_METHODS.some((m) => m.id === form.payment)) errors.payment = 'Please choose a payment method.'
  else if (form.payment === 'cod' && !codAllowed) errors.payment = 'Cash on delivery is only available for orders up to ₹2,000.'
  return errors
}

/** A clearly fake order number for the demo confirmation (never looks like a real DB order id). */
export function demoOrderNumber(now = new Date()) {
  return `DEMO-${now.getTime().toString(36).toUpperCase()}`
}
