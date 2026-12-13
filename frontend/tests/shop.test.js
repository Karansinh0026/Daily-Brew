// Run with:  cd frontend && npm test   (Node's built-in test runner, no extra packages)
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { demoOrderNumber, normalizePhone, validateCheckout } from '../src/lib/checkout.js'
import { formatINR, percentOff } from '../src/lib/format.js'
import { isOfferActive, resolveNow } from '../src/lib/offer.js'
import { checkCoupon, lineKey, summarize, unitPrice } from '../src/lib/pricing.js'
import { parseHash } from '../src/lib/route.js'
import { cartReducer, makeLine, parseSavedCart } from '../src/lib/cart.js'

const line = (unit, qty) => ({ unitPrice: unit, qty })

// ---------- Offer banner (Part A: hides itself outside its dates) ----------
const offer = { enabled: true, startsAt: '2026-12-01T00:00:00+05:30', endsAt: '2027-01-31T23:59:59+05:30' }

test('offer shows inside its dates, including both ends', () => {
  assert.equal(isOfferActive(offer, new Date('2026-12-15T12:00:00+05:30')), true)
  assert.equal(isOfferActive(offer, new Date('2026-12-01T00:00:00+05:30')), true)
  assert.equal(isOfferActive(offer, new Date('2027-01-31T23:59:59+05:30')), true)
})

test('offer hides before the start and after the end', () => {
  assert.equal(isOfferActive(offer, new Date('2026-11-30T23:59:59+05:30')), false)
  assert.equal(isOfferActive(offer, new Date('2027-02-01T00:00:00+05:30')), false)
})

test('offer hides when disabled, missing, or dates are unreadable (fail closed)', () => {
  const now = new Date('2026-12-15T12:00:00+05:30')
  assert.equal(isOfferActive({ ...offer, enabled: false }, now), false)
  assert.equal(isOfferActive(null, now), false)
  assert.equal(isOfferActive({ ...offer, endsAt: 'next month' }, now), false)
})

test('preview_date in the URL overrides "now"; a bad value is ignored', () => {
  assert.equal(resolveNow('?preview_date=2027-02-01').toISOString(), '2027-02-01T00:00:00.000Z')
  const before = Date.now()
  assert.ok(resolveNow('?preview_date=banana').getTime() >= before)
})

// ---------- Prices ----------
test('subscription price is 10% off, rounded to the rupee (kb-015)', () => {
  assert.equal(unitPrice(540, true), 486)
  assert.equal(unitPrice(540, false), 540)
})

test('cart lines differ by option and purchase type', () => {
  assert.notEqual(lineKey('coffee-beans', 'whole'), lineKey('coffee-beans', 'fine'))
  assert.notEqual(lineKey('classic-cold-brew', null, 0), lineKey('classic-cold-brew', null, 2))
})

test('shipping: ₹49 up to ₹499, free only ABOVE ₹499 (kb-014)', () => {
  assert.equal(summarize([line(499, 1)]).shipping, 49)
  assert.equal(summarize([line(500, 1)]).shipping, 0)
  assert.equal(summarize([line(399, 1)]).toFreeShipping, 101)
  assert.equal(summarize([]).shipping, 0) // empty cart: nothing to ship
})

test('BREW15 takes 15% off; shipping is judged after the discount', () => {
  const s = summarize([line(540, 1)], ' brew15 ')
  assert.equal(s.coupon, 'BREW15')
  assert.equal(s.discount, 81) // 15% of 540
  assert.equal(s.shipping, 49) // 459 after discount is not above 499
  assert.equal(s.total, 540 - 81 + 49)
})

test('unknown codes give no discount', () => {
  assert.equal(checkCoupon('FREECOFFEE').ok, false)
  assert.equal(summarize([line(540, 1)], 'FREECOFFEE').discount, 0)
})

test('COD allowed up to and including ₹2,000 (kb-016)', () => {
  assert.equal(summarize([line(1000, 2)]).codAllowed, true) // exactly 2,000, free shipping
  assert.equal(summarize([line(1001, 2)]).codAllowed, false)
})

