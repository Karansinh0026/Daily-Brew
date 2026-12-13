import { formatINR, percentOff } from '../../lib/format'

/** Selling price, with the MRP struck through and "% off" when there is an MRP. */
export function Price({ price, mrp, size = 'md' }) {
  const off = percentOff(price, mrp)
  return (
    <p className={`price price--${size}`}>
      <span className="price__now">{formatINR(price)}</span>
      {off > 0 && (
        <>
          <span className="price__mrp"><span className="visually-hidden">MRP </span><s>{formatINR(mrp)}</s></span>
          <span className="price__off">{off}% off</span>
        </>
      )}
    </p>
  )
}
