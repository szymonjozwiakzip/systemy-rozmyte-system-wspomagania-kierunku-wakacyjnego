"""Kontrole z sekcji 5 koncepcji (09_12.md)."""

import pytest

from app.services.cities.repository import load_cities
from app.services.fuzzy.mamdani import infer
from app.services.fuzzy.membership import TemperaturePreference, weather_compliance
from app.services.fuzzy.rules import RULES, Criterion, Profile
from app.services.ranking.service import Preferences, rank


def prefs(**kwargs) -> Preferences:
    base = {
        "month": 7,
        "airport": "WAW",
        "temperature": TemperaturePreference.PLEASANT,
        "budget": 400.0,
        "profile": Profile.CITY_BREAK,
    }
    return Preferences(**(base | kwargs))


def mean_top_temperature(results, n: int = 5) -> float:
    return sum(r.temperature for r in results[:n]) / n


def test_example_from_concept():
    assert weather_compliance(23, TemperaturePreference.PLEASANT) > 0.9
    assert weather_compliance(34, TemperaturePreference.PLEASANT) < 0.1


def test_cold_to_hot_moves_ranking_to_warmer_cities():
    cold = rank(prefs(temperature=TemperaturePreference.COLD, budget=800))
    hot = rank(prefs(temperature=TemperaturePreference.HOT, budget=800))
    assert mean_top_temperature(hot) > mean_top_temperature(cold) + 5


def test_long_flight_hurts_city_break_more_than_leisure():
    compliance = {Criterion.WEATHER: 1.0, Criterion.PRICE: 1.0, Criterion.FLIGHT: 0.1}
    city_break = infer(compliance, RULES[Profile.CITY_BREAK]).score
    leisure = infer(compliance, RULES[Profile.LEISURE]).score
    assert city_break < leisure


@pytest.mark.parametrize("profile", list(Profile))
def test_small_input_change_gives_no_jump(profile):
    base = infer({Criterion.WEATHER: 0.6, Criterion.PRICE: 0.7, Criterion.FLIGHT: 0.8}, RULES[profile]).score
    nudged = infer({Criterion.WEATHER: 0.62, Criterion.PRICE: 0.7, Criterion.FLIGHT: 0.8}, RULES[profile]).score
    assert abs(base - nudged) < 0.05


def test_small_budget_change_gives_no_jump():
    a = {r.city.name: r.inference.score for r in rank(prefs(budget=400))}
    b = {r.city.name: r.inference.score for r in rank(prefs(budget=410))}
    assert max(abs(a[k] - b[k]) for k in a) < 0.1


def test_scores_in_unit_range():
    for r in rank(prefs()):
        assert 0.0 <= r.inference.score <= 1.0
    assert len(load_cities()) > 0
