import React, { type ReactElement } from 'react'
import { FaCheckCircle, FaExclamationTriangle, FaMinusCircle } from 'react-icons/fa'
import type { CityResult } from '../types/types'
import { facts, fit, matchLevel, type Fit } from '../utils/format'

type Icon = () => ReactElement
const FIT_ICON: Record<Fit, { Icon: Icon; className: string; title: string }> = {
  good: { Icon: FaCheckCircle as unknown as Icon, className: 'text-green-600', title: 'pasuje' },
  ok: { Icon: FaMinusCircle as unknown as Icon, className: 'text-gray-400', title: 'częściowo' },
  bad: {
    Icon: FaExclamationTriangle as unknown as Icon,
    className: 'text-amber-500',
    title: 'nie pasuje',
  },
}

function MatchBadge({ score }: { score: number }) {
  const level = matchLevel(score)
  return (
    <span
      className={`whitespace-nowrap rounded-full px-2.5 py-0.5 text-xs font-semibold ${level.className}`}
    >
      {level.label}
    </span>
  )
}

function Facts({ city, airport }: { city: CityResult; airport: string }) {
  return (
    <ul className="space-y-1.5">
      {facts(city, airport).map((f) => {
        const { Icon, className, title } = FIT_ICON[fit(city.compliance[f.key])]
        return (
          <li key={f.key} className="flex items-center gap-2 text-sm">
            <span className={className} title={title}>
              <Icon />
            </span>
            <span className="text-gray-500">{f.label}:</span>
            <span className="text-gray-900">{f.value}</span>
          </li>
        )
      })}
    </ul>
  )
}

export const TopCard: React.FC<{ city: CityResult; airport: string }> = ({ city, airport }) => (
  <article className="flex flex-col rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
    <div className="flex items-start justify-between gap-2">
      <div>
        <div className="text-xs font-semibold uppercase tracking-wide text-gray-400">
          #{city.rank}
        </div>
        <h3 className="text-xl font-bold text-gray-900">{city.city}</h3>
        <div className="text-sm text-gray-500">{city.country}</div>
      </div>
      <MatchBadge score={city.score} />
    </div>
    <div className="mt-4">
      <Facts city={city} airport={airport} />
    </div>
    <p className="mt-4 border-t border-gray-100 pt-3 text-sm text-gray-600">{city.explanation}</p>
  </article>
)

export const ResultRow: React.FC<{ city: CityResult; airport: string }> = ({ city, airport }) => (
  <li className="grid grid-cols-1 gap-2 px-5 py-4 md:grid-cols-[200px_1fr_auto] md:items-center">
    <div>
      <span className="mr-2 text-sm text-gray-400">#{city.rank}</span>
      <span className="font-semibold text-gray-900">{city.city}</span>
      <span className="ml-2 text-xs text-gray-500">{city.country}</span>
    </div>
    <p className="text-sm text-gray-600">{city.explanation}</p>
    <div className="flex items-center gap-3 md:justify-end">
      <span className="whitespace-nowrap text-xs text-gray-500">
        {facts(city, airport)
          .map((f) => f.value.replace('średnio ', '').replace('ok. ', ''))
          .join(' · ')}
      </span>
      <MatchBadge score={city.score} />
    </div>
  </li>
)
