// Offer banner rules (Part A): the banner shows only between its start and end dates.

/**
 * True if the offer should be shown at time `now`.
 * Both ends are inclusive. Missing or unreadable dates hide the banner ("fail closed"),
 * so a typo in offer.json can never show an offer forever.
 */
export function isOfferActive(offer, now) {
  if (!offer || offer.enabled === false) return false
  const start = Date.parse(offer.startsAt)
  const end = Date.parse(offer.endsAt)
  if (Number.isNaN(start) || Number.isNaN(end)) return false
  const t = now.getTime()
  return t >= start && t <= end
}

/**
 * "Now" for the banner. `?preview_date=2027-02-01` in the URL pretends it is that date,
 * so the hide/show behaviour can be checked without changing the computer's clock.
 */
export function resolveNow(search) {
  const preview = new URLSearchParams(search).get('preview_date')
  if (preview) {
    const d = new Date(preview)
    if (!Number.isNaN(d.getTime())) return d
  }
  return new Date()
}
