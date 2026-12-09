import { useEffect, useState } from 'react'
import type { FuzzyModel, OptionsResponse, RankingQuery, RankingResponse } from '../types/types'

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init)
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`)
  return res.json() as Promise<T>
}

function useFetch<T>(url: string): { data: T | null; error: string | null } {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState<string | null>(null)
  useEffect(() => {
    request<T>(url)
      .then(setData)
      .catch((e: Error) => setError(e.message))
  }, [url])
  return { data, error }
}

export const useOptions = () => useFetch<OptionsResponse>('/api/options')
export const useFuzzyModel = () => useFetch<FuzzyModel>('/api/model')

export function useRanking(query: RankingQuery | null, delayMs = 250) {
  const [data, setData] = useState<RankingResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (!query) return
    let cancelled = false
    const timer = setTimeout(() => {
      setLoading(true)
      request<RankingResponse>('/api/ranking', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(query),
      })
        .then((res) => {
          if (cancelled) return
          setData(res)
          setError(null)
        })
        .catch((e: Error) => !cancelled && setError(e.message))
        .finally(() => !cancelled && setLoading(false))
    }, delayMs)
    return () => {
      cancelled = true
      clearTimeout(timer)
    }
  }, [query, delayMs])

  return { data, error, loading }
}
