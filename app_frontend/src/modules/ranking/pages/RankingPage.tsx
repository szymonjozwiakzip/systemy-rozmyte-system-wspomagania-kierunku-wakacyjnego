import React, { useEffect, useState } from 'react'
import { useOptions, useRanking } from '../hooks/api'
import type { RankingQuery } from '../types/types'
import { SearchForm } from '../components/SearchForm'
import { ResultRow, TopCard } from '../components/Results'

const TOP = 3
const COLLAPSED_REST = 7

const RankingPage: React.FC = () => {
  const options = useOptions()
  const [query, setQuery] = useState<RankingQuery | null>(null)
  const [showAll, setShowAll] = useState(false)
  const ranking = useRanking(query)

  useEffect(() => {
    if (options.data && !query) setQuery(options.data.defaults)
  }, [options.data, query])

  const results = ranking.data?.results ?? []
  const airport = ranking.data?.query.airport ?? ''
  const rest = results.slice(TOP)
  const visibleRest = showAll ? rest : rest.slice(0, COLLAPSED_REST)
  const error = options.error ?? ranking.error

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900">Dokąd pojechać?</h1>
      <p className="mt-2 text-gray-600">
        Powiedz, czego szukasz — dobierzemy kierunki, które najlepiej pasują do Twoich preferencji.
      </p>

      {error && (
        <div className="mt-4 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
          Nie udało się pobrać danych. Spróbuj odświeżyć stronę.
        </div>
      )}

      {options.data && query && (
        <section className="mt-6 rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
          <SearchForm options={options.data} query={query} onChange={setQuery} />
        </section>
      )}

      {results.length > 0 && (
        <section className={`mt-10 transition-opacity ${ranking.loading ? 'opacity-60' : ''}`}>
          <h2 className="text-xl font-bold text-gray-900">Najlepiej dopasowane</h2>
          <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-3">
            {results.slice(0, TOP).map((city) => (
              <TopCard key={city.city} city={city} airport={airport} />
            ))}
          </div>

          {rest.length > 0 && (
            <>
              <h2 className="mt-10 text-lg font-semibold text-gray-900">Pozostałe kierunki</h2>
              <ul className="mt-3 divide-y divide-gray-100 rounded-xl border border-gray-200 bg-white">
                {visibleRest.map((city) => (
                  <ResultRow key={city.city} city={city} airport={airport} />
                ))}
              </ul>
              {rest.length > COLLAPSED_REST && (
                <button
                  type="button"
                  onClick={() => setShowAll(!showAll)}
                  className="mt-3 text-sm font-semibold text-primary hover:underline"
                >
                  {showAll ? 'Pokaż mniej' : `Pokaż wszystkie (${results.length})`}
                </button>
              )}
            </>
          )}
        </section>
      )}

      <p className="mt-10 text-xs text-gray-400">
        Temperatury to średnie miesięczne, ceny noclegów są orientacyjne, a czas lotu szacujemy z
        odległości (bez przesiadek). Dane w tej wersji są przykładowe.
      </p>
    </div>
  )
}

export default RankingPage
