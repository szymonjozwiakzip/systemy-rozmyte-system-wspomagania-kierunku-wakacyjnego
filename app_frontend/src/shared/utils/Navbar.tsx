import React, { type ReactElement } from 'react'
import { FaPlaneDeparture } from 'react-icons/fa'
import { Link } from 'react-router-dom'

// react-icons' IconType return type isn't assignable under this TypeScript version; cast to a plain component.
const BrandIcon = FaPlaneDeparture as unknown as () => ReactElement

const Navbar: React.FC = () => (
  <header className="border-b border-gray-200 bg-white">
    <div className="mx-auto flex max-w-6xl items-center px-6 py-4">
      <Link to="/" className="flex items-center gap-2 text-lg font-bold text-primary">
        <BrandIcon />
        Dokąd na wakacje?
      </Link>
    </div>
  </header>
)

export default Navbar
