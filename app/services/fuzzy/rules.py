"""Etap B: reguły JEŚLI-TO dla profili. Warunki z różnych kryteriów łączy ORAZ (min),
kilka termów tego samego kryterium łączy LUB (max)."""

from dataclasses import dataclass
from enum import StrEnum


class Criterion(StrEnum):
    WEATHER = "pogoda"
    PRICE = "cena"
    FLIGHT = "lot"


class Profile(StrEnum):
    CITY_BREAK = "city_break"
    LEISURE = "wypoczynek"


CRITERION_LABELS = {Criterion.WEATHER: "pogoda", Criterion.PRICE: "cena", Criterion.FLIGHT: "lot"}
PROFILE_LABELS = {Profile.CITY_BREAK: "City Break", Profile.LEISURE: "Wypoczynek"}


@dataclass(frozen=True)
class Rule:
    id: str
    conditions: dict[Criterion, tuple[str, ...]]
    output: str


W, C, L = Criterion.WEATHER, Criterion.PRICE, Criterion.FLIGHT

# City Break: krótki wyjazd, więc długi lot mocno obniża dopasowanie.
CITY_BREAK_RULES = (
    Rule("CB1", {L: ("niska",)}, "niskie"),
    Rule("CB2", {W: ("niska",)}, "niskie"),
    Rule("CB3", {C: ("niska",)}, "niskie"),
    Rule("CB4", {W: ("wysoka",), C: ("wysoka",), L: ("wysoka",)}, "wysokie"),
    Rule("CB5", {W: ("wysoka",), C: ("wysoka",), L: ("srednia",)}, "srednie"),
    Rule("CB6", {W: ("srednia",), C: ("wysoka",), L: ("wysoka",)}, "srednie"),
    Rule("CB7", {W: ("wysoka",), C: ("srednia",), L: ("wysoka",)}, "srednie"),
    Rule("CB8", {W: ("srednia",), C: ("srednia",), L: ("srednia", "wysoka")}, "niskie"),
)

# Wypoczynek: dłuższy pobyt, lot traktowany łagodniej, pogoda waży najwięcej.
LEISURE_RULES = (
    Rule("WY1", {W: ("niska",)}, "niskie"),
    Rule("WY2", {C: ("niska",)}, "niskie"),
    Rule("WY3", {W: ("wysoka",), C: ("wysoka",), L: ("srednia", "wysoka")}, "wysokie"),
    Rule("WY4", {W: ("wysoka",), C: ("wysoka",), L: ("niska",)}, "srednie"),
    Rule("WY5", {W: ("wysoka",), C: ("srednia",)}, "srednie"),
    Rule("WY6", {W: ("srednia",), C: ("wysoka",), L: ("srednia", "wysoka")}, "srednie"),
    Rule("WY7", {W: ("srednia",), C: ("srednia",)}, "niskie"),
    Rule("WY8", {W: ("srednia",), L: ("niska",)}, "niskie"),
)

RULES: dict[Profile, tuple[Rule, ...]] = {Profile.CITY_BREAK: CITY_BREAK_RULES, Profile.LEISURE: LEISURE_RULES}
