from src.config import CITIES_SAMPLE_CSV
from src.ranking import rank_destinations, score_cities
from src.schema import load_cities_csv, ranking_candidates


def _full_ranking(**overrides):
    preferences = {
        "month": 7,
        "departure_airport": "POZ",
        "temperature_preference": "przyjemnie",
        "budget_per_night": 100,
        "profile": "city_break",
        "top_n": None,
    }
    preferences.update(overrides)
    return rank_destinations(preferences, cities_path=CITIES_SAMPLE_CSV, top_n=None)


def test_ranking_returns_requested_columns_and_unit_scores():
    ranking = rank_destinations(
        {"month": 7, "departure_airport": "POZ", "top_n": 5},
        cities_path=CITIES_SAMPLE_CSV,
    )
    expected = {
        "rank",
        "city_name",
        "temp_c",
        "price_per_night",
        "flight_hours",
        "weather_fit",
        "price_fit",
        "flight_fit",
        "score",
        "explanation",
    }
    assert expected.issubset(ranking.columns)
    assert ranking["score"].between(0, 1).all()
    assert ranking["rank"].tolist() == list(range(1, len(ranking) + 1))
    assert ranking["explanation"].str.len().min() > 10


def test_temperature_preference_changes_ranking_direction():
    cool = _full_ranking(temperature_preference="chłodno")
    hot = _full_ranking(temperature_preference="gorąco")
    cool_top = set(cool.head(3)["city_id"])
    hot_top = set(hot.head(3)["city_id"])
    assert cool_top != hot_top
    oslo_cool = float(cool.loc[cool["city_id"] == "oslo", "weather_fit"].iloc[0])
    oslo_hot = float(hot.loc[hot["city_id"] == "oslo", "weather_fit"].iloc[0])
    athens_cool = float(cool.loc[cool["city_id"] == "athens", "weather_fit"].iloc[0])
    athens_hot = float(hot.loc[hot["city_id"] == "athens", "weather_fit"].iloc[0])
    assert oslo_cool > oslo_hot
    assert athens_hot > athens_cool


def test_long_flight_hurts_city_break_more_than_leisure():
    city_break = _full_ranking(profile="city_break")
    leisure = _full_ranking(profile="wypoczynek")
    merged = city_break.merge(leisure, on="city_id", suffixes=("_cb", "_wy"))
    distant = merged.loc[merged["flight_hours_cb"] >= 3.0]
    assert not distant.empty
    assert (distant["score_cb"] <= distant["score_wy"] + 1e-9).any()
    assert distant["score_cb"].mean() < distant["score_wy"].mean()


def test_defaults_allow_ranking_without_full_preferences():
    ranking = rank_destinations({}, cities_path=CITIES_SAMPLE_CSV, top_n=3)
    assert len(ranking) == 3


def test_small_temperature_change_does_not_jump_score():
    cities = ranking_candidates(load_cities_csv(CITIES_SAMPLE_CSV))
    base = score_cities(
        cities,
        {
            "month": 7,
            "departure_airport": "WAW",
            "temperature_preference": "przyjemnie",
            "budget_per_night": 100,
            "profile": "city_break",
        },
    )
    shifted = cities.copy()
    shifted["temp_07"] = shifted["temp_07"] + 0.3
    nearby = score_cities(
        shifted,
        {
            "month": 7,
            "departure_airport": "WAW",
            "temperature_preference": "przyjemnie",
            "budget_per_night": 100,
            "profile": "city_break",
        },
    )
    merged = base.merge(nearby, on="city_id", suffixes=("_a", "_b"))
    assert (merged["score_a"] - merged["score_b"]).abs().max() < 0.10


def test_controller_differs_from_plain_mean_for_weak_flight():
    ranking = _full_ranking(profile="city_break")
    distant = ranking.loc[ranking["flight_fit"] < 0.45]
    if distant.empty:
        return
    assert (distant["score"] - distant["mean_fit"]).abs().max() > 0.01
