import numpy as np
from fastapi import APIRouter, HTTPException

from app.api.schemas.ranking import (
    CityResult,
    CriterionModel,
    Curve,
    FuzzyModelResponse,
    NamedCurve,
    Option,
    OptionsResponse,
    ProfileRules,
    RankingRequest,
    RankingResponse,
    RuleActivationOut,
    RuleCondition,
    RuleOut,
)
from app.services.cities.repository import load_airports
from app.services.fuzzy.membership import (
    FLIGHT_SET,
    FLIGHT_UNIVERSE,
    INPUT_TERMS,
    OUTPUT_TERMS,
    TEMPERATURE_SETS,
    TEMPERATURE_UNIVERSE,
    UNIT_UNIVERSE,
    FuzzySet,
    price_set,
    price_universe,
)
from app.services.fuzzy.rules import CRITERION_LABELS, PROFILE_LABELS, RULES, Criterion
from app.services.ranking.service import Preferences, UnknownAirportError, rank

ranking_router = APIRouter(prefix="/api", tags=["ranking"])

MONTHS = [
    "styczeń", "luty", "marzec", "kwiecień", "maj", "czerwiec",
    "lipiec", "sierpień", "wrzesień", "październik", "listopad", "grudzień",
]  # fmt: skip


def _round(values: np.ndarray, digits: int = 4) -> list[float]:
    return [round(float(v), digits) for v in values]


def _curve(fuzzy_set: FuzzySet, universe: np.ndarray) -> Curve:
    return Curve(x=_round(universe, 3), y=_round(fuzzy_set.mf(universe)))


def _named(fuzzy_set: FuzzySet, universe: np.ndarray) -> NamedCurve:
    curve = _curve(fuzzy_set, universe)
    return NamedCurve(name=fuzzy_set.name, label=fuzzy_set.label, x=curve.x, y=curve.y)


@ranking_router.get("/options", response_model=OptionsResponse)
def get_options():
    return OptionsResponse(
        months=[Option(value=str(i + 1), label=name) for i, name in enumerate(MONTHS)],
        airports=[Option(value=a.code, label=f"{a.code} – {a.name}") for a in load_airports().values()],
        temperatures=[Option(value=p.value, label=s.label) for p, s in TEMPERATURE_SETS.items()],
        profiles=[Option(value=p.value, label=label) for p, label in PROFILE_LABELS.items()],
        defaults=RankingRequest(),
    )


@ranking_router.get("/model", response_model=FuzzyModelResponse)
def get_model():
    return FuzzyModelResponse(
        temperature_sets=[_named(s, TEMPERATURE_UNIVERSE) for s in TEMPERATURE_SETS.values()],
        flight_set=_named(FLIGHT_SET, FLIGHT_UNIVERSE),
        input_terms=[_named(t, UNIT_UNIVERSE) for t in INPUT_TERMS.values()],
        output_terms=[_named(t, UNIT_UNIVERSE) for t in OUTPUT_TERMS.values()],
        profiles=[
            ProfileRules(
                profile=profile.value,
                label=PROFILE_LABELS[profile],
                rules=[
                    RuleOut(
                        id=rule.id,
                        conditions=[
                            RuleCondition(criterion=c.value, terms=list(t)) for c, t in rule.conditions.items()
                        ],
                        output=rule.output,
                    )
                    for rule in rules
                ],
            )
            for profile, rules in RULES.items()
        ],
    )


@ranking_router.post("/ranking", response_model=RankingResponse)
def post_ranking(request: RankingRequest):
    prefs = Preferences(**request.model_dump())
    try:
        scores = rank(prefs)
    except UnknownAirportError as exc:
        raise HTTPException(status_code=422, detail=f"Nieznane lotnisko: {exc}") from exc

    temp_set = TEMPERATURE_SETS[prefs.temperature]
    criteria = [
        CriterionModel(
            criterion=Criterion.WEATHER.value,
            label=CRITERION_LABELS[Criterion.WEATHER],
            unit="°C",
            set_label=temp_set.label,
            curve=_curve(temp_set, TEMPERATURE_UNIVERSE),
        ),
        CriterionModel(
            criterion=Criterion.PRICE.value,
            label=CRITERION_LABELS[Criterion.PRICE],
            unit="PLN/noc",
            set_label=price_set(prefs.budget).label,
            curve=_curve(price_set(prefs.budget), price_universe(prefs.budget)),
        ),
        CriterionModel(
            criterion=Criterion.FLIGHT.value,
            label=CRITERION_LABELS[Criterion.FLIGHT],
            unit="h",
            set_label=FLIGHT_SET.label,
            curve=_curve(FLIGHT_SET, FLIGHT_UNIVERSE),
        ),
    ]

    results = [
        CityResult(
            rank=i + 1,
            city=s.city.name,
            country=s.city.country,
            airport=s.city.airport,
            lat=s.city.lat,
            lon=s.city.lon,
            temperature=s.temperature,
            price_night=s.city.price_night,
            distance_km=round(s.distance_km, 1),
            flight_hours=round(s.flight_hours, 2),
            compliance={c.value: round(v, 4) for c, v in s.compliance.items()},
            term_degrees={c.value: {t: round(v, 4) for t, v in d.items()} for c, d in s.inference.term_degrees.items()},
            activations=[
                RuleActivationOut(rule_id=a.rule_id, strength=round(a.strength, 4)) for a in s.inference.activations
            ],
            aggregated=_round(s.inference.aggregated),
            score=round(s.inference.score, 4),
            explanation=s.explanation,
        )
        for i, s in enumerate(scores)
    ]
    return RankingResponse(query=request, criteria=criteria, output_x=_round(UNIT_UNIVERSE, 3), results=results)
