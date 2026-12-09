import React, { useMemo } from 'react'
import {
  Area,
  CartesianGrid,
  ComposedChart,
  Line,
  ReferenceDot,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { AXIS_TEXT, GRID, SURFACE, fmt } from './palette'

export interface Series {
  key: string
  label: string
  color: string
  y: number[]
  area?: boolean
  muted?: boolean
  hideInLegend?: boolean
  legendLabel?: string
}

export interface Marker {
  x: number
  y?: number
  label: string
  color: string
}

interface Props {
  x: number[]
  series: Series[]
  marker?: Marker
  xUnit?: string
  xDigits?: number
  height?: number
}

interface TooltipProps {
  active?: boolean
  label?: string | number
  payload?: readonly { dataKey?: unknown; value?: unknown }[]
}

export const SeriesLegend: React.FC<{ series: Series[] }> = ({ series }) => (
  <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-gray-600">
    {series
      .filter((s) => !s.hideInLegend)
      .map((s) => (
        <span key={s.key} className="flex items-center gap-1.5">
          <span className="h-0.5 w-4 rounded" style={{ backgroundColor: s.color }} />
          {s.legendLabel ?? s.label}
        </span>
      ))}
  </div>
)

// Funkcje przynależności na wspólnej osi x, μ ∈ [0, 1]; opcjonalny znacznik wartości miasta.
export const CurvesChart: React.FC<Props> = ({
  x,
  series,
  marker,
  xUnit = '',
  xDigits = 1,
  height = 180,
}) => {
  const data = useMemo(
    () =>
      x.map((xv, i) => {
        const row: Record<string, number> = { x: xv }
        series.forEach((s) => (row[s.key] = s.y[i]))
        return row
      }),
    [x, series],
  )
  const labels = Object.fromEntries(series.map((s) => [s.key, s.label]))

  const renderTooltip = ({ active, label, payload }: TooltipProps) => {
    if (!active || !payload?.length || label === undefined) return null
    const xValue = Number(label)
    return (
      <div className="rounded-md border border-gray-200 bg-white px-3 py-2 text-xs shadow-sm">
        <div className="mb-1 font-semibold text-gray-800">
          {fmt(xValue, xDigits)} {xUnit}
        </div>
        {payload.map((p) => (
          <div key={String(p.dataKey)} className="flex justify-between gap-4 text-gray-600">
            <span>{labels[String(p.dataKey)]}</span>
            <span className="tabular-nums text-gray-900">μ = {fmt(Number(p.value))}</span>
          </div>
        ))}
      </div>
    )
  }

  return (
    <div>
      {series.length > 1 && <SeriesLegend series={series} />}
      <ResponsiveContainer width="100%" height={height}>
        <ComposedChart data={data} margin={{ top: 12, right: 16, bottom: 4, left: -16 }}>
          <CartesianGrid stroke={GRID} vertical={false} />
          <XAxis
            dataKey="x"
            type="number"
            domain={[x[0], x[x.length - 1]]}
            tick={{ fill: AXIS_TEXT, fontSize: 11 }}
            tickLine={false}
            axisLine={{ stroke: GRID }}
            tickFormatter={(v: number) => `${Math.round(v * 100) / 100}`}
          />
          <YAxis
            domain={[0, 1]}
            ticks={[0, 0.5, 1]}
            tick={{ fill: AXIS_TEXT, fontSize: 11 }}
            tickLine={false}
            axisLine={false}
          />
          <Tooltip content={renderTooltip} />
          {series.map((s) =>
            s.area ? (
              <Area
                key={s.key}
                dataKey={s.key}
                type="linear"
                stroke={s.color}
                strokeWidth={2}
                fill={s.color}
                fillOpacity={0.12}
                dot={false}
                activeDot={{ r: 4, stroke: SURFACE, strokeWidth: 2 }}
                isAnimationActive={false}
              />
            ) : (
              <Line
                key={s.key}
                dataKey={s.key}
                type="linear"
                stroke={s.color}
                strokeOpacity={s.muted ? 0.55 : 1}
                strokeWidth={s.muted ? 1.5 : 2}
                dot={false}
                activeDot={{ r: 4, stroke: SURFACE, strokeWidth: 2 }}
                isAnimationActive={false}
              />
            ),
          )}
          {marker && (
            <ReferenceLine
              x={marker.x}
              stroke="#374151"
              strokeWidth={1}
              label={{ value: marker.label, position: 'top', fill: '#374151', fontSize: 11 }}
            />
          )}
          {marker?.y !== undefined && (
            <ReferenceDot
              x={marker.x}
              y={marker.y}
              r={5}
              fill={marker.color}
              stroke={SURFACE}
              strokeWidth={2}
            />
          )}
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  )
}
