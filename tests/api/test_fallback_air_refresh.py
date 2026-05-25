"""Tests refresh en vivo Puerto Valencia: proxy GVA antes que WAQI."""

import os
import sys
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT_DIR)


@pytest.fixture(autouse=True)
def clear_refresh_cache():
    import src.api.routes_v2 as routes

    routes._FALLBACK_AIR_REFRESH_AT.clear()
    yield
    routes._FALLBACK_AIR_REFRESH_AT.clear()


def _mongo_doc(station: str, hours_ago: float, source: str = "waqi") -> dict:
    dt = datetime.now(timezone.utc) - timedelta(hours=hours_ago)
    return {
        "estacion": station,
        "fecha": dt,
        "fecha_iso": dt.isoformat(),
        "source": source,
        "pm25": 10.0,
        "no2": 20.0,
        "o3": 30.0,
        "is_canonical_v2": True,
    }


@patch("src.api.routes_v2._latest_canonical_mongo_doc")
@patch("src.ingestion.gva_rvvcca_csv_client.refresh_gva_spatial_proxy_for_station")
def test_stale_waqi_prefers_gva_proxy(mock_gva_proxy, mock_latest):
    import src.api.routes_v2 as routes

    stale = _mongo_doc("Puerto Valencia", hours_ago=48, source="waqi")
    fresh_proxy = _mongo_doc("Puerto Valencia", hours_ago=2, source="gva_spatial_proxy")
    mock_latest.return_value = stale
    mock_gva_proxy.return_value = fresh_proxy

    out = routes._refresh_fallback_air_if_stale("Puerto Valencia", force=True)

    mock_gva_proxy.assert_called_once()
    assert out is fresh_proxy


@patch("src.api.routes_v2._latest_canonical_mongo_doc")
@patch("src.ingestion.waqi_air_quality_client.fetch_station_payload")
@patch("src.ingestion.gva_rvvcca_csv_client.refresh_gva_spatial_proxy_for_station", return_value=None)
def test_skips_waqi_http_when_fresh_in_mongo(mock_gva, mock_waqi_fetch, mock_latest):
    import src.api.routes_v2 as routes

    fresh = _mongo_doc("Puerto Valencia", hours_ago=1, source="gva_spatial_proxy")
    mock_latest.return_value = fresh

    out = routes._refresh_fallback_air_if_stale("Puerto Valencia")

    mock_waqi_fetch.assert_not_called()
    mock_gva.assert_not_called()
    assert out is fresh


@patch("src.api.routes_v2._latest_canonical_mongo_doc")
def test_cooldown_avoids_second_network_refresh(mock_latest):
    import src.api.routes_v2 as routes

    stale = _mongo_doc("Puerto Valencia", hours_ago=48, source="waqi")
    mock_latest.return_value = stale

    with patch(
        "src.ingestion.gva_rvvcca_csv_client.refresh_gva_spatial_proxy_for_station"
    ) as mock_gva:
        mock_gva.return_value = _mongo_doc("Puerto Valencia", 2, "gva_spatial_proxy")
        routes._refresh_fallback_air_if_stale("Puerto Valencia", force=True)
        routes._refresh_fallback_air_if_stale("Puerto Valencia")
        assert mock_gva.call_count == 1
