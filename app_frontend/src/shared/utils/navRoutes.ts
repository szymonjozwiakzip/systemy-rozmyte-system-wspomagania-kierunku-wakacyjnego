export type NavIcon = 'ranking'

export interface NavRoute {
  to: string
  label: string
  icon: NavIcon
}

export const NAV_ROUTES: NavRoute[] = [{ to: '/ranking', label: 'Ranking', icon: 'ranking' }]
