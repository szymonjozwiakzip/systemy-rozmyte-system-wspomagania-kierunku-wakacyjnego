from app.services.fuzzy.rules import Criterion

GOOD = {
    Criterion.WEATHER: "pogoda dobrze odpowiada preferencjom",
    Criterion.PRICE: "noclegi mieszczą się w budżecie",
    Criterion.FLIGHT: "lot jest krótki",
}
BAD = {
    Criterion.WEATHER: "pogoda odbiega od preferencji",
    Criterion.PRICE: "noclegi wyraźnie przekraczają budżet",
    Criterion.FLIGHT: "czas podróży jest mniej korzystny",
}
GOOD_THRESHOLD = 0.7
BAD_THRESHOLD = 0.4


def explain(compliance: dict[Criterion, float]) -> str:
    ordered = sorted(compliance.items(), key=lambda item: item[1], reverse=True)
    strongest, weakest = ordered[0], ordered[-1]

    if weakest[1] >= GOOD_THRESHOLD:
        return "Wszystkie kryteria pasują: " + ", ".join(GOOD[c] for c, _ in ordered) + "."
    if strongest[1] < BAD_THRESHOLD:
        return "Żadne kryterium nie pasuje dobrze; najsłabiej: " + BAD[weakest[0]] + "."

    good = [c for c, v in ordered if v >= GOOD_THRESHOLD] or [strongest[0]]
    sentence = " i ".join(GOOD[c] for c in good)
    if weakest[0] not in good:
        sentence += ", ale " + BAD[weakest[0]]
    return sentence[0].upper() + sentence[1:] + "."
