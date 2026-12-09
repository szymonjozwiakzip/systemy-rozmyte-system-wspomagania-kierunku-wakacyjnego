"""Etap B + C: wnioskowanie Mamdaniego (min/max) i defuzyfikacja środkiem ciężkości."""

from dataclasses import dataclass

import numpy as np
import skfuzzy as fuzz

from app.services.fuzzy.membership import INPUT_TERMS, OUTPUT_TERMS, UNIT_UNIVERSE
from app.services.fuzzy.rules import Criterion, Rule


@dataclass(frozen=True)
class RuleActivation:
    rule_id: str
    strength: float


@dataclass(frozen=True)
class InferenceResult:
    score: float
    term_degrees: dict[Criterion, dict[str, float]]
    activations: list[RuleActivation]
    aggregated: np.ndarray


def fuzzify(compliance: dict[Criterion, float]) -> dict[Criterion, dict[str, float]]:
    return {
        crit: {name: term.degree(value) for name, term in INPUT_TERMS.items()} for crit, value in compliance.items()
    }


def rule_strength(rule: Rule, degrees: dict[Criterion, dict[str, float]]) -> float:
    return min(max(degrees[crit][term] for term in terms) for crit, terms in rule.conditions.items())


def infer(compliance: dict[Criterion, float], rules: tuple[Rule, ...]) -> InferenceResult:
    degrees = fuzzify(compliance)
    aggregated = np.zeros_like(UNIT_UNIVERSE)
    activations = []
    for rule in rules:
        strength = rule_strength(rule, degrees)
        activations.append(RuleActivation(rule.id, strength))
        clipped = np.fmin(strength, OUTPUT_TERMS[rule.output].mf(UNIT_UNIVERSE))
        aggregated = np.fmax(aggregated, clipped)

    score = float(fuzz.defuzz(UNIT_UNIVERSE, aggregated, "centroid")) if aggregated.sum() > 0 else 0.0
    return InferenceResult(score, degrees, activations, aggregated)
