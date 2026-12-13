// Run with:  cd frontend && npm test   (Node's built-in test runner, no extra packages)
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { buildHistory } from '../src/lib/chatHistory.js'

const msg = (role, text, extra = {}) => ({ id: Math.random(), role, text, time: new Date(), ...extra })

test('buildHistory: maps roles and keeps the order', () => {
  const history = buildHistory([msg('user', 'Where is my order?'), msg('bot', 'Please share your order number.')], 6)
  assert.deepEqual(history, [
    { role: 'user', content: 'Where is my order?' },
    { role: 'assistant', content: 'Please share your order number.' },
  ])
})

test('buildHistory: leaves out the welcome message and error bubbles', () => {
  const history = buildHistory([
    msg('bot', 'Hi! I am Brew Buddy.', { isWelcome: true }),
    msg('user', 'hello'),
    msg('bot', 'Could not reach Brew Buddy.', { isError: true, retryText: 'hello' }),
  ], 6)
  assert.deepEqual(history, [{ role: 'user', content: 'hello' }])
})

test('buildHistory: keeps only the newest messages', () => {
  const messages = Array.from({ length: 10 }, (_, i) => msg(i % 2 ? 'bot' : 'user', `m${i}`))
  const history = buildHistory(messages, 6)
  assert.equal(history.length, 6)
  assert.equal(history[0].content, 'm4')
  assert.equal(history.at(-1).content, 'm9')
})

test('buildHistory: a new chat has no history', () => {
  assert.deepEqual(buildHistory([msg('bot', 'Welcome!', { isWelcome: true })], 6), [])
})
