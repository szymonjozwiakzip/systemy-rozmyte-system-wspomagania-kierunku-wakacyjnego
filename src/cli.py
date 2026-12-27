"""Prosty podgląd rankingu bez interfejsu Streamlit."""

from __future__ import annotations

import argparse

from src.ranking import rank_destinations


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Rozmyty ranking kierunków wakacyjnych."
    )
    parser.add_argument("--month", type=int, default=None, help="Miesiąc wyjazdu 1-12")
    parser.add_argument("--airport", default=None, help="Lotnisko wylotu, np. POZ albo WAW")
    parser.add_argument(
        "--temperature",
        default=None,
        help="Preferencja: chłodno / przyjemnie / gorąco",
    )
    parser.add_argument("--budget", type=float, default=None, help="Budżet za noc")
    parser.add_argument(
        "--profile",
        default=None,
        help="Profil: city_break albo wypoczynek",
    )
    parser.add_argument("--top", type=int, default=5, help="Liczba wyników")
    parser.add_argument("--csv", default=None, help="Ścieżka do bazy miast")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    ranking = rank_destinations(
        {
            "month": args.month,
            "departure_airport": args.airport,
            "temperature_preference": args.temperature,
            "budget_per_night": args.budget,
            "profile": args.profile,
            "top_n": args.top,
        },
        cities_path=args.csv,
        top_n=args.top,
    )
    columns = [
        "rank",
        "city_name",
        "temp_c",
        "price_per_night",
        "flight_hours",
        "weather_fit",
        "price_fit",
        "flight_fit",
        "score",
        "explanation",
    ]
    print(ranking[columns].to_string(index=False))


if __name__ == "__main__":
    main()
