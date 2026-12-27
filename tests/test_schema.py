from pathlib import Path

import pytest

from src.config import CITIES_SAMPLE_CSV
from src.schema import SchemaError, load_cities_csv, ranking_candidates, validate_cities_frame


def test_sample_csv_matches_schema():
    frame = load_cities_csv(CITIES_SAMPLE_CSV)
    assert len(frame) >= 5
    assert set(frame["data_quality"]) == {"ok"}


def test_missing_column_is_rejected(tmp_path: Path):
    frame = load_cities_csv(CITIES_SAMPLE_CSV).drop(columns=["price_per_night"])
    with pytest.raises(SchemaError, match="price_per_night"):
        validate_cities_frame(frame)


def test_ranking_keeps_only_ok_rows():
    frame = load_cities_csv(CITIES_SAMPLE_CSV)
    frame.loc[0, "data_quality"] = "missing_price"
    candidates = ranking_candidates(frame)
    assert "missing_price" not in set(candidates["data_quality"])
    assert len(candidates) == len(frame) - 1
