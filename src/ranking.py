"""Ocena bazy miast i ranking dopasowania.

Kontrakt dla interfejsu:
    rank_destinations(preferences) -> pandas.DataFrame

Wejście preferences (wszystkie pola opcjonalne):
    month: 1-12
    departure_airport: np. POZ, WAW
    temperature_preference: chłodno / przyjemnie / gorąco
    budget_per_night: liczba dodatnia
    profile: city_break / wypoczynek
    top_n: liczba zwracanych wierszy; None zwraca pełny ranking

Wyjście: tabela posortowana malejąco po score, z danymi źródłowymi,
trzema zgodnościami, wynikiem 0-1 i uzasadnieniem.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.config import (
    DEFAULT_BUDGET_PER_NIGHT,
    DEFAULT_DEPARTURE_AIRPORT,
    DEFAULT_TEMPERATURE_PREFERENCE,
    DEFAULT_TOP_N,
    DEFAULT_TRAVEL_PROFILE,
    DEPARTURE_AIRPORTS,
    default_cities_path,
    default_month,
)
from src.explain import explain_destination
from src.fuzzy.controller import evaluate_destination, normalize_profile
from src.fuzzy.membership import (
    flight_fit,
    normalize_temperature_preference,
    price_fit,
    weather_fit,
)
from src.geo import estimate_flight_hours
from src.schema import load_cities_csv, ranking_candidates


def resolve_preferences(
    preferences: dict[str, Any] | None,
    cities: pd.DataFrame,
) -> dict[str, Any]:
    raw = dict(preferences or {})
    month = int(raw.get("month") or default_month())
    if month < 1 or month > 12:
        raise ValueError("Miesiąc wyjazdu musi być liczbą od 1 do 12.")

    airport = str(raw.get("departure_airport") or DEFAULT_DEPARTURE_AIRPORT).strip().upper()
    if airport not in DEPARTURE_AIRPORTS:
        allowed = ", ".join(sorted(DEPARTURE_AIRPORTS))
        raise ValueError(f"Nieobsługiwane lotnisko wylotu: {airport}. Dostępne: {allowed}.")

    temperature = normalize_temperature_preference(
        raw.get("temperature_preference") or DEFAULT_TEMPERATURE_PREFERENCE
    )
    profile = normalize_profile(raw.get("profile") or DEFAULT_TRAVEL_PROFILE)

    if raw.get("budget_per_night") in (None, ""):
        budget = (
            float(DEFAULT_BUDGET_PER_NIGHT)
            if DEFAULT_BUDGET_PER_NIGHT is not None
            else float(cities["price_per_night"].median())
        )
    else:
        budget = float(raw["budget_per_night"])
    if budget <= 0:
        raise ValueError("Budżet za noc musi być liczbą dodatnią.")

    top_n = raw.get("top_n", DEFAULT_TOP_N)
    if top_n is not None:
        top_n = int(top_n)
        if top_n <= 0:
            raise ValueError("top_n musi być liczbą dodatnią albo None.")

    return {
        "month": month,
        "departure_airport": airport,
        "temperature_preference": temperature,
        "budget_per_night": budget,
        "profile": profile,
        "top_n": top_n,
        "budget_is_default": raw.get("budget_per_night") in (None, ""),
        "month_is_default": raw.get("month") in (None, ""),
        "airport_is_default": raw.get("departure_airport") in (None, ""),
        "temperature_is_default": raw.get("temperature_preference") in (None, ""),
        "profile_is_default": raw.get("profile") in (None, ""),
    }


def score_cities(cities: pd.DataFrame, preferences: dict[str, Any]) -> pd.DataFrame:
    resolved = resolve_preferences(preferences, cities)
    departure = DEPARTURE_AIRPORTS[resolved["departure_airport"]]
    temp_column = f"temp_{resolved['month']:02d}"
    rows: list[dict[str, Any]] = []

    for record in cities.itertuples(index=False):
        temp_c = float(getattr(record, temp_column))
        price = float(record.price_per_night)
        hours = estimate_flight_hours(
            departure["lat"],
            departure["lon"],
            float(record.airport_lat),
            float(record.airport_lon),
        )
        weather = weather_fit(temp_c, resolved["temperature_preference"])
        price_score = price_fit(price, resolved["budget_per_night"])
        flight_score = flight_fit(hours)
        score = evaluate_destination(weather, price_score, flight_score, resolved["profile"])
        rows.append(
            {
                "city_id": record.city_id,
                "city_name": record.city_name,
                "country": record.country,
                "airport_iata": record.airport_iata,
                "temp_c": round(temp_c, 2),
                "price_per_night": price,
                "price_currency": record.price_currency,
                "flight_hours": round(hours, 2),
                "weather_fit": round(weather, 4),
                "price_fit": round(price_score, 4),
                "flight_fit": round(flight_score, 4),
                "score": round(score, 4),
                "mean_fit": round((weather + price_score + flight_score) / 3.0, 4),
                "explanation": explain_destination(weather, price_score, flight_score),
            }
        )

    ranked = pd.DataFrame(rows)
    ranked = ranked.sort_values(
        by=["score", "weather_fit", "price_fit", "city_name"],
        ascending=[False, False, False, True],
        kind="mergesort",
    ).reset_index(drop=True)
    ranked.insert(0, "rank", ranked.index + 1)
    return ranked


def rank_destinations(
    preferences: dict[str, Any] | None = None,
    cities_path: str | Path | None = None,
    top_n: int | None = DEFAULT_TOP_N,
) -> pd.DataFrame:
    path = Path(cities_path) if cities_path is not None else default_cities_path()
    cities = ranking_candidates(load_cities_csv(path))
    payload = dict(preferences or {})
    if "top_n" not in payload:
        payload["top_n"] = top_n
    ranked = score_cities(cities, payload)
    limit = resolve_preferences(payload, cities)["top_n"]
    if limit is None:
        return ranked
    return ranked.head(limit).reset_index(drop=True)
