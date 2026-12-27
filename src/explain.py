"""Uzasadnienie rankingu: najmocniejsza i najsłabsza cecha kierunku."""

from __future__ import annotations

from src.config import FIT_NEGATIVE_THRESHOLD, FIT_POSITIVE_THRESHOLD

POSITIVE_PHRASES = {
    "weather_fit": "pogoda dobrze odpowiada preferencjom",
    "price_fit": "noclegi mieszczą się blisko budżetu",
    "flight_fit": "czas podróży jest korzystny",
}

NEGATIVE_PHRASES = {
    "weather_fit": "pogoda słabo odpowiada preferencjom",
    "price_fit": "noclegi wyraźnie przekraczają budżet",
    "flight_fit": "czas podróży jest mniej korzystny",
}

NEUTRAL_PHRASES = {
    "weather_fit": "pogoda jest umiarkowanie zgodna z preferencją",
    "price_fit": "cena noclegu jest umiarkowanie zgodna z budżetem",
    "flight_fit": "czas podróży jest umiarkowany",
}

FEATURE_NAMES = {
    "weather_fit": "pogoda",
    "price_fit": "cena noclegu",
    "flight_fit": "czas podróży",
}


def _phrase(feature: str, value: float) -> str:
    if value >= FIT_POSITIVE_THRESHOLD:
        return POSITIVE_PHRASES[feature]
    if value <= FIT_NEGATIVE_THRESHOLD:
        return NEGATIVE_PHRASES[feature]
    return NEUTRAL_PHRASES[feature]


def explain_destination(weather_fit: float, price_fit: float, flight_fit: float) -> str:
    scores = {
        "weather_fit": float(weather_fit),
        "price_fit": float(price_fit),
        "flight_fit": float(flight_fit),
    }
    strongest = max(scores, key=lambda name: (scores[name], name))
    weakest = min(scores, key=lambda name: (scores[name], name))

    if strongest == weakest:
        return _phrase(strongest, scores[strongest]).capitalize() + "."

    first = _phrase(strongest, scores[strongest])
    if scores[weakest] >= FIT_POSITIVE_THRESHOLD:
        text = (
            f"{first}; {FEATURE_NAMES[weakest]} jest nieco słabsza, "
            f"ale nadal korzystna"
        )
    elif scores[weakest] <= FIT_NEGATIVE_THRESHOLD:
        text = f"{first}, ale {_phrase(weakest, scores[weakest])}"
    else:
        text = f"{first}, jednak {_phrase(weakest, scores[weakest])}"
    return text[0].upper() + text[1:] + "."
