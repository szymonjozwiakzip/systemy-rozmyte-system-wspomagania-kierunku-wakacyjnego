import React from 'react'
import { useFuzzyModel } from '../../ranking/hooks/api'
import { CurvesChart } from '../../../shared/viz/CurvesChart'
import { CRITERION_COLORS, TERM_COLORS } from '../../../shared/viz/palette'
import { RulesTable } from '../../ranking/components/RulesTable'
import type { NamedCurve } from '../../ranking/types/types'

function Card({
  title,
  note,
  children,
}: {
  title: string
  note?: string
  children: React.ReactNode
}) {
  return (
    <div className="rounded-lg bg-white p-4 shadow-sm">
      <h2 className="text-sm font-semibold text-gray-800">{title}</h2>
      {note && <p className="mb-2 text-xs text-gray-500">{note}</p>}
      {children}
    </div>
  )
}

const termSeries = (curves: NamedCurve[]) =>
  curves.map((c) => ({ key: c.name, label: c.label, color: TERM_COLORS[c.name], y: c.y }))

const ModelPage: React.FC = () => {
  const { data: model, error } = useFuzzyModel()

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold text-gray-800">Model rozmyty</h1>
      <p className="mt-1 text-sm text-gray-600">
        Funkcje przynależności (etap A), termy zmiennych lingwistycznych i bazy reguł profili (etap
        B).
      </p>
      {error && (
        <div className="mt-4 rounded-md bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>
      )}
      {model && (
        <>
          <h2 className="mt-6 text-lg font-semibold text-gray-800">
            Etap A — zgodność z preferencją
          </h2>
          <div className="mt-3 grid grid-cols-1 gap-4 xl:grid-cols-3">
            <Card
              title="Temperatura"
              note="Średnia miesięczna temperatura [°C]; jeden zbiór na preferencję."
            >
              <CurvesChart
                x={model.temperature_sets[0].x}
                series={termSeries(model.temperature_sets)}
                xUnit="°C"
              />
            </Card>
            <Card
              title="Cena noclegu"
              note="Pełna zgodność do budżetu, zero od 1,5 × budżet (przykład: 400 PLN)."
            >
              <CurvesChart
                x={[0, 400, 600, 1000]}
                series={[
                  {
                    key: 'cena',
                    label: 'nocleg w budżecie',
                    color: CRITERION_COLORS.cena,
                    y: [1, 1, 0, 0],
                  },
                ]}
                xUnit="PLN"
                xDigits={0}
              />
            </Card>
            <Card title="Czas lotu" note="Szacowany czas przelotu [h].">
              <CurvesChart
                x={model.flight_set.x}
                series={[
                  {
                    key: 'lot',
                    label: model.flight_set.label,
                    color: CRITERION_COLORS.lot,
                    y: model.flight_set.y,
                  },
                ]}
                xUnit="h"
              />
            </Card>
          </div>

          <h2 className="mt-8 text-lg font-semibold text-gray-800">
            Etap B — zmienne lingwistyczne
          </h2>
          <div className="mt-3 grid grid-cols-1 gap-4 xl:grid-cols-2">
            <Card title="Wejścia: zgodność pogody / ceny / lotu">
              <CurvesChart
                x={model.input_terms[0].x}
                series={termSeries(model.input_terms)}
                xDigits={2}
              />
            </Card>
            <Card title="Wyjście: dopasowanie kierunku">
              <CurvesChart
                x={model.output_terms[0].x}
                series={termSeries(model.output_terms)}
                xDigits={2}
              />
            </Card>
          </div>

          <h2 className="mt-8 text-lg font-semibold text-gray-800">Bazy reguł</h2>
          <div className="mt-3 grid grid-cols-1 gap-4 2xl:grid-cols-2">
            {model.profiles.map((p) => (
              <Card key={p.profile} title={p.label}>
                <RulesTable rules={p.rules} />
              </Card>
            ))}
          </div>
        </>
      )}
    </div>
  )
}

export default ModelPage
