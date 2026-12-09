import React, { type ReactElement } from 'react'
import { FaChartArea, FaListOl, FaPlaneDeparture } from 'react-icons/fa'
import { Link, useLocation } from 'react-router-dom'
import { useBackendHealth } from '../api/useBackendHealth'
import { NAV_ROUTES, type NavIcon } from './navRoutes'

// react-icons' IconType return type isn't assignable under this TypeScript version; cast to a plain component.
const BrandIcon = FaPlaneDeparture as unknown as () => ReactElement
const RankingIcon = FaListOl as unknown as () => ReactElement
const ModelIcon = FaChartArea as unknown as () => ReactElement

const ICONS: Record<NavIcon, ReactElement> = {
  ranking: <RankingIcon />,
  model: <ModelIcon />,
}

const STATUS_LABEL = { checking: 'sprawdzam…', up: 'online', down: 'offline' }
const STATUS_DOT = { checking: 'bg-gray-400', up: 'bg-green-500', down: 'bg-red-500' }

const Navbar: React.FC = () => {
  const location = useLocation()
  const backend = useBackendHealth()

  return (
    <aside className="fixed left-0 top-0 flex h-screen w-56 flex-col bg-gray-800 text-white">
      <div className="border-b border-gray-700 p-6">
        <div className="flex items-center gap-2 text-xl font-bold">
          <BrandIcon />
          Fuzzy Travel
        </div>
        <div className="mt-1 text-sm text-gray-400">wybór kierunku wakacyjnego</div>
      </div>
      <nav className="flex-1 space-y-2 px-4 py-6">
        {NAV_ROUTES.map((route) => (
          <Link
            key={route.to}
            to={route.to}
            className={`flex items-center space-x-3 rounded px-2 py-2 hover:bg-gray-700 ${
              location.pathname === route.to ? 'bg-gray-700' : ''
            }`}
          >
            {ICONS[route.icon]}
            <span>{route.label}</span>
          </Link>
        ))}
      </nav>
      <div className="flex items-center gap-2 border-t border-gray-700 px-4 py-3 text-sm text-gray-400">
        <span className={`h-2 w-2 rounded-full ${STATUS_DOT[backend]}`} />
        backend: {STATUS_LABEL[backend]}
      </div>
    </aside>
  )
}

export default Navbar
