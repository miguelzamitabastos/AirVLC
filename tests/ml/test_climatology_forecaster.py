"""Tests for ClimatologyForecaster and predictions log."""

from __future__ import annotations

import csv
from datetime import datetime, timezone

import pytest

from src.ml.climatology_forecaster import ClimatologyForecaster
from src.ml.predictions_log_v2 import append_predictions_log_v2


@pytest.fixture(scope="module")
def climatology() -> ClimatologyForecaster:
    return ClimatologyForecaster()


def test_climatology_has_moli_del_sol(climatology: ClimatologyForecaster):
    assert climatology.has_station("Molí del Sol")


def test_o3_diurnal_pattern_may(climatology: ClimatologyForecaster):
    """O3 at 14h in May should be higher than at 5h for Molí del Sol."""
    station = "Molí del Sol"
    month = 5
    v_night, _ = climatology._lookup(station, "o3", month, 5)
    v_noon, _ = climatology._lookup(station, "o3", month, 14)
    assert v_noon > v_night


def test_forecast_bias_correction_moves_toward_observed(climatology: ClimatologyForecaster):
    now = datetime(2026, 5, 24, 9, 0, tzinfo=timezone.utc)
    target = datetime(2026, 5, 25, 9, 0, tzinfo=timezone.utc)
    # O3 muy por debajo de la climatología de las 9h
    current = {"pm25": 8.0, "no2": 5.0, "o3": 20.0}
    res = climatology.forecast(
        "Molí del Sol", target, current_observed=current, now_dt=now
    )
    assert res["o3"]["value"] < res["o3"]["climatology"]
    assert res["o3"]["bias_applied"] < 0


def test_predictions_log_extended_columns(monkeypatch, tmp_path):
    log_file = tmp_path / "predictions_log.csv"
    monkeypatch.setattr(
        "src.ml.predictions_log_v2.predictions_log_path",
        lambda: str(log_file),
    )

    append_predictions_log_v2(
        "Molí del Sol",
        24,
        {"pm25": 9.5, "no2": 8.0, "o3": 40.0},
        model_name="climatology_v2",
        forecast_method="climatology_bias_corrected",
        climatology={"pm25": 12.0, "no2": 14.0, "o3": 58.0},
        bias_applied={"pm25": -2.0, "no2": -5.0, "o3": -18.0},
    )

    with open(log_file, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        row = next(reader)

    assert "forecast_method" in row
    assert row["forecast_method"] == "climatology_bias_corrected"
    assert row["climatology_used"] == "1"
    assert float(row["o3_clim"]) == 58.0
    assert float(row["o3_bias"]) == -18.0
