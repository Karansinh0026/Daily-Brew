import { useEffect } from 'react'
import { ChatWidget } from './components/chat/ChatWidget'
import { CartDrawer } from './components/shop/CartDrawer'
import { CheckoutPage } from './components/shop/CheckoutPage'
import { CreditsPage, NotFoundPage } from './components/shop/CreditsPage'
import { OfferBanner } from './components/shop/OfferBanner'
import { ProductGrid } from './components/shop/ProductGrid'
import { ProductPage } from './components/shop/ProductPage'
import { BrewGuide } from './components/site/BrewGuide'
import { Footer } from './components/site/Footer'
import { HelpTopics } from './components/site/HelpTopics'
import { Hero } from './components/site/Hero'
import { Navbar } from './components/site/Navbar'
import { StorageTips } from './components/site/StorageTips'
import { CartProvider } from './context/CartContext'
import { ChatProvider } from './context/ChatContext'
import { useHashRoute } from './hooks/useHashRoute'
import './components/site/site.css'
import './components/shop/shop.css'

function HomePage() {
  return (
    <>
      <Hero />
      <ProductGrid />
      <HelpTopics />
      <BrewGuide />
      <StorageTips />
    </>
  )
}

function CurrentPage({ route }) {
  switch (route.page) {
    case 'product': return <ProductPage slug={route.slug} />
    case 'checkout': return <CheckoutPage />
    case 'credits': return <CreditsPage />
    case 'notfound': return <NotFoundPage />
    default: return <HomePage />
  }
}

/**
 * The Daily Brew website: shop pages chosen by the URL hash, plus the cart drawer and the
 * Brew Buddy chat on every page. The chat stays mounted, so a conversation survives navigation.
 */
export default function App() {
  const route = useHashRoute()

  // New page -> start at the top. Home + anchor (e.g. "#shop" clicked on a product page)
  // -> scroll to that section once the home page has rendered.
  useEffect(() => {
    if (route.page === 'home' && route.anchor) document.getElementById(route.anchor)?.scrollIntoView()
    else window.scrollTo(0, 0)
  }, [route.page, route.slug, route.anchor])

  return (
    <ChatProvider>
      <CartProvider>
        <OfferBanner />
        <Navbar />
        <main>
          <CurrentPage route={route} />
        </main>
        <Footer />
        <CartDrawer />
        <ChatWidget />
      </CartProvider>
    </ChatProvider>
  )
}
