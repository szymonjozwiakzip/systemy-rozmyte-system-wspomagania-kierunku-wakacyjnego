from src.fuzzy.controller import evaluate_destination


def test_score_is_within_unit_interval():
    score = evaluate_destination(0.8, 0.7, 0.9, "city_break")
    assert 0.0 <= score <= 1.0


def test_high_fits_outrank_low_fits():
    high = evaluate_destination(0.95, 0.95, 0.95, "city_break")
    low = evaluate_destination(0.10, 0.10, 0.10, "city_break")
    assert high > low


def test_low_flight_fit_hurts_city_break_more_than_leisure():
    weather, price, flight = 0.90, 0.90, 0.15
    city_break = evaluate_destination(weather, price, flight, "city_break")
    leisure = evaluate_destination(weather, price, flight, "wypoczynek")
    assert city_break < leisure


def test_small_input_change_does_not_jump_score():
    base = evaluate_destination(0.70, 0.70, 0.70, "city_break")
    nearby = evaluate_destination(0.72, 0.70, 0.70, "city_break")
    assert abs(base - nearby) < 0.08


def test_weaker_price_lowers_city_break_score():
    strong = evaluate_destination(1.0, 0.92, 0.99, "city_break")
    weaker_price = evaluate_destination(1.0, 0.50, 1.0, "city_break")
    assert strong > weaker_price
