"""Etap A: funkcje przynależności i zgodność kryteriów z preferencjami (skala 0-1)."""

from dataclasses import dataclass
from enum import StrEnum

import numpy as np
import skfuzzy as fuzz


class TemperaturePreference(StrEnum):
    COLD = "chlodno"
    PLEASANT = "przyjemnie"
    HOT = "goraco"


@dataclass(frozen=True)
class FuzzySet:
    name: str
    label: str
    kind: str  # "trap" | "tri"
    params: tuple[float, ...]

    def mf(self, x: np.ndarray) -> np.ndarray:
        return fuzz.trapmf(x, list(self.params)) if self.kind == "trap" else fuzz.trimf(x, list(self.params))

    def degree(self, value: float) -> float:
        x = np.array([float(value)])
        return float(self.mf(x)[0])


# Średnia miesięczna temperatura dobowa [°C]. Granice termów to założenia startowe.
TEMPERATURE_UNIVERSE = np.linspace(-5, 40, 451)
TEMPERATURE_SETS: dict[TemperaturePreference, FuzzySet] = {
    TemperaturePreference.COLD: FuzzySet("chlodno", "chłodno", "trap", (2, 6, 12, 16)),
    TemperaturePreference.PLEASANT: FuzzySet("przyjemnie", "przyjemnie", "trap", (13, 18, 23, 27)),
    TemperaturePreference.HOT: FuzzySet("goraco", "gorąco", "trap", (22, 26, 40, 45)),
}

# Czas lotu [h]: „lot niezbyt długi”.
FLIGHT_UNIVERSE = np.linspace(0, 8, 401)
FLIGHT_SET = FuzzySet("krotki_lot", "lot niezbyt długi", "trap", (0, 0, 2, 5))

# Cena noclegu względem budżetu: pełna zgodność do budżetu, zero od 1,5 × budżet.
PRICE_OVER_BUDGET_LIMIT = 1.5


def price_set(budget: float) -> FuzzySet:
    return FuzzySet("w_budzecie", "nocleg w budżecie", "trap", (0, 0, budget, budget * PRICE_OVER_BUDGET_LIMIT))


def price_universe(budget: float) -> np.ndarray:
    return np.linspace(0, budget * 2.5, 401)


def weather_compliance(temperature: float, preference: TemperaturePreference) -> float:
    return TEMPERATURE_SETS[preference].degree(temperature)


def price_compliance(price: float, budget: float) -> float:
    return price_set(budget).degree(price)


def flight_compliance(hours: float) -> float:
    return FLIGHT_SET.degree(hours)


# Etap B: termy zmiennych lingwistycznych „zgodność” (wejścia) i „dopasowanie” (wyjście), dziedzina 0-1.
UNIT_UNIVERSE = np.linspace(0, 1, 201)
INPUT_TERMS: dict[str, FuzzySet] = {
    "niska": FuzzySet("niska", "niska", "trap", (0, 0, 0.2, 0.5)),
    "srednia": FuzzySet("srednia", "średnia", "tri", (0.2, 0.5, 0.8)),
    "wysoka": FuzzySet("wysoka", "wysoka", "trap", (0.5, 0.8, 1, 1)),
}
OUTPUT_TERMS: dict[str, FuzzySet] = {
    "niskie": FuzzySet("niskie", "niskie", "trap", (0, 0, 0.2, 0.45)),
    "srednie": FuzzySet("srednie", "średnie", "tri", (0.25, 0.5, 0.75)),
    "wysokie": FuzzySet("wysokie", "wysokie", "trap", (0.55, 0.8, 1, 1)),
}
