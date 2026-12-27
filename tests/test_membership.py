import pytest

from src.fuzzy.membership import flight_fit, price_fit, weather_fit


def test_pleasant_preference_matches_concept_example():
    assert weather_fit(23.0, "przyjemnie") >= 0.85
    assert weather_fit(34.0, "przyjemnie") <= 0.15


def test_same_temperature_depends_on_preference():
    cool_city = 12.0
    assert weather_fit(cool_city, "chłodno") > weather_fit(cool_city, "gorąco")
    hot_city = 31.0
    assert weather_fit(hot_city, "gorąco") > weather_fit(hot_city, "chłodno")


def test_small_budget_overshoot_lowers_price_fit_partially():
    budget = 100.0
    assert price_fit(90.0, budget) == pytest.approx(1.0)
    overshoot = price_fit(110.0, budget)
    assert 0.4 < overshoot < 1.0
    assert price_fit(170.0, budget) == pytest.approx(0.0)


def test_short_flight_has_higher_fit_than_long_flight():
    assert flight_fit(1.5) > flight_fit(4.0) > flight_fit(6.5)
    assert flight_fit(1.5) == pytest.approx(1.0)
    assert flight_fit(6.5) == pytest.approx(0.0)
