// All page text in one place, so sections stay simple and the copy is easy to review.
// Every fact here comes from the knowledge base (kb id in the comment): the page
// must not promise anything Brew Buddy itself is not allowed to say.

export const WELCOME_MESSAGE =
  "Hi, I'm Brew Buddy! Ask me about brewing, storage, caffeine, offers or your order."

// Shown as one-tap chips when the chat is empty.
export const SUGGESTED_QUESTIONS = [
  'How do I make cold brew at home?',
  'How long does cold brew last after opening?',
  'Is there a discount on my first order?',
  'Where is my order?',
]

export const HERO = {
  eyebrow: 'Cold brew · Coffee beans · Instant coffee',
  title: 'Good coffee, every single day.',
  // kb-006, kb-007, kb-008, kb-021, kb-022 (products); kb-019: we deliver only within India.
  text: 'Ready-to-drink cold brew, medium-roast Arabica beans, cold brew bags and freeze-dried instant coffee, delivered across India. Questions? Brew Buddy is here to help.',
  cta: 'Shop coffee',
  secondary: 'Ask Brew Buddy',
}

// "What can Brew Buddy help with?" cards. `question` is sent when the card's button is clicked.
export const HELP_TOPICS = [
  {
    icon: '☕',
    title: 'Brewing at home',
    text: 'Cold brew, French press and instant coffee, step by step.', // kb-002, kb-009, kb-010
    question: 'How do I make cold brew at home?',
  },
  {
    icon: '❄',
    title: 'Storage & freshness',
    text: 'Keep cold brew, beans and instant coffee at their best.', // kb-001, kb-011, kb-012
    question: 'How should I store coffee beans after opening?',
  },
  {
    icon: '⚡',
    title: 'Caffeine facts',
    text: 'About 150 mg in a 200 ml cold brew bottle, about 60 mg in a cup of instant.', // kb-005
    question: 'How much caffeine is in your cold brew?',
  },
  {
    icon: '%',
    title: 'Offers',
    text: 'New here? Code BREW15 gives you 15% off your first order.', // kb-014
    question: 'Is there a discount code for my first order?',
  },
  {
    icon: '🚚',
    title: 'Orders & delivery',
    text: 'Orders ship in 1–2 business days and arrive in 3–7 business days.', // kb-004
    question: 'How long does delivery take?',
  },
  {
    icon: '↺',
    title: 'Returns & help',
    text: 'Damaged or leaking item? Tell us within 48 hours of delivery.', // kb-018
    question: 'What do I do if my bottle arrives damaged?',
  },
]

// kb-002 (ratio, steep time), kb-006 (how to serve).
export const BREW_STEPS = [
  { step: '01', title: 'Mix', text: '1 part coarse-ground coffee with 8 parts cold water.' },
  { step: '02', title: 'Steep', text: 'Leave it in the fridge for 12–16 hours.' },
  { step: '03', title: 'Strain & serve', text: 'Strain, then enjoy it chilled, over ice, or with milk.' },
]

export const STORAGE_TIPS = [
  { title: 'Cold brew', text: 'Keep it refrigerated at 2–6°C. Once opened, finish within 7 days. Never freeze the bottles.' }, // kb-001, kb-011
  { title: 'Coffee beans', text: 'Airtight container, away from sunlight. Use within 4 weeks of opening, and keep them out of the fridge.' }, // kb-001, kb-012
  { title: 'Instant coffee', text: 'Close the jar tightly and always use a dry spoon. Use within 3 months of opening.' }, // kb-012
]

// kb-020
export const SUPPORT_HOURS = 'Support team: Monday to Saturday, 9 am – 7 pm IST, on WhatsApp, email and chat.'
