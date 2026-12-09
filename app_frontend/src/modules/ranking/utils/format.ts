import type { CityResult } from '../types/types'

export interface MatchLevel {
  label: string
  className: string
}

// Słowna ocena dopasowania zamiast surowej liczby 0-1.
export function matchLevel(score: number): MatchLevel {
  if (score >= 0.7) return { label: 'Świetnie pasuje', className: 'bg-green-100 text-green-800' }
  if (score >= 0.5) return { label: 'Dobrze pasuje', className: 'bg-teal-100 text-teal-800' }
  if (score >= 0.3) return { label: 'Częściowo pasuje', className: 'bg-amber-100 text-amber-800' }
  return { label: 'Słabo pasuje', className: 'bg-gray-100 text-gray-600' }
}

export function formatFlight(hours: number): string {
  const total = Math.round((hours * 60) / 5) * 5
  const h = Math.floor(total / 60)
  const m = total % 60
  if (h === 0) return `${m} min`
  return m === 0 ? `${h} h` : `${h} h ${m} min`
}

export const formatTemp = (t: number) => `${Math.round(t)}°C`
export const formatPrice = (p: number) => `${Math.round(p)} zł`

export type Fit = 'good' | 'ok' | 'bad'

export function fit(compliance: number): Fit {
  if (compliance >= 0.7) return 'good'
  if (compliance >= 0.4) return 'ok'
  return 'bad'
}

export const facts = (city: CityResult, airport: string) => [
  { key: 'pogoda', label: 'Pogoda', value: `średnio ${formatTemp(city.temperature)}` },
  { key: 'cena', label: 'Nocleg', value: `ok. ${formatPrice(city.price_night)} / noc` },
  { key: 'lot', label: `Lot z ${airport}`, value: `ok. ${formatFlight(city.flight_hours)}` },
]
