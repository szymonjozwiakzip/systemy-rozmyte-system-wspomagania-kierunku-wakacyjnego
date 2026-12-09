import React, { useEffect, useState } from 'react'
import { useFuzzyModel, useOptions, useRanking } from '../hooks/api'
import type { RankingQuery } from '../types/types'
import { PreferencesForm } from '../components/PreferencesForm'
import { CriteriaLegend, RankingList } from '../components/RankingList'
import { CityDetails } from '../components/CityDetails'

const RankingPage: React.FC = () => {
  const options = useOptions()
  const model = useFuzzyModel()
  const [query, setQuery] = useState<RankingQuery | null>(null)
  const [selected, setSelected] = useState<string | null>(null)
  const ranking = useRanking(query)

  useEffect(() => {
    if (options.data && !query) setQuery(options.data.defaults)
  }, [options.data, query])

  const results = ranking.data?.results ?? []
  const city = results.find((r) => r.city === selected) ?? results[0]
  const error = options.error ?? model.error ?? ranking.error

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold text-gray-800">Ranking kierunków</h1>
      <p className="mt-1 text-sm text-gray-600">
        Ocena rozmyta: zgodność pogody, ceny noclegu i czasu lotu z preferencjami → reguły
        Mamdaniego → dopasowanie 0–1.
      </p>

      {error && (
        <div className="mt-4 rounded-md bg-red-50 px-4 py-3 text-sm text-red-700">
          Nie udało się pobrać danych z backendu: {error}
        </div>
      )}

      {options.data && query && (
        <div className="mt-6 rounded-lg bg-white p-4 shadow-sm">
          <PreferencesForm options={options.data} query={query} onChange={setQuery} />
        </div>
      )}

      {ranking.data && model.data && city && (
        <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-[minmax(320px,2fr)_5fr]">
          <div className={`rounded-lg bg-white shadow-sm ${ranking.loading ? 'opacity-60' : ''}`}>
            <div className="border-b border-gray-100 px-4 py-3">
              <div className="text-sm font-semibold text-gray-800">
                {results.length} kierunków, od najlepiej dopasowanego
              </div>
              <div className="mt-1">
                <CriteriaLegend />
              </div>
            </div>
            <RankingList results={results} selected={city.city} onSelect={setSelected} />
          </div>
          <div className="self-start rounded-lg bg-white p-5 shadow-sm">
            <CityDetails
              city={city}
              criteria={ranking.data.criteria}
              outputX={ranking.data.output_x}
              model={model.data}
              query={ranking.data.query}
            />
          </div>
        </div>
      )}

      <p className="mt-6 text-xs text-gray-400">
        Dane miast są przykładowe (orientacyjne średnie temperatury i ceny wpisane ręcznie). Czas
        lotu to szacunek z odległości po kole wielkim, bez przesiadek.
      </p>
    </div>
  )
}

export default RankingPage
