from pydantic import BaseModel, Field

from app.services.fuzzy.membership import TemperaturePreference
from app.services.fuzzy.rules import Profile


class RankingRequest(BaseModel):
    month: int = Field(7, ge=1, le=12)
    airport: str = "WAW"
    temperature: TemperaturePreference = TemperaturePreference.PLEASANT
    budget: float = Field(400, gt=0, description="Orientacyjny budżet za noc [PLN]")
    profile: Profile = Profile.CITY_BREAK


class Curve(BaseModel):
    x: list[float]
    y: list[float]


class NamedCurve(Curve):
    name: str
    label: str


class CriterionModel(BaseModel):
    criterion: str
    label: str
    unit: str
    set_label: str
    curve: Curve


class RuleActivationOut(BaseModel):
    rule_id: str
    strength: float


class CityResult(BaseModel):
    rank: int
    city: str
    country: str
    airport: str
    lat: float
    lon: float
    temperature: float
    price_night: float
    distance_km: float
    flight_hours: float
    compliance: dict[str, float]
    term_degrees: dict[str, dict[str, float]]
    activations: list[RuleActivationOut]
    aggregated: list[float]
    score: float
    explanation: str


class RankingResponse(BaseModel):
    query: RankingRequest
    criteria: list[CriterionModel]
    output_x: list[float]
    results: list[CityResult]


class RuleCondition(BaseModel):
    criterion: str
    terms: list[str]


class RuleOut(BaseModel):
    id: str
    conditions: list[RuleCondition]
    output: str


class ProfileRules(BaseModel):
    profile: str
    label: str
    rules: list[RuleOut]


class FuzzyModelResponse(BaseModel):
    temperature_sets: list[NamedCurve]
    flight_set: NamedCurve
    input_terms: list[NamedCurve]
    output_terms: list[NamedCurve]
    profiles: list[ProfileRules]


class Option(BaseModel):
    value: str
    label: str


class OptionsResponse(BaseModel):
    months: list[Option]
    airports: list[Option]
    temperatures: list[Option]
    profiles: list[Option]
    defaults: RankingRequest
