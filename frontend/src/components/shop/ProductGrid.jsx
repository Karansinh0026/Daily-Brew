import { useContent } from '../../hooks/useContent'
import { Reveal } from '../site/Reveal'
import { ProductCard } from './ProductCard'

/** "Shop" section: one card per slug listed in public/content/catalog.json. */
export function ProductGrid() {
  const { data: catalog, error } = useContent('catalog.json')

  return (
    <section className="section" id="shop" aria-labelledby="shop-title">
      <Reveal className="section__head">
        <p className="eyebrow">Shop</p>
        <h2 id="shop-title" className="section__title">Our coffee</h2>
      </Reveal>

      {error && <p className="notice">Sorry, the shop couldn't load. Please refresh the page.</p>}
      <div className="product-grid">
        {catalog?.products.map((slug, i) => <ProductCard key={slug} slug={slug} delay={i * 80} />)}
      </div>
    </section>
  )
}
