import math
from dataclasses import dataclass
from functools import cache

import pandas as pd

from app.config.app_settings import AppSettings

EARTH_RADIUS_KM = 6371.0
# Uproszczony szacunek czasu przelotu: stała na start/lądowanie + przelot ze średnią prędkością.
FLIGHT_OVERHEAD_H = 0.5
CRUISE_SPEED_KMH = 750.0


@dataclass(frozen=True)
class City:
    name: str
    country: str
    lat: float
    lon: float
    airport: str
    price_night: float
    temperatures: tuple[float, ...]


@dataclass(frozen=True)
class Airport:
    code: str
    name: str
    lat: float
    lon: float


@cache
def load_cities() -> tuple[City, ...]:
    df = pd.read_csv(AppSettings.get().cities_csv_path)
    month_cols = [f"t{m:02d}" for m in range(1, 13)]
    return tuple(
        City(
            name=row.city,
            country=row.country,
            lat=float(row.lat),
            lon=float(row.lon),
            airport=row.airport,
            price_night=float(row.price_night),
            temperatures=tuple(float(getattr(row, c)) for c in month_cols),
        )
        for row in df.itertuples(index=False)
    )


@cache
def load_airports() -> dict[str, Airport]:
    df = pd.read_csv(AppSettings.get().airports_csv_path)
    return {row.code: Airport(row.code, row.name, float(row.lat), float(row.lon)) for row in df.itertuples(index=False)}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def estimate_flight_hours(distance_km: float) -> float:
    return FLIGHT_OVERHEAD_H + distance_km / CRUISE_SPEED_KMH
