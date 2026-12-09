import { Outlet } from 'react-router-dom'
import Navbar from '../utils/Navbar'
import { useBackendHealth } from '../api/useBackendHealth'

export function Layout() {
  const backend = useBackendHealth()
  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      {backend === 'down' && (
        <div className="bg-red-50 px-6 py-2 text-center text-sm text-red-700">
          Brak połączenia z serwerem aplikacji.
        </div>
      )}
      <main className="mx-auto max-w-6xl px-6 py-8">
        <Outlet />
      </main>
    </div>
  )
}
