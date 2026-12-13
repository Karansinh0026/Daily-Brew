import { useCart } from '../../context/CartContext'
import { useContent } from '../../hooks/useContent'
import { makeLine } from '../../lib/cart'
import { productHref } from '../../lib/route'
import { Reveal } from '../site/Reveal'
import { Price } from './Price'
import { Stars, averageRating } from './Stars'

/** One product in the grid. Its content comes from products/<slug>.json. */
export function ProductCard({ slug, delay }) {
  const { data: product, error } = useContent(`products/${slug}.json`)
  const { add } = useCart()

  if (error) return null // a broken product file hides that card, not the whole shop
  if (!product) return <div className="product-card product-card--loading" aria-hidden="true" />

  const reviews = product.reviews?.items ?? []
  // Products with options (e.g. grind) need a choice first, so the button goes to the page.
  const needsChoice = Boolean(product.options)

  return (
    <Reveal as="article" className="product-card" delay={delay}>
      <a href={productHref(slug)} className="product-card__media">
        <img src={product.image.src} alt={product.image.alt} loading="lazy" />
        {product.badges?.[0] && <span className="product-card__badge">{product.badges[0]}</span>}
      </a>
      <div className="product-card__body">
        <p className="product-card__category">{product.category}</p>
        <h3 className="product-card__name"><a href={productHref(slug)}>{product.name}</a></h3>
        <p className="product-card__size">{product.size}</p>
        {reviews.length > 0 && <Stars rating={averageRating(reviews)} count={reviews.length} />}
        <Price price={product.price} mrp={product.mrp} />
        {needsChoice ? (
          <a href={productHref(slug)} className="btn btn--ghost btn--block">Choose {product.options.label.toLowerCase()}</a>
        ) : (
          <button type="button" className="btn btn--block" onClick={() => add(makeLine(product))}>Add to cart</button>
        )}
      </div>
    </Reveal>
  )
}
