import React, { type ReactElement } from 'react'
import { FaPlaneDeparture } from 'react-icons/fa'
import { Link, useLocation } from 'react-router-dom'
import { NAV_ROUTES } from './navRoutes'

// react-icons' IconType return type isn't assignable under this TypeScript version; cast to a plain component.
const BrandIcon = FaPlaneDeparture as unknown as () => ReactElement

const Navbar: React.FC = () => {
  const location = useLocation()
  return (
    <header className="border-b border-gray-200 bg-white">
      <div className="mx-auto flex max-w-6xl items-center gap-8 px-6 py-4">
        <Link to="/" className="flex items-center gap-2 text-lg font-bold text-primary">
          <BrandIcon />
          Dokąd na wakacje?
        </Link>
        <nav className="flex gap-1">
          {NAV_ROUTES.map((route) => (
            <Link
              key={route.to}
              to={route.to}
              className={`rounded-md px-3 py-1.5 text-sm ${
                location.pathname === route.to
                  ? 'bg-fourth font-semibold text-primary'
                  : 'text-gray-600 hover:bg-gray-100'
              }`}
            >
              {route.label}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  )
}

export default Navbar
