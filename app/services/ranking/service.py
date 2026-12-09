from dataclasses import dataclass

from app.services.cities.repository import City, estimate_flight_hours, haversine_km, load_airports, load_cities
from app.services.fuzzy.mamdani import InferenceResult, infer
from app.services.fuzzy.membership import TemperaturePreference, flight_compliance, price_compliance, weather_compliance
from app.services.fuzzy.rules import RULES, Criterion, Profile
from app.services.ranking.explanation import explain


@dataclass(frozen=True)
class Preferences:
    month: int
    airport: str
    temperature: TemperaturePreference
    budget: float
    profile: Profile


@dataclass(frozen=True)
class CityScore:
    city: City
    temperature: float
    distance_km: float
    flight_hours: float
    compliance: dict[Criterion, float]
    inference: InferenceResult
    explanation: str


class UnknownAirportError(ValueError):
    pass


def score_city(city: City, prefs: Preferences) -> CityScore:
    origin = load_airports().get(prefs.airport)
    if origin is None:
        raise UnknownAirportError(prefs.airport)
    temperature = city.temperatures[prefs.month - 1]
    distance = haversine_km(origin.lat, origin.lon, city.lat, city.lon)
    hours = estimate_flight_hours(distance)
    compliance = {
        Criterion.WEATHER: weather_compliance(temperature, prefs.temperature),
        Criterion.PRICE: price_compliance(city.price_night, prefs.budget),
        Criterion.FLIGHT: flight_compliance(hours),
    }
    return CityScore(
        city=city,
        temperature=temperature,
        distance_km=distance,
        flight_hours=hours,
        compliance=compliance,
        inference=infer(compliance, RULES[prefs.profile]),
        explanation=explain(compliance),
    )


def rank(prefs: Preferences) -> list[CityScore]:
    scores = [score_city(city, prefs) for city in load_cities()]
    # Mamdani z centroidem często daje remisy (np. sufit termu „wysokie”); rozstrzyga średnia zgodność kryteriów.
    return sorted(scores, key=lambda s: (s.inference.score, sum(s.compliance.values())), reverse=True)
