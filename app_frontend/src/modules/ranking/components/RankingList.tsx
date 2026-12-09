import React from 'react'
import type { CityResult } from '../types/types'
import { ACCENT, CRITERION_COLORS, CRITERION_LABELS, fmt } from '../../../shared/viz/palette'

interface Props {
  results: CityResult[]
  selected: string | null
  onSelect: (city: string) => void
}

function Meter({
  value,
  color,
  height = 'h-2',
}: {
  value: number
  color: string
  height?: string
}) {
  return (
    <div className={`w-full rounded-full bg-gray-100 ${height}`}>
      <div
        className={`${height} rounded-full`}
        style={{ width: `${Math.max(value * 100, 1)}%`, backgroundColor: color }}
      />
    </div>
  )
}

export const CriteriaLegend: React.FC = () => (
  <div className="flex gap-4 text-xs text-gray-600">
    {Object.entries(CRITERION_COLORS).map(([key, color]) => (
      <span key={key} className="flex items-center gap-1.5">
        <span className="h-2 w-2 rounded-full" style={{ backgroundColor: color }} />
        zgodność: {CRITERION_LABELS[key]}
      </span>
    ))}
  </div>
)

export const RankingList: React.FC<Props> = ({ results, selected, onSelect }) => (
  <ol className="divide-y divide-gray-100">
    {results.map((r) => (
      <li key={r.city}>
        <button
          type="button"
          onClick={() => onSelect(r.city)}
          className={`w-full px-4 py-3 text-left transition-colors hover:bg-gray-50 ${
            selected === r.city ? 'bg-blue-50 hover:bg-blue-50' : ''
          }`}
        >
          <div className="flex items-baseline gap-3">
            <span className="w-6 text-right text-sm tabular-nums text-gray-400">{r.rank}.</span>
            <span className="font-semibold text-gray-900">{r.city}</span>
            <span className="text-xs text-gray-500">{r.country}</span>
            <span className="ml-auto text-sm font-semibold tabular-nums text-gray-900">
              {fmt(r.score)}
            </span>
          </div>
          <div className="mt-1.5 pl-9">
            <Meter value={r.score} color={ACCENT} height="h-2.5" />
            <div className="mt-1.5 grid grid-cols-3 gap-2" title="zgodność: pogoda / cena / lot">
              {Object.entries(CRITERION_COLORS).map(([key, color]) => (
                <Meter key={key} value={r.compliance[key]} color={color} height="h-1" />
              ))}
            </div>
            <p className="mt-1.5 text-xs text-gray-600">{r.explanation}</p>
          </div>
        </button>
      </li>
    ))}
  </ol>
)
