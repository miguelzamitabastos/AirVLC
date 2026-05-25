from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Dict, Optional, Tuple

MODEL_NAME = "LSTM_Attention_Multi"


def _mongo_air_collection():
    mongo_uri = (os.getenv("MONGO_URI") or "").strip()
    if not mongo_uri:
        return None, None
    try:
        from pymongo import MongoClient
    except Exception:
        return None, None
    client = MongoClient(mongo_uri)
    return client, client["airvlc_db"]["aire_realtime"]


def fetch_now_observed_values(station: str) -> Optional[Dict[str, float]]:
    """Última lectura canónica en Mongo (horizonte 0)."""
    client, coll = _mongo_air_collection()
    if coll is None:
        return None
    try:
        doc = coll.find_one(
            {"estacion": station, "is_canonical_v2": True},
            sort=[("fecha_iso", -1)],
        )
        if not doc:
            return None
        out: Dict[str, float] = {}
        for pol in ("pm25", "no2", "o3"):
            v = doc.get(pol)
            if v is None:
                continue
            try:
                fv = float(v)
                if fv > 0:
                    out[pol] = round(fv, 2)
            except (TypeError, ValueError):
                pass
        return out if out else None
    finally:
        try:
            client.close()
        except Exception:
            pass


def infer_station_horizon_v2(
    feature_extractor,
    model_loader,
    risk_classifier,
    station: str,
    horizon_hours: int,
    model_name: str = MODEL_NAME,
) -> Tuple[str, Dict[str, float], dict, dict]:
    """Devuelve (real_station, preds, risk_payload, meta) vía LSTM_Attention_Multi."""
    h = int(horizon_hours or 0)
    loader = model_loader
    if not loader or not getattr(loader, "is_ready", False):
        raise RuntimeError("Modelos no disponibles para predicción")
    if feature_extractor is None:
        raise RuntimeError("FeatureExtractorV2 no disponible")

    features, real_station, meta = feature_extractor.get_features_for_horizon(
        station, horizon_hours=h,
    )
    y_scaled = loader.predict(features, model_name=model_name)
    preds = feature_extractor.inverse_transform_predictions(y_scaled)

    if h == 0:
        obs = fetch_now_observed_values(real_station)
        if obs:
            for pol in ("pm25", "no2", "o3"):
                if pol in obs:
                    preds[pol] = obs[pol]
            meta = {**(meta or {}), "source": "mongo_observed"}

    risk_payload = risk_classifier.classify_multi(
        pm25=preds["pm25"], no2=preds["no2"], o3=preds["o3"], station=real_station,
    )
    meta = {
        **(meta or {}),
        "horizon_hours": h,
        "model_used": model_name,
        "forecast_method": "lstm_attention_multi",
        "source": meta.get("source") or "realtime_forecast",
    }
    return real_station, preds, risk_payload, meta
