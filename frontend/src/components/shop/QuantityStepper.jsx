import { MAX_QTY_PER_LINE } from '../../lib/storeRules'
import { MinusIcon, PlusIcon } from '../Icons'

/** − 2 + control. `min` is 1 on the product page; 0 in the cart (0 removes the line). */
export function QuantityStepper({ value, onChange, min = 1, label }) {
  return (
    <div className="stepper" role="group" aria-label={label}>
      <button type="button" className="stepper__btn" onClick={() => onChange(value - 1)}
        disabled={value <= min} aria-label="Decrease quantity">
        <MinusIcon />
      </button>
      <span className="stepper__value" aria-live="polite">{value}</span>
      <button type="button" className="stepper__btn" onClick={() => onChange(value + 1)}
        disabled={value >= MAX_QTY_PER_LINE} aria-label="Increase quantity">
        <PlusIcon />
      </button>
    </div>
  )
}
