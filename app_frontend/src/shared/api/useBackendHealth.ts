import { useEffect, useState } from 'react'

export type BackendStatus = 'checking' | 'up' | 'down'

export function useBackendHealth(): BackendStatus {
  const [status, setStatus] = useState<BackendStatus>('checking')

  useEffect(() => {
    let cancelled = false
    fetch('/health')
      .then((res) => !cancelled && setStatus(res.ok ? 'up' : 'down'))
      .catch(() => !cancelled && setStatus('down'))
    return () => {
      cancelled = true
    }
  }, [])

  return status
}
