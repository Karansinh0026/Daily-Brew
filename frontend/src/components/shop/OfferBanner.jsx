import { useState } from 'react'
import { useContent } from '../../hooks/useContent'
import { isOfferActive, resolveNow } from '../../lib/offer'

/**
 * Offer strip at the top of every page, driven by public/content/offer.json (Part A).
 * It hides itself outside the offer's start/end dates. Try ?preview_date=2027-02-01 to check.
 */
export function OfferBanner() {
  const { data: offer } = useContent('offer.json')
  const [copied, setCopied] = useState(false)

  // A missing or broken offer file just means no banner (never a broken page).
  if (!offer || !isOfferActive(offer, resolveNow(window.location.search))) return null

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(offer.code)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch {
      // Clipboard blocked (e.g. not https): the code is visible anyway.
    }
  }

  return (
    <aside className="offer-banner" aria-label="Current offer">
      <span>{offer.text}</span>
      {offer.code && (
        <button type="button" className="offer-banner__code" onClick={copy}>
          Code <strong>{offer.code}</strong>
          <span aria-live="polite">{copied ? ' · copied!' : ''}</span>
        </button>
      )}
    </aside>
  )
}
