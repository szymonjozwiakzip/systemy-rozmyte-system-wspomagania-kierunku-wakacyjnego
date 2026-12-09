// Paleta wykresów (light). Kryteria = tożsamość (3 pierwsze sloty kategorialne, przechodzą CVD all-pairs).
// Termy niska/średnia/wysoka = porządek, więc jedna barwa od jasnej do ciemnej.
export const CRITERION_COLORS: Record<string, string> = {
  pogoda: '#257de0',
  cena: '#f47230',
  lot: '#00b894',
}

export const TERM_COLORS: Record<string, string> = {
  niska: '#84b9f3',
  srednia: '#257de0',
  wysoka: '#0f4a96',
  niskie: '#84b9f3',
  srednie: '#257de0',
  wysokie: '#0f4a96',
  chlodno: '#84b9f3',
  przyjemnie: '#257de0',
  goraco: '#0f4a96',
}

export const ACCENT = '#257de0'
export const GRID = '#e5e7eb'
export const AXIS_TEXT = '#6b7280'
export const SURFACE = '#ffffff'

export const TERM_LABELS: Record<string, string> = {
  niska: 'niska',
  srednia: 'średnia',
  wysoka: 'wysoka',
  niskie: 'niskie',
  srednie: 'średnie',
  wysokie: 'wysokie',
}

export const CRITERION_LABELS: Record<string, string> = {
  pogoda: 'pogoda',
  cena: 'cena',
  lot: 'lot',
}

export const fmt = (v: number, digits = 2) => v.toFixed(digits).replace('.', ',')
