import React from 'react'
import type { Option, OptionsResponse, RankingQuery } from '../types/types'

interface Props {
  options: OptionsResponse
  query: RankingQuery
  onChange: (query: RankingQuery) => void
}

function Segmented({
  options,
  value,
  onChange,
}: {
  options: Option[]
  value: string
  onChange: (v: string) => void
}) {
  return (
    <div className="flex rounded-md bg-gray-100 p-1">
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          onClick={() => onChange(o.value)}
          className={`flex-1 rounded px-2 py-1 text-sm ${
            value === o.value ? 'bg-white font-semibold text-gray-900 shadow-sm' : 'text-gray-600'
          }`}
        >
          {o.label}
        </button>
      ))}
    </div>
  )
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1 block text-xs font-medium uppercase tracking-wide text-gray-500">
        {label}
      </span>
      {children}
    </label>
  )
}

const selectClass = 'w-full rounded-md border border-gray-300 bg-white px-2 py-1.5 text-sm'

export const PreferencesForm: React.FC<Props> = ({ options, query, onChange }) => {
  const set = <K extends keyof RankingQuery>(key: K, value: RankingQuery[K]) =>
    onChange({ ...query, [key]: value })

  return (
    <div className="grid grid-cols-1 gap-4 md:grid-cols-5">
      <Field label="Miesiąc">
        <select
          className={selectClass}
          value={query.month}
          onChange={(e) => set('month', Number(e.target.value))}
        >
          {options.months.map((m) => (
            <option key={m.value} value={m.value}>
              {m.label}
            </option>
          ))}
        </select>
      </Field>
      <Field label="Lotnisko wylotu">
        <select
          className={selectClass}
          value={query.airport}
          onChange={(e) => set('airport', e.target.value)}
        >
          {options.airports.map((a) => (
            <option key={a.value} value={a.value}>
              {a.label}
            </option>
          ))}
        </select>
      </Field>
      <Field label="Temperatura">
        <Segmented
          options={options.temperatures}
          value={query.temperature}
          onChange={(v) => set('temperature', v)}
        />
      </Field>
      <Field label={`Budżet za noc: ${query.budget} PLN`}>
        <input
          type="range"
          min={100}
          max={1000}
          step={10}
          value={query.budget}
          onChange={(e) => set('budget', Number(e.target.value))}
          className="w-full accent-primary"
        />
      </Field>
      <Field label="Profil">
        <Segmented
          options={options.profiles}
          value={query.profile}
          onChange={(v) => set('profile', v)}
        />
      </Field>
    </div>
  )
}
