// Tiny hash router (no router library). Pages use "#/...", so plain anchors like
// "#help" keep working as in-page links on the home page.
//   #/                      -> home
//   #help                   -> home, scrolled to the "help" section
//   #/product/<slug>        -> product page (content from /content/products/<slug>.json)
//   #/checkout, #/credits   -> checkout, photo credits

// Slugs are file names, so allow only safe characters (no "../" tricks).
const SLUG = /^[a-z0-9-]+$/

export function parseHash(hash) {
  const h = (hash || '').replace(/^#/, '')
  if (!h.startsWith('/')) return { page: 'home', anchor: h || null }
  const [first, second] = h.split('/').filter(Boolean)
  if (!first) return { page: 'home', anchor: null }
  if (first === 'product') return SLUG.test(second || '') ? { page: 'product', slug: second } : { page: 'notfound' }
  if (first === 'checkout') return { page: 'checkout' }
  if (first === 'credits') return { page: 'credits' }
  return { page: 'notfound' }
}

export const productHref = (slug) => `#/product/${slug}`
