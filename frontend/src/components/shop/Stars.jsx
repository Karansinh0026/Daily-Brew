/** Average star rating of a review list, e.g. "★★★★☆ 4.7 (3)". Text label for screen readers. */
export function averageRating(reviews) {
  if (!reviews?.length) return 0
  return reviews.reduce((sum, r) => sum + r.rating, 0) / reviews.length
}

export function Stars({ rating, count }) {
  const rounded = Math.round(rating)
  return (
    <span className="stars" aria-label={`Rated ${rating.toFixed(1)} out of 5${count ? `, ${count} reviews` : ''}`}>
      <span aria-hidden="true">
        <span className="stars__on">{'★'.repeat(rounded)}</span>
        <span className="stars__off">{'★'.repeat(5 - rounded)}</span>
        {' '}{rating.toFixed(1)}{count ? ` (${count})` : ''}
      </span>
    </span>
  )
}
