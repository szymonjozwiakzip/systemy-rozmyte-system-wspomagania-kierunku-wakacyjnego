export interface NavRoute {
  to: string
  label: string
}

export const NAV_ROUTES: NavRoute[] = [
  { to: '/szukaj', label: 'Znajdź kierunek' },
  { to: '/jak-to-dziala', label: 'Jak to działa' },
]
