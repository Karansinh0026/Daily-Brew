import { useRef, useState } from 'react'
import { useCart } from '../../context/CartContext'
import { useChatContext } from '../../context/ChatContext'
import { useContent } from '../../hooks/useContent'
import { makeLine } from '../../lib/cart'
import { formatINR } from '../../lib/format'
import { unitPrice } from '../../lib/pricing'
import { DELIVERY_NOTE, FREE_SHIPPING_ABOVE } from '../../lib/storeRules'
import { Price } from './Price'
import { QuantityStepper } from './QuantityStepper'
import { Stars, averageRating } from './Stars'

/**
 * Product page template (Part A). Everything shown comes from
 * public/content/products/<slug>.json, so a new product needs a JSON file, not new code.
 */
export function ProductPage({ slug }) {
  const { data: product, error } = useContent(`products/${slug}.json`)

  if (error) {
    return (
      <section className="section page-message">
        <h1>We couldn't find that coffee.</h1>
        <a href="#shop" className="btn">Back to the shop</a>
      </section>
    )
  }
  if (!product) return <section className="section page-message" aria-busy="true"><p>Loading…</p></section>
  // key: start with fresh choices (grind, quantity) when moving to another product.
  return <ProductDetails key={slug} product={product} />
}

function ProductDetails({ product }) {
  const { add } = useCart()
  const { ask, isLoading } = useChatContext()
  const [optionId, setOptionId] = useState(product.options?.choices[0].id ?? null)
  const [subscriptionWeeks, setSubscriptionWeeks] = useState(0) // 0 = one-time purchase
  const [qty, setQty] = useState(1)
  const reviewsRef = useRef(null)

  const reviews = product.reviews?.items ?? []
  const sub = product.subscription
  const price = unitPrice(product.price, subscriptionWeeks > 0)

  return (
    <article className="product">
      <nav className="breadcrumb" aria-label="Breadcrumb">
        <a href="#/">Home</a> <span aria-hidden="true">/</span> <a href="#shop">Shop</a>{' '}
        <span aria-hidden="true">/</span> <span aria-current="page">{product.name}</span>
      </nav>

      <div className="product__top">
        <div className="product__media">
          <img src={product.image.src} alt={product.image.alt} />
        </div>

        <div className="product__info">
          <p className="eyebrow">{product.category}</p>
          <h1 className="product__name">{product.name}</h1>
          <p className="product__size">{product.size}</p>
          {reviews.length > 0 && (
            <button type="button" className="product__rating" onClick={() => reviewsRef.current?.scrollIntoView()}>
              <Stars rating={averageRating(reviews)} count={reviews.length} />
            </button>
          )}
          <Price price={product.price} mrp={product.mrp} size="lg" />
          <p className="product__tagline">{product.tagline}</p>
          {product.badges?.length > 0 && (
            <ul className="badges" aria-label="Highlights">
              {product.badges.map((b) => <li key={b} className="badge">{b}</li>)}
            </ul>
          )}

          {product.options && (
            <fieldset className="choice-group">
              <legend>{product.options.label}</legend>
              {product.options.choices.map((c) => (
                <label key={c.id} className={`choice ${optionId === c.id ? 'is-selected' : ''}`}>
                  <input type="radio" name="option" value={c.id} checked={optionId === c.id} onChange={() => setOptionId(c.id)} />
                  {c.label}
                </label>
              ))}
            </fieldset>
          )}

          {sub && (
            <fieldset className="choice-group">
              <legend>How would you like it?</legend>
              <label className={`choice ${subscriptionWeeks === 0 ? 'is-selected' : ''}`}>
                <input type="radio" name="purchase" checked={subscriptionWeeks === 0} onChange={() => setSubscriptionWeeks(0)} />
                One-time purchase · {formatINR(product.price)}
              </label>
              {sub.intervalsWeeks.map((w) => (
                <label key={w} className={`choice ${subscriptionWeeks === w ? 'is-selected' : ''}`}>
                  <input type="radio" name="purchase" checked={subscriptionWeeks === w} onChange={() => setSubscriptionWeeks(w)} />
                  Subscribe, every {w} weeks · {formatINR(unitPrice(product.price, true))}
                  <span className="choice__save">Save {sub.discountPercent}%</span>
                </label>
              ))}
              {subscriptionWeeks > 0 && <p className="choice-group__note">{sub.note}</p>}
            </fieldset>
          )}

          <div className="product__buy">
            <QuantityStepper value={qty} onChange={setQty} label="Quantity" />
            <button type="button" className="btn product__add"
              onClick={() => add(makeLine(product, { optionId, subscriptionWeeks, qty }))}>
              Add to cart · {formatINR(price * qty)}
            </button>
          </div>
          <p className="product__delivery">
            {DELIVERY_NOTE} Free shipping on orders above {formatINR(FREE_SHIPPING_ABOVE)}.
          </p>
        </div>
      </div>

      <section className="product__section" aria-labelledby="benefits-title">
        <h2 id="benefits-title" className="visually-hidden">Why you'll like it</h2>
        <p className="product__description">{product.description}</p>
        <ul className="benefits">
          {product.benefits.map((b) => (
            <li key={b.title} className="benefit">
              <h3>{b.title}</h3>
              <p>{b.text}</p>
            </li>
          ))}
        </ul>
      </section>

      <section className="product__section product__details">
        <div>
          <h2>Ingredients</h2>
          <p>{product.ingredients}</p>
          <h2>Storage</h2>
          <p>{product.storage}</p>
        </div>
        <div>
          <h2>How to serve</h2>
          <ol className="serve-list">
            {product.howToServe.map((step) => <li key={step}>{step}</li>)}
          </ol>
        </div>
      </section>

      <section className="product__section" aria-labelledby="faq-title">
        <h2 id="faq-title">Questions</h2>
        <div className="faqs">
          {product.faqs.map((f) => (
            <details key={f.q} className="faq">
              <summary>{f.q}</summary>
              <p>{f.a}</p>
            </details>
          ))}
        </div>
        {product.askBrewBuddy?.length > 0 && (
          <div className="ask-box">
            <p className="ask-box__title">Something else? Ask Brew Buddy</p>
            <div className="ask-box__chips">
              {product.askBrewBuddy.map((q) => (
                // Sends only on this click (the chat never sends on its own).
                <button key={q} type="button" className="chip chip--light" onClick={() => ask(q)} disabled={isLoading}>{q}</button>
              ))}
            </div>
          </div>
        )}
      </section>

      {reviews.length > 0 && (
        <section className="product__section" ref={reviewsRef} aria-labelledby="reviews-title">
          <h2 id="reviews-title">Reviews</h2>
          <p className="reviews__summary"><Stars rating={averageRating(reviews)} count={reviews.length} /></p>
          <ul className="reviews">
            {reviews.map((r) => (
              <li key={r.name + r.date} className="review">
                <Stars rating={r.rating} />
                <p className="review__text">“{r.text}”</p>
                <p className="review__meta">{r.name} · <time dateTime={r.date}>{r.date}</time></p>
              </li>
            ))}
          </ul>
          {product.reviews.note && <p className="reviews__note">{product.reviews.note}</p>}
        </section>
      )}
    </article>
  )
}
