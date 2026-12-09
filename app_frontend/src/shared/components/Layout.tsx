import { Outlet } from 'react-router-dom'
import Navbar from '../utils/Navbar'

export function Layout() {
  return (
    <div className="min-h-screen bg-gray-100">
      <Navbar />
      <main className="min-h-screen pl-56">
        <Outlet />
      </main>
    </div>
  )
}
