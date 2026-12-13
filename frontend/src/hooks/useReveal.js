import { useEffect, useRef, useState } from 'react'

/**
 * Fade/slide an element in the first time it scrolls into view.
 * Returns [ref, isVisible]; put the ref on the element and add a class when visible.
 */
export function useReveal(threshold = 0.15) {
  const ref = useRef(null)
  const [isVisible, setIsVisible] = useState(false)

  useEffect(() => {
    const el = ref.current
    // Old browsers without IntersectionObserver just show everything.
    if (!el || !('IntersectionObserver' in window)) {
      setIsVisible(true)
      return
    }
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setIsVisible(true)
        observer.disconnect() // animate once, not every time it scrolls past
      }
    }, { threshold })
    observer.observe(el)
    return () => observer.disconnect()
  }, [threshold])

  return [ref, isVisible]
}
