import React from 'react'
import type {
  CityResult,
  CriterionModel,
  FuzzyModel,
  RankingQuery,
} from '../../ranking/types/types'
import { CurvesChart, type Series } from '../../../shared/viz/CurvesChart'
import { ACCENT, CRITERION_COLORS, CRITERION_LABELS, fmt } from '../../../shared/viz/palette'
import { RulesTable } from './RulesTable'

interface Props {
  city: CityResult
  criteria: CriterionModel[]
  outputX: number[]
  model: FuzzyModel
  query: RankingQuery
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg bg-gray-50 px-3 py-2">
      <div className="text-xs text-gray-500">{label}</div>
      <div className="text-lg font-semibold tabular-nums text-gray-900">{value}</div>
    </div>
  )
}

function Section({
  step,
  title,
  children,
}: {
  step: string
  title: string
  children: React.ReactNode
}) {
  return (
    <section className="mt-6">
      <h3 className="mb-3 flex items-baseline gap-2 text-sm font-semibold text-gray-800">
        <span className="rounded bg-gray-800 px-1.5 py-0.5 text-xs text-white">{step}</span>
        {title}
      </h3>
      {children}
    </section>
  )
}

const OUTPUT_TERM_GRAY = '#9ca3af'

const cityValue = (city: CityResult, criterion: string) =>
  ({ pogoda: city.temperature, cena: city.price_night, lot: city.flight_hours })[criterion] ?? 0

export const CityDetails: React.FC<Props> = ({ city, criteria, outputX, model, query }) => {
  const profile = model.profiles.find((p) => p.profile === query.profile)
  const outputSeries: Series[] = [
    ...model.output_terms.map((t, i) => ({
      key: t.name,
      label: `term „${t.label}”`,
      legendLabel: `termy wyjścia: ${model.output_terms.map((o) => o.label).join(' · ')}`,
      color: OUTPUT_TERM_GRAY,
      y: t.y,
      muted: true,
      hideInLegend: i > 0,
    })),
    {
      key: 'agg',
      label: 'zbiór wynikowy (agregacja)',
      color: ACCENT,
      y: city.aggregated,
      area: true,
    },
  ]

  return (
    <div>
      <div className="flex items-baseline justify-between">
        <h2 className="text-xl font-bold text-gray-900">
          {city.city} <span className="text-sm font-normal text-gray-500">{city.country}</span>
        </h2>
        <span className="text-sm text-gray-500">#{city.rank} w rankingu</span>
      </div>
      <p className="mt-1 text-sm text-gray-700">{city.explanation}</p>
      <div className="mt-3 grid grid-cols-2 gap-2 md:grid-cols-4">
        <Stat label="Dopasowanie" value={fmt(city.score)} />
        <Stat label="Temperatura (śr. mies.)" value={`${fmt(city.temperature, 1)} °C`} />
        <Stat label="Nocleg" value={`${Math.round(city.price_night)} PLN`} />
        <Stat label={`Lot z ${query.airport}`} value={`${fmt(city.flight_hours, 1)} h`} />
      </div>

      <Section step="A" title="Zgodność kryteriów z preferencjami (funkcje przynależności)">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          {criteria.map((c) => {
            const value = cityValue(city, c.criterion)
            const mu = city.compliance[c.criterion]
            return (
              <div key={c.criterion} className="rounded-lg border border-gray-100 p-3">
                <div className="text-sm font-medium text-gray-800">
                  {CRITERION_LABELS[c.criterion]}: „{c.set_label}”
                </div>
                <div className="text-xs text-gray-500">
                  {fmt(value, 1)} {c.unit} → zgodność μ = <b className="text-gray-900">{fmt(mu)}</b>
                </div>
                <CurvesChart
                  x={c.curve.x}
                  series={[
                    {
                      key: 'mf',
                      label: c.set_label,
                      color: CRITERION_COLORS[c.criterion],
                      y: c.curve.y,
                    },
                  ]}
                  marker={{
                    x: value,
                    y: mu,
                    label: city.city,
                    color: CRITERION_COLORS[c.criterion],
                  }}
                  xUnit={c.unit}
                  height={160}
                />
              </div>
            )
          })}
        </div>
      </Section>

      <Section
        step="B"
        title={`Rozmycie zgodności i reguły Mamdaniego — profil ${profile?.label ?? ''}`}
      >
        <table className="mb-4 text-sm">
          <thead>
            <tr className="text-left text-xs uppercase tracking-wide text-gray-500">
              <th className="pr-6 font-medium">Zgodność</th>
              {model.input_terms.map((t) => (
                <th key={t.name} className="pr-6 font-medium">
                  {t.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {Object.entries(city.term_degrees).map(([crit, degrees]) => (
              <tr key={crit}>
                <td className="flex items-center gap-1.5 pr-6 text-gray-700">
                  <span
                    className="h-2 w-2 rounded-full"
                    style={{ backgroundColor: CRITERION_COLORS[crit] }}
                  />
                  {CRITERION_LABELS[crit]} ({fmt(city.compliance[crit])})
                </td>
                {model.input_terms.map((t) => (
                  <td
                    key={t.name}
                    className={`pr-6 tabular-nums ${degrees[t.name] > 0 ? 'font-semibold text-gray-900' : 'text-gray-400'}`}
                  >
                    {fmt(degrees[t.name])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        {profile && <RulesTable rules={profile.rules} activations={city.activations} />}
      </Section>

      <Section step="C" title="Agregacja i defuzyfikacja (środek ciężkości)">
        <p className="mb-2 text-xs text-gray-500">
          Każda reguła obcina swój term wyjściowy na poziomie siły aktywacji, zbiór wynikowy to ich
          maksimum. Wynik = środek ciężkości pola.
        </p>
        <CurvesChart
          x={outputX}
          series={outputSeries}
          marker={{ x: city.score, label: `wynik ${fmt(city.score)}`, color: ACCENT }}
          xDigits={2}
          height={220}
        />
      </Section>
    </div>
  )
}
