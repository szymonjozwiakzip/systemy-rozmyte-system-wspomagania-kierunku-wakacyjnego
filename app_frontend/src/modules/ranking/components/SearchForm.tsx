import React, { type ReactElement } from 'react'
import { FaCity, FaCloudSun, FaSnowflake, FaSun, FaUmbrellaBeach } from 'react-icons/fa'
import type { OptionsResponse, RankingQuery } from '../types/types'

type Icon = () => ReactElement
const ICONS: Record<string, Icon> = {
  chlodno: FaSnowflake as unknown as Icon,
  przyjemnie: FaCloudSun as unknown as Icon,
  goraco: FaSun as unknown as Icon,
  city_break: FaCity as unknown as Icon,
  wypoczynek: FaUmbrellaBeach as unknown as Icon,
}
const HINTS: Record<string, string> = {
  chlodno: 'ok. 5–15°C',
  przyjemnie: 'ok. 18–23°C',
  goraco: 'powyżej 25°C',
  city_break: 'kilka dni, zwiedzanie',
  wypoczynek: 'dłuższy pobyt, odpoczynek',
}

interface Props {
  options: OptionsResponse
  query: RankingQuery
  onChange: (query: RankingQuery) => void
}

function Label({ children }: { children: React.ReactNode }) {
  return <div className="mb-2 text-sm font-semibold text-gray-700">{children}</div>
}

function ChoiceCards({
  options,
  value,
  onChange,
}: {
  options: { value: string; label: string }[]
  value: string
  onChange: (v: string) => void
}) {
  return (
    <div
      className="grid gap-2"
      style={{ gridTemplateColumns: `repeat(${options.length}, minmax(0, 1fr))` }}
    >
      {options.map((o) => {
        const Icon = ICONS[o.value]
        const active = o.value === value
        return (
          <button
            key={o.value}
            type="button"
            onClick={() => onChange(o.value)}
            className={`flex flex-col items-center gap-1 rounded-lg border px-2 py-3 text-sm transition-colors ${
              active
                ? 'border-primary bg-fourth font-semibold text-primary'
                : 'border-gray-200 bg-white text-gray-700 hover:border-gray-300'
            }`}
          >
            {Icon && (
              <span className="text-lg">
                <Icon />
              </span>
            )}
            {o.label}
            <span className="text-xs font-normal text-gray-500">{HINTS[o.value]}</span>
          </button>
        )
      })}
    </div>
  )
}

export const SearchForm: React.FC<Props> = ({ options, query, onChange }) => {
  const set = <K extends keyof RankingQuery>(key: K, value: RankingQuery[K]) =>
    onChange({ ...query, [key]: value })

  return (
    <div className="space-y-6">
      <div>
        <Label>Kiedy jedziesz?</Label>
        <div className="grid grid-cols-6 gap-1.5 md:grid-cols-12">
          {options.months.map((m) => {
            const active = Number(m.value) === query.month
            return (
              <button
                key={m.value}
                type="button"
                onClick={() => set('month', Number(m.value))}
                title={m.label}
                className={`rounded-md border py-1.5 text-sm capitalize ${
                  active
                    ? 'border-primary bg-primary font-semibold text-white'
                    : 'border-gray-200 bg-white text-gray-700 hover:border-gray-300'
                }`}
              >
                {m.label.slice(0, 3)}
              </button>
            )
          })}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        <div>
          <Label>Jaka pogoda?</Label>
          <ChoiceCards
            options={options.temperatures}
            value={query.temperature}
            onChange={(v) => set('temperature', v)}
          />
        </div>
        <div>
          <Label>Jaki wyjazd?</Label>
          <ChoiceCards
            options={options.profiles}
            value={query.profile}
            onChange={(v) => set('profile', v)}
          />
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        <div>
          <Label>Skąd wylatujesz?</Label>
          <select
            className="w-full rounded-lg border border-gray-200 bg-white px-3 py-2.5 text-sm"
            value={query.airport}
            onChange={(e) => set('airport', e.target.value)}
          >
            {options.airports.map((a) => (
              <option key={a.value} value={a.value}>
                {a.label}
              </option>
            ))}
          </select>
        </div>
        <div>
          <Label>
            Budżet na nocleg: <span className="text-primary">do ok. {query.budget} zł / noc</span>
          </Label>
          <input
            type="range"
            min={100}
            max={1000}
            step={10}
            value={query.budget}
            onChange={(e) => set('budget', Number(e.target.value))}
            className="mt-2 w-full accent-primary"
            aria-label="Budżet na nocleg"
          />
          <div className="flex justify-between text-xs text-gray-400">
            <span>100 zł</span>
            <span>1000 zł</span>
          </div>
        </div>
      </div>
    </div>
  )
}
