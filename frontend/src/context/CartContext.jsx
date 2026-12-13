import { createContext, useCallback, useContext, useEffect, useMemo, useReducer, useState } from 'react'
import { cartReducer, parseSavedCart } from '../lib/cart'
import { summarize } from '../lib/pricing'

// Saved in this browser only (demo store: there is no server-side cart).
const STORAGE_KEY = 'daily-brew-cart-v1'

const CartContext = createContext(null)

/** Cart lines, totals, the discount code and the drawer's open/closed state. */
export function CartProvider({ children }) {
  const [lines, dispatch] = useReducer(cartReducer, null, () => parseSavedCart(localStorage.getItem(STORAGE_KEY)))
  const [couponCode, setCouponCode] = useState('')
  const [isOpen, setIsOpen] = useState(false)

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(lines))
  }, [lines])

  const add = useCallback((line) => {
    dispatch({ type: 'add', line })
    setIsOpen(true) // show the drawer, so the customer sees what was added
  }, [])
  const setQty = useCallback((key, qty) => dispatch({ type: 'setQty', key, qty }), [])
  const remove = useCallback((key) => dispatch({ type: 'remove', key }), [])
  const clear = useCallback(() => {
    dispatch({ type: 'clear' })
    setCouponCode('')
  }, [])
  const openCart = useCallback(() => setIsOpen(true), [])
  const closeCart = useCallback(() => setIsOpen(false), [])

  const totals = useMemo(() => summarize(lines, couponCode), [lines, couponCode])

  const value = { lines, totals, couponCode, setCouponCode, add, setQty, remove, clear, isOpen, openCart, closeCart }
  return <CartContext.Provider value={value}>{children}</CartContext.Provider>
}

export function useCart() {
  const ctx = useContext(CartContext)
  if (!ctx) throw new Error('useCart must be used inside <CartProvider>')
  return ctx
}
