"""
/risk con offset_hours=0 debe usar lecturas GVA/WAQI (Mongo), igual que /profile/recommend.
Las alertas de la app dependen de este contrato.
"""

import json
from unittest.mock import patch

import pytest


def _make_fake_feature_extractor():
    import numpy as np

    class FakeExtractor:
        def get_features(self, station_name, offset_hours=0):
            meta = {
                "data_timestamp": "2026-05-07T12:00:00",
                "data_window_start": "2026-05-06T13:00:00",
                "data_age_minutes": 42,
            }
            features = np.random.rand(1, 24, 44).astype(np.float32)
            return features, station_name or "Universidad Politécnica", meta

        def inverse_transform_predictions(self, y_scaled):
            # Valores LSTM ficticios (distintos de los observados en tests)
            return {"pm25": 5.0, "no2": 4.0, "o3": 91.2}

        def reload(self):
            pass

        def inject_latest_from_mongo(self, stations=None):
            return {"updated": [], "skipped": [], "errors": []}

    return FakeExtractor()


def _make_fake_loader():
    import numpy as np

    class FakeLoader:
        is_ready = True
        best_model_name = "LSTM_Attention_Multi"
        models = {"LSTM_Attention_Multi": True}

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


class TestRiskUsesObservedNow:
    @patch("src.api.routes_v2._latest_canonical_mongo_doc")
    @patch("src.api.routes_v2._fetch_now_observed_values")
    def test_risk_horizon_zero_uses_mongo_observed(self, mock_fetch, mock_latest, client):
        mock_fetch.return_value = {"pm25": 9.0, "no2": 7.0, "o3": 109.0}
        mock_latest.return_value = {
            "source": "mongo_observed",
            "fecha_iso": "2026-05-24T16:35:00",
            "pm25": 9.0,
            "no2": 7.0,
            "o3": 109.0,
        }

        resp = client.post(
            "/api/v2/risk",
            data=json.dumps({"station": "Universidad Politécnica"}),
            content_type="application/json",
        )
        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert body["predictions"]["o3"] == 109.0
        assert body["pollutants"]["o3"]["value"] == 109.0
        assert body["pollutants"]["o3"]["level"] == "moderado"

    @patch("src.api.routes_v2._fetch_now_observed_values")
    def test_risk_without_mongo_falls_back_to_model(self, mock_fetch, client):
        mock_fetch.return_value = None

        resp = client.post(
            "/api/v2/risk",
            data=json.dumps({"station": "Universidad Politécnica"}),
            content_type="application/json",
        )
        assert resp.status_code == 200
        body = resp.get_json()
        assert body["predictions"]["o3"] == 91.2
        assert body["pollutants"]["o3"]["level"] == "bueno"

    @patch("src.api.routes_v2._latest_canonical_mongo_doc")
    @patch("src.api.routes_v2._fetch_now_observed_values")
    def test_risk_matches_recommend_for_same_station(self, mock_fetch, mock_latest, client):
        observed = {"pm25": 9.0, "no2": 7.0, "o3": 109.0}
        mock_fetch.return_value = observed
        mock_latest.return_value = {"source": "mongo_observed", **observed}

        risk = client.post(
            "/api/v2/risk",
            data=json.dumps({"station": "Universidad Politécnica"}),
            content_type="application/json",
        ).get_json()
        rec = client.post(
            "/api/v2/profile/recommend",
            data=json.dumps({"station": "Universidad Politécnica"}),
            content_type="application/json",
        ).get_json()

        assert risk["predictions"] == rec["predictions"]
        assert risk["pollutants"]["o3"] == rec["pollutants"]["o3"]
        assert risk["worst"]["pollutant"] == rec["worst"]["pollutant"]
