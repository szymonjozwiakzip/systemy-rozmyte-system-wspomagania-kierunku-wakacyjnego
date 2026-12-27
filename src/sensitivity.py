"""Analiza wrażliwości sterownika i porównanie ze średnią zgodności."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import CITIES_SAMPLE_CSV, FIGURES_DIR, default_cities_path
from src.ranking import rank_destinations


BASE_PREFERENCES = {
    "month": 7,
    "departure_airport": "POZ",
    "temperature_preference": "przyjemnie",
    "budget_per_night": 100.0,
    "profile": "city_break",
    "top_n": None,
}


def budget_sensitivity(
    cities_path: str | Path | None = None,
    budgets: tuple[float, ...] = (90.0, 100.0, 110.0),
) -> pd.DataFrame:
    path = cities_path or default_cities_path()
    rows = []
    for budget in budgets:
        ranking = rank_destinations(
            {**BASE_PREFERENCES, "budget_per_night": budget},
            cities_path=path,
            top_n=None,
        )
        for record in ranking.itertuples(index=False):
            rows.append(
                {
                    "budget_per_night": budget,
                    "city_id": record.city_id,
                    "city_name": record.city_name,
                    "score": record.score,
                    "price_fit": record.price_fit,
                    "mean_fit": record.mean_fit,
                }
            )
    return pd.DataFrame(rows)


def compare_with_mean_fit(cities_path: str | Path | None = None) -> pd.DataFrame:
    path = cities_path or default_cities_path()
    ranking = rank_destinations(BASE_PREFERENCES, cities_path=path, top_n=None)
    comparison = ranking[
        ["city_id", "city_name", "weather_fit", "price_fit", "flight_fit", "mean_fit", "score"]
    ].copy()
    comparison["score_minus_mean"] = comparison["score"] - comparison["mean_fit"]
    return comparison


def write_sensitivity_tables(
    output_dir: Path = FIGURES_DIR,
    cities_path: str | Path | None = None,
) -> tuple[Path, Path]:
    path = cities_path or (CITIES_SAMPLE_CSV if not Path(default_cities_path()).exists() else default_cities_path())
    output_dir.mkdir(parents=True, exist_ok=True)
    budget_path = output_dir / "sensitivity_budget.csv"
    comparison_path = output_dir / "controller_vs_mean.csv"
    budget_sensitivity(path).to_csv(budget_path, index=False)
    compare_with_mean_fit(path).to_csv(comparison_path, index=False)
    return budget_path, comparison_path


if __name__ == "__main__":
    for written in write_sensitivity_tables():
        print(written)
