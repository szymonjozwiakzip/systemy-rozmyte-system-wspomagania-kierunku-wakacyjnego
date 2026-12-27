"""Wykresy funkcji przynależności i powierzchni sterowania."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from src.config import FIGURES_DIR
from src.fuzzy.controller import evaluate_destination
from src.fuzzy.membership import (
    FIT_UNIVERSE,
    HOURS_UNIVERSE,
    RATIO_UNIVERSE,
    TEMP_UNIVERSE,
    flight_fit,
    flight_term_curves,
    linguistic_high,
    linguistic_low,
    linguistic_medium,
    output_high,
    output_low,
    output_medium,
    output_very_high,
    output_very_low,
    price_fit,
    temperature_membership_curve,
)


def _save(fig: plt.Figure, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


def plot_temperature_sets(output_dir: Path = FIGURES_DIR) -> Path:
    fig, axis = plt.subplots(figsize=(8, 4.5))
    for preference in ("chłodno", "przyjemnie", "gorąco"):
        axis.plot(TEMP_UNIVERSE, temperature_membership_curve(preference), label=preference)
    axis.set_title("Etap A — preferencje temperatury")
    axis.set_xlabel("Typowa temperatura miesiąca [°C]")
    axis.set_ylabel("weather_fit")
    axis.set_ylim(-0.05, 1.05)
    axis.legend()
    axis.grid(alpha=0.3)
    return _save(fig, output_dir / "membership_temperature.png")


def plot_price_and_flight(output_dir: Path = FIGURES_DIR) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    price_curve = [price_fit(ratio * 100.0, 100.0) for ratio in RATIO_UNIVERSE]
    axes[0].plot(RATIO_UNIVERSE, price_curve)
    axes[0].set_title("Zgodność ceny względem budżetu")
    axes[0].set_xlabel("cena / budżet")
    axes[0].set_ylabel("price_fit")
    axes[0].grid(alpha=0.3)

    axes[1].plot(HOURS_UNIVERSE, [flight_fit(hours) for hours in HOURS_UNIVERSE], label="flight_fit")
    for name, curve in flight_term_curves().items():
        axes[1].plot(HOURS_UNIVERSE, curve, linestyle="--", label=name)
    axes[1].set_title("Czas lotu")
    axes[1].set_xlabel("szacowany czas lotu [h]")
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    return _save(fig, output_dir / "membership_price_flight.png")


def plot_controller_terms(output_dir: Path = FIGURES_DIR) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    axes[0].plot(FIT_UNIVERSE, linguistic_low(), label="niska")
    axes[0].plot(FIT_UNIVERSE, linguistic_medium(), label="średnia")
    axes[0].plot(FIT_UNIVERSE, linguistic_high(), label="wysoka")
    axes[0].set_title("Termy wejść sterownika")
    axes[0].set_xlabel("zgodność kryterium")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    axes[1].plot(FIT_UNIVERSE, output_very_low(), label="bardzo niskie")
    axes[1].plot(FIT_UNIVERSE, output_low(), label="niskie")
    axes[1].plot(FIT_UNIVERSE, output_medium(), label="średnie")
    axes[1].plot(FIT_UNIVERSE, output_high(), label="wysokie")
    axes[1].plot(FIT_UNIVERSE, output_very_high(), label="bardzo wysokie")
    axes[1].set_title("Termy wyjścia destination_fit")
    axes[1].set_xlabel("dopasowanie kierunku")
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    return _save(fig, output_dir / "membership_controller_terms.png")


def plot_control_surfaces(output_dir: Path = FIGURES_DIR) -> Path:
    weather_axis = np.linspace(0.0, 1.0, 21)
    flight_axis = np.linspace(0.0, 1.0, 21)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), subplot_kw={"projection": "3d"})
    grid_w, grid_f = np.meshgrid(weather_axis, flight_axis)

    for axis, profile, title in (
        (axes[0], "city_break", "City Break"),
        (axes[1], "wypoczynek", "Wypoczynek"),
    ):
        scores = np.zeros_like(grid_w)
        for i in range(grid_w.shape[0]):
            for j in range(grid_w.shape[1]):
                scores[i, j] = evaluate_destination(grid_w[i, j], 0.85, grid_f[i, j], profile)
        axis.plot_surface(grid_w, grid_f, scores, cmap="viridis", linewidth=0)
        axis.set_title(title)
        axis.set_xlabel("weather_fit")
        axis.set_ylabel("flight_fit")
        axis.set_zlabel("score")
        axis.set_zlim(0, 1)
    fig.suptitle("Powierzchnia sterowania przy price_fit = 0.85")
    return _save(fig, output_dir / "control_surface_profiles.png")


def generate_all_figures(output_dir: Path = FIGURES_DIR) -> list[Path]:
    return [
        plot_temperature_sets(output_dir),
        plot_price_and_flight(output_dir),
        plot_controller_terms(output_dir),
        plot_control_surfaces(output_dir),
    ]


if __name__ == "__main__":
    for figure in generate_all_figures():
        print(figure)
