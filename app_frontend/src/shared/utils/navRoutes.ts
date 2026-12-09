export type NavIcon = 'ranking' | 'model'

export interface NavRoute {
  to: string
  label: string
  icon: NavIcon
}

export const NAV_ROUTES: NavRoute[] = [
  { to: '/ranking', label: 'Ranking', icon: 'ranking' },
  { to: '/model', label: 'Model rozmyty', icon: 'model' },
]