// ---------- Checkout form ----------
const validForm = {
  name: 'Asha R', phone: '+91 98765 00011', email: 'asha@example.com',
  address: '12 MG Road, Indiranagar', city: 'Bengaluru', pincode: '560038', payment: 'upi',
}

test('phone numbers are normalised (+91, spaces, leading 0)', () => {
  assert.equal(normalizePhone('+91 98765 00011'), '9876500011')
  assert.equal(normalizePhone('09876500011'), '9876500011')
  assert.equal(normalizePhone('919876500011'), '9876500011')
})

test('a complete form has no errors', () => {
  assert.deepEqual(validateCheckout(validForm, { codAllowed: true }), {})
})

test('bad phone, pin code and missing fields are reported', () => {
  const errors = validateCheckout({ ...validForm, phone: '12345', pincode: '012345', city: ' ' }, { codAllowed: true })
  assert.deepEqual(Object.keys(errors).sort(), ['city', 'phone', 'pincode'])
})

test('COD is refused above ₹2,000', () => {
  const errors = validateCheckout({ ...validForm, payment: 'cod' }, { codAllowed: false })
  assert.match(errors.payment, /2,000/)
})

test('demo order numbers are clearly fake', () => {
  assert.match(demoOrderNumber(new Date('2026-12-12T10:00:00Z')), /^DEMO-[0-9A-Z]+$/)
})

// ---------- Formatting ----------
test('rupees use Indian grouping, and percent off is rounded', () => {
  assert.equal(formatINR(100000), '₹1,00,000')
  assert.equal(percentOff(540, 600), 10)
  assert.equal(percentOff(399, null), 0)
})

// ---------- Router ----------

test('hash routes: pages use "#/", plain anchors stay on the home page', () => {
  assert.deepEqual(parseHash(''), { page: 'home', anchor: null })
  assert.deepEqual(parseHash('#help'), { page: 'home', anchor: 'help' })
  assert.deepEqual(parseHash('#/product/classic-cold-brew'), { page: 'product', slug: 'classic-cold-brew' })
  assert.deepEqual(parseHash('#/checkout'), { page: 'checkout' })
  assert.deepEqual(parseHash('#/product/..%2Foffer'), { page: 'notfound' }) // unsafe slug
  assert.deepEqual(parseHash('#/nope'), { page: 'notfound' })
})

// ---------- Cart reducer ----------

const beans = { key: 'coffee-beans|whole|0', slug: 'coffee-beans', unitPrice: 399, qty: 1 }

test('adding the same line twice merges quantities, capped at 10', () => {
  let lines = cartReducer([], { type: 'add', line: beans })
  lines = cartReducer(lines, { type: 'add', line: { ...beans, qty: 2 } })
  assert.equal(lines.length, 1)
  assert.equal(lines[0].qty, 3)
  lines = cartReducer(lines, { type: 'add', line: { ...beans, qty: 50 } })
  assert.equal(lines[0].qty, 10)
})

test('setting quantity to 0 removes the line; clear empties the cart', () => {
  const lines = cartReducer([beans], { type: 'setQty', key: beans.key, qty: 0 })
  assert.deepEqual(lines, [])
  assert.deepEqual(cartReducer([beans], { type: 'clear' }), [])
})

test('a broken or old saved cart loads as empty, bad lines are dropped', () => {
  assert.deepEqual(parseSavedCart('not json'), [])
  assert.deepEqual(parseSavedCart('{"a":1}'), [])
  assert.deepEqual(parseSavedCart(JSON.stringify([beans, { key: 'x', unitPrice: 'free', qty: 1 }])), [beans])
})

test('makeLine: subscription lines are priced 10% off and kept apart from one-time lines', () => {
  const product = { slug: 'classic-cold-brew', name: 'Classic', size: '6 pack', price: 540, image: { src: '/x.jpg' } }
  const once = makeLine(product)
  const sub = makeLine(product, { subscriptionWeeks: 2 })
  assert.equal(once.unitPrice, 540)
  assert.equal(sub.unitPrice, 486)
  assert.notEqual(once.key, sub.key)
})
