// Cart logic as plain functions (used by CartContext and the shop pages), so it is easy to
// test: the reducer for cart changes, loading a saved cart, and building a cart line.
import { lineKey, unitPrice } from './pricing.js'
import { MAX_QTY_PER_LINE } from './storeRules.js'

const clampQty = (qty) => Math.max(0, Math.min(MAX_QTY_PER_LINE, Math.floor(qty)))

/**
 * lines: [{ key, slug, name, size, image, optionLabel, subscriptionWeeks, unitPrice, qty }]
 * Actions: add (merges into an existing line with the same key), setQty (0 removes), remove, clear.
 */
export function cartReducer(lines, action) {
  switch (action.type) {
    case 'add': {
      const existing = lines.find((l) => l.key === action.line.key)
      if (existing) {
        return lines.map((l) => (l === existing ? { ...l, qty: clampQty(l.qty + action.line.qty) } : l))
      }
      return [...lines, { ...action.line, qty: clampQty(action.line.qty) }]
    }
    case 'setQty':
      return lines
        .map((l) => (l.key === action.key ? { ...l, qty: clampQty(action.qty) } : l))
        .filter((l) => l.qty > 0)
    case 'remove':
      return lines.filter((l) => l.key !== action.key)
    case 'clear':
      return []
    default:
      return lines
  }
}

/** Read a saved cart; anything unexpected (old format, hand-edited) gives an empty cart. */
export function parseSavedCart(text) {
  try {
    const data = JSON.parse(text)
    if (!Array.isArray(data)) return []
    return data.filter((l) => l && typeof l.key === 'string' && Number.isInteger(l.unitPrice) && Number.isInteger(l.qty) && l.qty > 0)
  } catch {
    return []
  }
}

/**
 * Build a cart line from a product JSON and the customer's choices.
 * optionId: e.g. the grind for beans; subscriptionWeeks: 2 or 4 for Subscribe and Save, else 0.
 */
export function makeLine(product, { optionId = null, subscriptionWeeks = 0, qty = 1 } = {}) {
  const option = product.options?.choices.find((c) => c.id === optionId)
  return {
    key: lineKey(product.slug, optionId, subscriptionWeeks),
    slug: product.slug,
    name: product.name,
    size: product.size,
    image: product.image.src,
    optionLabel: option ? option.label : null,
    subscriptionWeeks,
    unitPrice: unitPrice(product.price, subscriptionWeeks > 0),
    qty,
  }
}
