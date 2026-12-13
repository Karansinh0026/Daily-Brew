// Indian number format: ₹1,299 and ₹1,00,000 (lakh grouping), no decimals.
const inr = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 })

export function formatINR(amount) {
  return inr.format(amount)
}

/** Whole-number percent saved versus the MRP, or 0 if there is no MRP. */
export function percentOff(price, mrp) {
  if (!mrp || mrp <= price) return 0
  return Math.round(((mrp - price) / mrp) * 100)
}
