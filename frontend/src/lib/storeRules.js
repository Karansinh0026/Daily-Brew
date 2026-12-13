// Shop rules in one place. Every number comes from the knowledge base (kb id in the
// comment), so the shop never promises something Brew Buddy would contradict.

// kb-014: new customers get flat 15% off their first order with BREW15; one code per order.
export const FIRST_ORDER_CODE = 'BREW15'
export const FIRST_ORDER_DISCOUNT_PCT = 15

// kb-014: free shipping on orders ABOVE ₹499 (so exactly ₹499 still pays); otherwise ₹49.
export const FREE_SHIPPING_ABOVE = 499
export const SHIPPING_FEE = 49

// kb-016: cash on delivery only for orders up to ₹2,000 (₹2,000 itself is allowed).
export const COD_MAX = 2000

// kb-015: Subscribe and Save on Classic Cold Brew 6-packs, every 2 or 4 weeks, 10% off.
export const SUBSCRIPTION_DISCOUNT_PCT = 10

// kb-016: accepted payment methods.
export const PAYMENT_METHODS = [
  { id: 'upi', label: 'UPI' },
  { id: 'card', label: 'Debit / credit card' },
  { id: 'netbanking', label: 'Net banking' },
  { id: 'cod', label: 'Cash on delivery' },
]

// kb-004: shipping and delivery times (shown on product pages and the confirmation).
export const DELIVERY_NOTE = 'Ships in 1–2 business days. Delivery takes 3–7 business days, depending on your pin code.'

// Not from the KB: a demo limit so one cart line can't grow without bound.
export const MAX_QTY_PER_LINE = 10
