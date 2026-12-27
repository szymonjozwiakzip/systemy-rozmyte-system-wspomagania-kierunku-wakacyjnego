"""Etap A: zgodność temperatury, ceny i czasu lotu z preferencją."""

from __future__ import annotations

import numpy as np
import skfuzzy as fuzz

from src.config import (
    FLIGHT_FULL_FIT_HOURS,
    FLIGHT_ZERO_FIT_HOURS,
    PRICE_FULL_FIT_RATIO,
    PRICE_ZERO_FIT_RATIO,
    TEMPERATURE_ALIASES,
    TEMPERATURE_PREFERENCES,
)

# Universe temperatury używane przy wykresach i interpolacji.
TEMP_UNIVERSE = np.linspace(-15.0, 45.0, 601)
RATIO_UNIVERSE = np.linspace(0.0, 2.5, 501)
HOURS_UNIVERSE = np.linspace(0.0, 10.0, 501)
FIT_UNIVERSE = np.linspace(0.0, 1.0, 101)

# Granice startowe z planu. Kalibracja S2.4 nastąpi po prawdziwym CSV.
TEMPERATURE_SETS = {
    "chłodno": ("trap", [4.0, 8.0, 16.0, 22.0]),
    "przyjemnie": ("trap", [14.0, 20.0, 25.0, 32.0]),
    "gorąco": ("trap", [23.0, 28.0, 36.0, 45.0]),
}


def normalize_temperature_preference(value: str) -> str:
    key = str(value).strip().lower()
    if key not in TEMPERATURE_ALIASES:
        allowed = ", ".join(TEMPERATURE_PREFERENCES)
        raise ValueError(f"Nieznana preferencja temperatury: {value}. Dozwolone: {allowed}.")
    return TEMPERATURE_ALIASES[key]


def _membership(universe: np.ndarray, mf: np.ndarray, value: float) -> float:
    clipped = float(np.clip(value, universe[0], universe[-1]))
    return float(fuzz.interp_membership(universe, mf, clipped))


def temperature_membership_curve(preference: str) -> np.ndarray:
    preference = normalize_temperature_preference(preference)
    kind, points = TEMPERATURE_SETS[preference]
    if kind == "trap":
        return fuzz.trapmf(TEMP_UNIVERSE, points)
    return fuzz.trimf(TEMP_UNIVERSE, points)


def weather_fit(temp_c: float, preference: str) -> float:
    """Przynależność temperatury miasta do zbioru preferencji użytkownika."""
    curve = temperature_membership_curve(preference)
    return _membership(TEMP_UNIVERSE, curve, float(temp_c))


def price_fit(price: float, budget: float) -> float:
    """Zgodność ceny z budżetem. Małe przekroczenie obniża wynik częściowo."""
    if budget <= 0:
        raise ValueError("Budżet za noc musi być liczbą dodatnią.")
    if price < 0:
        raise ValueError("Cena noclegu nie może być ujemna.")
    ratio = float(price) / float(budget)
    curve = fuzz.trapmf(
        RATIO_UNIVERSE,
        [0.0, 0.0, PRICE_FULL_FIT_RATIO, PRICE_ZERO_FIT_RATIO],
    )
    return _membership(RATIO_UNIVERSE, curve, ratio)


def flight_fit(flight_hours: float) -> float:
    """Zgodność czasu lotu: krótki lot ma wysoką zgodność."""
    if flight_hours < 0:
        raise ValueError("Czas lotu nie może być ujemny.")
    curve = fuzz.trapmf(
        HOURS_UNIVERSE,
        [0.0, 0.0, FLIGHT_FULL_FIT_HOURS, FLIGHT_ZERO_FIT_HOURS],
    )
    return _membership(HOURS_UNIVERSE, curve, float(flight_hours))


def linguistic_low(universe: np.ndarray = FIT_UNIVERSE) -> np.ndarray:
    return fuzz.trapmf(universe, [0.0, 0.0, 0.22, 0.50])


def linguistic_medium(universe: np.ndarray = FIT_UNIVERSE) -> np.ndarray:
    return fuzz.trimf(universe, [0.20, 0.50, 0.80])


def linguistic_high(universe: np.ndarray = FIT_UNIVERSE) -> np.ndarray:
    return fuzz.trapmf(universe, [0.50, 0.78, 1.0, 1.0])


def output_very_low(universe: np.ndarray = FIT_UNIVERSE) -> np.ndarray:
    return fuzz.trapmf(universe, [0.0, 0.0, 0.08, 0.22])


def output_low(universe: np.ndarray = FIT_UNIVERSE) -> np.ndarray:
    return fuzz.trimf(universe, [0.12, 0.28, 0.44])


def output_medium(universe: np.ndarray = FIT_UNIVERSE) -> np.ndarray:
    return fuzz.trimf(universe, [0.35, 0.50, 0.65])


def output_high(universe: np.ndarray = FIT_UNIVERSE) -> np.ndarray:
    return fuzz.trimf(universe, [0.56, 0.72, 0.88])


def output_very_high(universe: np.ndarray = FIT_UNIVERSE) -> np.ndarray:
    return fuzz.trapmf(universe, [0.78, 0.90, 1.0, 1.0])


def flight_term_curves() -> dict[str, np.ndarray]:
    return {
        "krótki": fuzz.trapmf(HOURS_UNIVERSE, [0.0, 0.0, 1.5, 2.5]),
        "średni": fuzz.trimf(HOURS_UNIVERSE, [1.5, 3.0, 4.5]),
        "długi": fuzz.trapmf(HOURS_UNIVERSE, [3.5, 5.0, 10.0, 10.0]),
    }
