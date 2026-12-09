export interface Option {
  value: string
  label: string
}

export interface RankingQuery {
  month: number
  airport: string
  temperature: string
  budget: number
  profile: string
}

export interface OptionsResponse {
  months: Option[]
  airports: Option[]
  temperatures: Option[]
  profiles: Option[]
  defaults: RankingQuery
}

export interface Curve {
  x: number[]
  y: number[]
}

export interface NamedCurve extends Curve {
  name: string
  label: string
}

export interface CriterionModel {
  criterion: string
  label: string
  unit: string
  set_label: string
  curve: Curve
}

export interface RuleActivation {
  rule_id: string
  strength: number
}

export interface CityResult {
  rank: number
  city: string
  country: string
  airport: string
  lat: number
  lon: number
  temperature: number
  price_night: number
  distance_km: number
  flight_hours: number
  compliance: Record<string, number>
  term_degrees: Record<string, Record<string, number>>
  activations: RuleActivation[]
  aggregated: number[]
  score: number
  explanation: string
}

export interface RankingResponse {
  query: RankingQuery
  criteria: CriterionModel[]
  output_x: number[]
  results: CityResult[]
}

export interface RuleCondition {
  criterion: string
  terms: string[]
}

export interface Rule {
  id: string
  conditions: RuleCondition[]
  output: string
}

export interface ProfileRules {
  profile: string
  label: string
  rules: Rule[]
}

export interface FuzzyModel {
  temperature_sets: NamedCurve[]
  flight_set: NamedCurve
  input_terms: NamedCurve[]
  output_terms: NamedCurve[]
  profiles: ProfileRules[]
}
