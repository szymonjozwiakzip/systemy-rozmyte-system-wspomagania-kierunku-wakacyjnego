"""Etap B i C: sterownik Mamdaniego dla profili City Break i wypoczynek."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from skfuzzy import control as ctrl

from src.config import PROFILE_ALIASES, TRAVEL_PROFILES
from src.fuzzy.membership import (
    FIT_UNIVERSE,
    linguistic_high,
    linguistic_low,
    linguistic_medium,
    output_high,
    output_low,
    output_medium,
    output_very_high,
    output_very_low,
)


def normalize_profile(value: str) -> str:
    key = str(value).strip().lower()
    if key not in PROFILE_ALIASES:
        allowed = ", ".join(TRAVEL_PROFILES)
        raise ValueError(f"Nieznany profil podróży: {value}. Dozwolone: {allowed}.")
    return PROFILE_ALIASES[key]


def _build_variables() -> tuple[ctrl.Antecedent, ctrl.Antecedent, ctrl.Antecedent, ctrl.Consequent]:
    weather = ctrl.Antecedent(FIT_UNIVERSE, "weather_fit")
    price = ctrl.Antecedent(FIT_UNIVERSE, "price_fit")
    flight = ctrl.Antecedent(FIT_UNIVERSE, "flight_fit")
    destination = ctrl.Consequent(FIT_UNIVERSE, "destination_fit")

    for variable in (weather, price, flight):
        variable["niska"] = linguistic_low(variable.universe)
        variable["średnia"] = linguistic_medium(variable.universe)
        variable["wysoka"] = linguistic_high(variable.universe)

    destination["bardzo_niskie"] = output_very_low(destination.universe)
    destination["niskie"] = output_low(destination.universe)
    destination["średnie"] = output_medium(destination.universe)
    destination["wysokie"] = output_high(destination.universe)
    destination["bardzo_wysokie"] = output_very_high(destination.universe)
    destination.defuzzify_method = "centroid"
    return weather, price, flight, destination


def _city_break_rules(
    weather: ctrl.Antecedent,
    price: ctrl.Antecedent,
    flight: ctrl.Antecedent,
    destination: ctrl.Consequent,
) -> list[ctrl.Rule]:
    return [
        ctrl.Rule(flight["niska"], destination["bardzo_niskie"]),  # CB1
        ctrl.Rule(weather["wysoka"] & price["wysoka"] & flight["wysoka"], destination["bardzo_wysokie"]),  # CB2
        ctrl.Rule(weather["wysoka"] & price["średnia"] & flight["wysoka"], destination["wysokie"]),  # CB3
        ctrl.Rule(weather["średnia"] & price["wysoka"] & flight["wysoka"], destination["wysokie"]),  # CB4
        ctrl.Rule(weather["wysoka"] & price["wysoka"] & flight["średnia"], destination["średnie"]),  # CB5
        ctrl.Rule(weather["niska"] & flight["wysoka"], destination["niskie"]),  # CB6
        ctrl.Rule(price["niska"] & flight["wysoka"], destination["niskie"]),  # CB7
        ctrl.Rule(weather["średnia"] & price["średnia"] & flight["średnia"], destination["średnie"]),  # CB8
        ctrl.Rule(weather["wysoka"] & price["niska"] & flight["średnia"], destination["niskie"]),  # CB9
        ctrl.Rule(weather["niska"] & price["wysoka"] & flight["średnia"], destination["niskie"]),  # CB10
        ctrl.Rule(weather["średnia"] & price["wysoka"] & flight["średnia"], destination["średnie"]),  # CB11
        ctrl.Rule(weather["wysoka"] & price["średnia"] & flight["średnia"], destination["średnie"]),  # CB12
        ctrl.Rule(weather["niska"] & price["niska"] & flight["niska"], destination["bardzo_niskie"]),  # CB13
        ctrl.Rule(weather["wysoka"] & price["wysoka"] & flight["niska"], destination["bardzo_niskie"]),  # CB14
        ctrl.Rule(weather["średnia"] & price["średnia"] & flight["wysoka"], destination["średnie"]),  # CB15
        ctrl.Rule(weather["średnia"] & price["niska"] & flight["średnia"], destination["niskie"]),  # CB16
        ctrl.Rule(weather["niska"] & price["średnia"], destination["niskie"]),  # CB17
        ctrl.Rule(weather["średnia"] & price["niska"], destination["niskie"]),  # CB18
        ctrl.Rule(weather["wysoka"] & price["wysoka"] & flight["średnia"], destination["średnie"]),  # CB19
        ctrl.Rule(flight["średnia"] & weather["wysoka"] & price["wysoka"], destination["średnie"]),  # CB20
    ]


def _leisure_rules(
    weather: ctrl.Antecedent,
    price: ctrl.Antecedent,
    flight: ctrl.Antecedent,
    destination: ctrl.Consequent,
) -> list[ctrl.Rule]:
    return [
        ctrl.Rule(weather["wysoka"] & price["wysoka"] & flight["wysoka"], destination["bardzo_wysokie"]),  # WY1
        ctrl.Rule(weather["wysoka"] & price["wysoka"] & flight["średnia"], destination["bardzo_wysokie"]),  # WY1b
        ctrl.Rule(weather["wysoka"] & price["wysoka"] & flight["niska"], destination["wysokie"]),  # WY2
        ctrl.Rule(weather["wysoka"] & price["średnia"] & flight["średnia"], destination["wysokie"]),  # WY3
        ctrl.Rule(weather["średnia"] & price["wysoka"] & flight["średnia"], destination["wysokie"]),  # WY4
        ctrl.Rule(weather["niska"], destination["niskie"]),  # WY5
        ctrl.Rule(price["niska"], destination["niskie"]),  # WY6
        ctrl.Rule(weather["średnia"] & price["średnia"] & flight["niska"], destination["średnie"]),  # WY7
        ctrl.Rule(weather["wysoka"] & price["niska"] & flight["wysoka"], destination["niskie"]),  # WY8
        ctrl.Rule(weather["niska"] & price["wysoka"] & flight["wysoka"], destination["niskie"]),  # WY9
        ctrl.Rule(weather["średnia"] & price["średnia"] & flight["wysoka"], destination["średnie"]),  # WY10
        ctrl.Rule(weather["wysoka"] & price["średnia"] & flight["niska"], destination["średnie"]),  # WY11
        ctrl.Rule(weather["średnia"] & price["wysoka"] & flight["niska"], destination["średnie"]),  # WY12
        ctrl.Rule(weather["wysoka"] & price["wysoka"] & flight["średnia"], destination["bardzo_wysokie"]),  # WY13
        ctrl.Rule(weather["niska"] & price["niska"] & flight["niska"], destination["bardzo_niskie"]),  # WY14
        ctrl.Rule(weather["średnia"] & price["średnia"] & flight["średnia"], destination["średnie"]),  # WY15
        ctrl.Rule(weather["wysoka"] & price["średnia"] & flight["wysoka"], destination["wysokie"]),  # WY16
        ctrl.Rule(weather["średnia"] & price["średnia"] & flight["niska"], destination["średnie"]),  # WY17
        ctrl.Rule(flight["niska"] & weather["wysoka"] & price["wysoka"], destination["wysokie"]),  # WY18
    ]


@lru_cache(maxsize=2)
def build_control_system(profile: str) -> ctrl.ControlSystem:
    profile = normalize_profile(profile)
    weather, price, flight, destination = _build_variables()
    if profile == "city_break":
        rules = _city_break_rules(weather, price, flight, destination)
    else:
        rules = _leisure_rules(weather, price, flight, destination)
    return ctrl.ControlSystem(rules)


def evaluate_destination(
    weather_fit: float,
    price_fit: float,
    flight_fit: float,
    profile: str,
) -> float:
    """Zwraca dopasowanie kierunku w skali 0–1 po defuzyfikacji centroidem."""
    profile = normalize_profile(profile)
    simulation = ctrl.ControlSystemSimulation(build_control_system(profile))
    simulation.input["weather_fit"] = float(np.clip(weather_fit, 0.0, 1.0))
    simulation.input["price_fit"] = float(np.clip(price_fit, 0.0, 1.0))
    simulation.input["flight_fit"] = float(np.clip(flight_fit, 0.0, 1.0))
    try:
        simulation.compute()
        score = float(simulation.output["destination_fit"])
    except (ValueError, KeyError):
        score = 0.50
    return float(np.clip(score, 0.0, 1.0))
