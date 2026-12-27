"""Kontrakt kolumn bazy miast i walidacja CSV."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

TEMP_COLUMNS = [f"temp_{month:02d}" for month in range(1, 13)]

REQUIRED_COLUMNS = [
    "city_id",
    "city_name",
    "country",
    "lat",
    "lon",
    "airport_iata",
    "airport_lat",
    "airport_lon",
    *TEMP_COLUMNS,
    "price_per_night",
    "price_currency",
    "data_quality",
]

NUMERIC_COLUMNS = [
    "lat",
    "lon",
    "airport_lat",
    "airport_lon",
    *TEMP_COLUMNS,
    "price_per_night",
]


class SchemaError(ValueError):
    """Baza miast nie spełnia kontraktu kolumn."""


def load_cities_csv(path: str | Path) -> pd.DataFrame:
    csv_path = Path(path)
    if not csv_path.exists():
        raise SchemaError(f"Nie znaleziono pliku bazy: {csv_path}")
    frame = pd.read_csv(csv_path)
    validate_cities_frame(frame)
    return frame


def validate_cities_frame(frame: pd.DataFrame) -> None:
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise SchemaError("Brak wymaganych kolumn: " + ", ".join(missing))

    if frame.empty:
        raise SchemaError("Baza miast jest pusta.")

    if frame["city_id"].isna().any() or frame["city_id"].duplicated().any():
        raise SchemaError("Kolumna city_id musi być niepusta i unikalna.")

    for column in NUMERIC_COLUMNS:
        converted = pd.to_numeric(frame[column], errors="coerce")
        if converted.isna().any():
            raise SchemaError(f"Kolumna {column} zawiera braki albo wartości nieliczbowe.")

    currencies = frame["price_currency"].dropna().astype(str).str.strip().unique()
    if len(currencies) != 1:
        raise SchemaError("Cała baza musi używać jednej waluty w price_currency.")

    if (pd.to_numeric(frame["price_per_night"]) <= 0).any():
        raise SchemaError("price_per_night musi być liczbą dodatnią.")


def ranking_candidates(frame: pd.DataFrame) -> pd.DataFrame:
    validate_cities_frame(frame)
    candidates = frame.loc[frame["data_quality"].astype(str).str.strip() == "ok"].copy()
    if candidates.empty:
        raise SchemaError("Brak miast ze statusem data_quality = ok.")
    return candidates.reset_index(drop=True)
