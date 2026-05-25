"""
GET /api/v2/map?horizon=0 debe devolver los mismos valores que /profile/recommend (Inicio).
"""

import json
from unittest.mock import patch

import pytest


def _make_fake_feature_extractor():
    import numpy as np

    class FakeExtractor:
        def get_features(self, station_name, offset_hours=0):
            meta = {"data_timestamp": "2026-05-07T12:00:00", "data_age_minutes": 42}
            return np.random.rand(1, 24, 44).astype(np.float32), station_name, meta

        def get_features_for_horizon(self, station_name, horizon_hours=0):
            return self.get_features(station_name, offset_hours=horizon_hours)

        def inverse_transform_predictions(self, y_scaled):
            return {"pm25": 5.0, "no2": 11.0, "o3": 60.0}

        def reload(self):
            pass

        def inject_latest_from_mongo(self, stations=None):
            return {"updated": [], "skipped": [], "errors": []}

    return FakeExtractor()


def _make_fake_loader():
    import numpy as np

    class FakeLoader:
        is_ready = True

        def predict(self, features, model_name=None):
            return np.array([[0.3, 0.5, 0.7]], dtype=np.float32)

    return FakeLoader()


@pytest.fixture
def client():
    import os
    import sys

    ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    sys.path.insert(0, ROOT_DIR)

    from flask import Flask
    from src.api.routes_v2 import create_api_v2_blueprint

    app = Flask(__name__)
    app.config["TESTING"] = True
    app.config["MODEL_LOADER"] = _make_fake_loader()
    bp = create_api_v2_blueprint(feature_extractor=_make_fake_feature_extractor())
    app.register_blueprint(bp)
    return app.test_client()


class TestMapMatchesRecommendNow:
    @patch("src.api.routes_v2._latest_canonical_mongo_doc")
    @patch("src.api.routes_v2._fetch_now_observed_values")
    def test_map_horizon_zero_matches_recommend(self, mock_fetch, mock_latest, client):
        observed = {"pm25": 9.0, "no2": 7.0, "o3": 109.0}
        mock_fetch.return_value = observed
        mock_latest.return_value = {"source": "mongo_observed", **observed}

        station = "Universidad Politécnica"
        rec = client.post(
            "/api/v2/profile/recommend",
            data=json.dumps({"station": station}),
            content_type="application/json",
        ).get_json()
        map_row = client.get(
            f"/api/v2/map?pollutant=no2&horizon=0"
        ).get_json()
        assert map_row["success"] is True
        st = next(s for s in map_row["stations"] if s["station"] == station)
        assert st["value"] == rec["predictions"]["no2"]
        assert st["all_predictions"]["no2"] == rec["predictions"]["no2"]
        assert st["all_predictions"]["pm25"] == rec["predictions"]["pm25"]
        assert st["all_predictions"]["o3"] == rec["predictions"]["o3"]

    @patch("src.api.routes_v2._fetch_now_observed_values")
    def test_map_horizon_24_uses_forecast_not_observed(self, mock_fetch, client):
        mock_fetch.return_value = {"pm25": 9.0, "no2": 7.0, "o3": 109.0}
        map_row = client.get(
            "/api/v2/map?pollutant=no2&horizon=24&station=Universidad%20Polit%C3%A9cnica"
        ).get_json()
        # Sin estación en query el endpoint recorre todas; buscamos Politécnica
        st = next(
            s for s in map_row["stations"]
            if s["station"] == "Universidad Politécnica"
        )
        # LSTM fake devuelve no2=11, observado=7
        assert st["value"] == 11.0
        assert st["meta"]["horizon_hours"] == 24
