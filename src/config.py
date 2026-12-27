"""Stałe projektu, ścieżki i jawne wartości domyślne."""

from __future__ import annotations

from datetime import date
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
CITIES_CSV = DATA_DIR / "cities.csv"
CITIES_SAMPLE_CSV = DATA_DIR / "cities_sample.csv"
FIGURES_DIR = ROOT_DIR / "reports" / "figures"

# Ranking czyta pełną bazę, a gdy jej jeszcze nie ma — plik próbny.
def default_cities_path() -> Path:
    if CITIES_CSV.exists():
        return CITIES_CSV
    return CITIES_SAMPLE_CSV


TEMPERATURE_PREFERENCES = ("chłodno", "przyjemnie", "gorąco")
TRAVEL_PROFILES = ("city_break", "wypoczynek")

DEFAULT_DEPARTURE_AIRPORT = "POZ"
DEFAULT_TEMPERATURE_PREFERENCE = "przyjemnie"
DEFAULT_TRAVEL_PROFILE = "city_break"
DEFAULT_TOP_N = 5

# Budżet domyślny = mediana ceny w aktualnie wczytanej bazie.
# Wartość None oznacza: wylicz z danych przy uruchomieniu rankingu.
DEFAULT_BUDGET_PER_NIGHT = None

CRUISE_SPEED_KMH = 800.0
FLIGHT_OVERHEAD_HOURS = 0.50

# Lotniska wylotu zakresu minimalnego. Dominik może rozszerzyć słownik.
DEPARTURE_AIRPORTS = {
    "POZ": {"name": "Poznań-Ławica", "lat": 52.421031, "lon": 16.826325},
    "WAW": {"name": "Warszawa-Chopin", "lat": 52.165749, "lon": 20.967122},
}

PROFILE_ALIASES = {
    "city_break": "city_break",
    "city break": "city_break",
    "city-break": "city_break",
    "citybreak": "city_break",
    "wypoczynek": "wypoczynek",
    "leisure": "wypoczynek",
}

TEMPERATURE_ALIASES = {
    "chłodno": "chłodno",
    "chlodno": "chłodno",
    "cool": "chłodno",
    "przyjemnie": "przyjemnie",
    "mild": "przyjemnie",
    "gorąco": "gorąco",
    "goraco": "gorąco",
    "hot": "gorąco",
}

FIT_POSITIVE_THRESHOLD = 0.70
FIT_NEGATIVE_THRESHOLD = 0.40

PRICE_FULL_FIT_RATIO = 1.00
PRICE_ZERO_FIT_RATIO = 1.60
FLIGHT_FULL_FIT_HOURS = 2.00
FLIGHT_ZERO_FIT_HOURS = 6.00


def default_month() -> int:
    return date.today().month
