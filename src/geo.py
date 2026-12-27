"""Odległość haversine i szacunek czasu przelotu.

Czas lotu nie potwierdza istnienia połączenia i nie uwzględnia przesiadek.
"""

from __future__ import annotations

import math

from src.config import CRUISE_SPEED_KMH, FLIGHT_OVERHEAD_HOURS

EARTH_RADIUS_KM = 6371.0


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def estimate_flight_hours(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
    cruise_speed_kmh: float = CRUISE_SPEED_KMH,
    overhead_hours: float = FLIGHT_OVERHEAD_HOURS,
) -> float:
    distance = haversine_km(lat1, lon1, lat2, lon2)
    if cruise_speed_kmh <= 0:
        raise ValueError("Prędkość przelotowa musi być dodatnia.")
    return overhead_hours + distance / cruise_speed_kmh
