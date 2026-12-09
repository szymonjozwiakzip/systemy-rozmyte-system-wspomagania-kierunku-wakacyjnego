import { render, screen } from '@testing-library/react'
import App from './App'

beforeEach(() => {
  global.fetch = jest.fn(() => Promise.resolve({ ok: true } as Response))
})

test('renders ranking page', () => {
  render(<App />)
  expect(screen.getByRole('heading', { name: /ranking kierunków/i })).toBeInTheDocument()
})
