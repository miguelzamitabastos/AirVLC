"""Tests del prediction tracker (normalización y métricas)."""

import os
import sys
from datetime import datetime, timedelta, timezone  # noqa: F401 — timedelta used in tests

import numpy as np
import pytest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT_DIR)

from src.ml.prediction_tracker import (
    DEFAULT_HORIZONS,
    TrackerConfig,
    _pred_fields,
    _r2,
    _realtime_hour_bounds,
    observation_base_from_meta,
    sort_pairs_chronological,
    select_recent_pairs_balanced,
    select_recent_pairs_by_batches,
    sort_pairs_recent_first,
)


class TestPredFields:
    def test_tracker_schema(self):
        pred = {
            "station": "Francia",
            "fecha_target": datetime(2026, 5, 19, 14, tzinfo=timezone.utc),
            "horizon_h": 24,
            "pm25_pred": 1.0,
            "no2_pred": 2.0,
            "o3_pred": 3.0,
        }
        station, fecha, horizon, values = _pred_fields(pred)
        assert station == "Francia"
        assert horizon == 24
        assert values["pm25"] == 1.0

    def test_api_cache_schema(self):
        made = datetime(2026, 5, 18, 14, tzinfo=timezone.utc)
        pred = {
            "station": "Francia",
            "horizon_hours": 48,
            "generated_at": made,
            "predictions": {"pm25": 4.0, "no2": 5.0, "o3": 6.0},
        }
        station, fecha, horizon, values = _pred_fields(pred)
        assert station == "Francia"
        assert horizon == 48
        assert fecha == made + timedelta(hours=48)
        assert values["no2"] == 5.0


class TestR2:
    def test_perfect_fit(self):
        y = np.array([1.0, 2.0, 3.0])
        assert _r2(y, y) == pytest.approx(1.0)

    def test_insufficient_points(self):
        assert _r2(np.array([1.0]), np.array([1.0])) is None


class TestSortPairs:
    def test_chronological_then_horizon(self):
        pairs = [
            {
                "station": "B",
                "made_at": datetime(2026, 5, 20, 10, tzinfo=timezone.utc),
                "fecha_target": datetime(2026, 5, 21, 10, tzinfo=timezone.utc),
                "horizon_h": 24,
            },
            {
                "station": "A",
                "made_at": datetime(2026, 5, 20, 10, tzinfo=timezone.utc),
                "fecha_target": datetime(2026, 5, 20, 10, tzinfo=timezone.utc),
                "horizon_h": 0,
            },
            {
                "station": "A",
                "made_at": datetime(2026, 5, 19, 8, tzinfo=timezone.utc),
                "fecha_target": datetime(2026, 5, 20, 8, tzinfo=timezone.utc),
                "horizon_h": 24,
            },
        ]
        out = sort_pairs_chronological(pairs)
        assert out[0]["made_at"].day == 19
        assert out[1]["horizon_h"] == 0
        assert out[2]["horizon_h"] == 24

    def test_recent_first(self):
        pairs = [
            {
                "station": "A",
                "made_at": datetime(2026, 5, 19, 8, tzinfo=timezone.utc),
                "horizon_h": 0,
            },
            {
                "station": "A",
                "made_at": datetime(2026, 5, 20, 10, tzinfo=timezone.utc),
                "horizon_h": 24,
            },
        ]
        out = sort_pairs_recent_first(pairs)
        assert out[0]["made_at"].day == 20
        assert out[1]["made_at"].day == 19

    def test_balanced_mixes_horizons(self):
        pairs = []
        base = datetime(2026, 5, 24, 10, tzinfo=timezone.utc)
        for h in (0, 24, 48):
            pairs.append(
                {
                    "station": "A",
                    "made_at": base,
                    "horizon_h": h,
                    "fecha_target": base + timedelta(hours=h),
                    "pm25_pred": 1.0,
                    "pm25_real": 1.0,
                }
            )
        out = select_recent_pairs_balanced(pairs, limit=3, horizons=(0, 24, 48))
        assert [p["horizon_h"] for p in out] == [0, 24, 48]

    def test_batches_includes_all_horizons_per_made_at(self):
        base = datetime(2026, 5, 24, 10, tzinfo=timezone.utc)
        older = datetime(2026, 5, 24, 8, tzinfo=timezone.utc)
        pairs = []
        for made, h in ((base, 0), (base, 24), (base, 48), (older, 0), (older, 72)):
            pairs.append(
                {
                    "station": "Francia",
                    "made_at": made,
                    "horizon_h": h,
                    "fecha_target": made + timedelta(hours=h),
                    "pm25_pred": 1.0,
                    "pm25_real": 2.0,
                }
            )
        shown, times = select_recent_pairs_by_batches(pairs, num_batches=1, horizons=(0, 24, 48, 72))
        assert len(times) == 1
        assert times[0] == base
        assert sorted({p["horizon_h"] for p in shown}) == [0, 24, 48]


class TestObservationBase:
    def test_from_meta_iso(self):
        base = observation_base_from_meta({"data_timestamp": "2026-05-18T06:35:22Z"})
        assert base.hour == 6 and base.minute == 35

    def test_hour_bounds_cover_subhour_readings(self):
        ft = datetime(2026, 5, 18, 6, 35, 22, tzinfo=timezone.utc)
        start, end = _realtime_hour_bounds(ft)
        assert start == datetime(2026, 5, 18, 6, 0, tzinfo=timezone.utc)
        assert end.hour == 7


class TestConfig:
    def test_default_horizons_match_v2(self):
        assert DEFAULT_HORIZONS == (0, 24, 48, 72)

    def test_from_env_requires_mongo(self, monkeypatch):
        monkeypatch.delenv("MONGO_URI", raising=False)
        with pytest.raises(RuntimeError, match="MONGO_URI"):
            TrackerConfig.from_env()
