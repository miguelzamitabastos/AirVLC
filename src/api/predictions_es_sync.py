"""
Sincroniza predicciones v2 y valores reales hacia Elasticsearch (airvlc-predictions-v2).

Usado por predict_and_save (CI/local) y backfill_es_actuals sin depender de Flask.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Any

from src.api.es_indexer import ESIndexer

V2_STATIONS_DEFAULT = [
    "Francia",
    "Molí del Sol",
    "Pista de Silla",
    "Puerto Moll Trans. Ponent",
    "Puerto Valencia",
    "Puerto llit antic Túria",
    "Universidad Politécnica",
]


def _mongo_client_and_db():
    mongo_uri = (os.getenv("MONGO_URI") or "").strip()
    if not mongo_uri:
        return None, None
    try:
        from pymongo import MongoClient
    except Exception:
        return None, None
    client = MongoClient(mongo_uri)
    return client, client["airvlc_db"]


def _mongo_air_collection():
    client, db = _mongo_client_and_db()
    if db is None:
        return None, None
    return client, db["aire_realtime"]


def _mongo_predictions_history_collection():
    client, db = _mongo_client_and_db()
    if db is None:
        return None, None
    coll_name = os.getenv("AIRVLC_PREDICTIONS_COLLECTION", "predictions_history")
    return client, db[coll_name]


def _to_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _iso_z(dt: datetime) -> str:
    return _to_utc(dt).isoformat().replace("+00:00", "Z")


def _doc_observation_time(doc: dict) -> datetime | None:
    ts = doc.get("fecha")
    if ts is None:
        return None
    if isinstance(ts, datetime):
        return _to_utc(ts)
    return None


def fetch_latest_actuals_by_station(
    stations: list[str] | None = None,
) -> dict[str, datetime]:
    """Último timestamp observado en Mongo por estación (base para horizontes)."""
    stations = stations or V2_STATIONS_DEFAULT
    client, coll = _mongo_air_collection()
    out: dict[str, datetime] = {}
    if coll is None:
        return out
    try:
        for st in stations:
            doc = coll.find_one({"estacion": st}, sort=[("fecha", -1)])
            if not doc:
                continue
            ts = _doc_observation_time(doc)
            if ts:
                out[st] = ts
    finally:
        try:
            client.close()
        except Exception:
            pass
    return out


def index_actual_from_mongo_doc(es_indexer: ESIndexer, station: str, doc: dict) -> bool:
    ts = _doc_observation_time(doc)
    if ts is None:
        return False
    iso_ts = _iso_z(ts)
    doc_id = ESIndexer.build_document_id("v2", "actual", station, "-1", iso_ts)
    return es_indexer.index_prediction(
        {
            "document_id": doc_id,
            "station": station,
            "target_timestamp": iso_ts,
            "generated_at": iso_ts,
            "horizon_hours": -1,
            "pm25_actual": doc.get("pm25"),
            "no2_actual": doc.get("no2"),
            "o3_actual": doc.get("o3"),
            "prediction_type": "actual",
            "source": "mongo_realtime",
        }
    )


def index_latest_actuals(es_indexer: ESIndexer, stations: list[str] | None = None) -> int:
    """Indexa el último documento por estación (ciclo horario actual)."""
    stations = stations or V2_STATIONS_DEFAULT
    client, coll = _mongo_air_collection()
    if coll is None:
        return 0
    n = 0
    try:
        for st in stations:
            doc = coll.find_one({"estacion": st}, sort=[("fecha", -1)])
            if doc and index_actual_from_mongo_doc(es_indexer, st, doc):
                n += 1
    finally:
        try:
            client.close()
        except Exception:
            pass
    return n


def index_forecast(
    es_indexer: ESIndexer,
    station: str,
    horizon_hours: int,
    preds: dict,
    risk_payload: dict,
    meta: dict,
    base_dt: datetime,
) -> bool:
    target_dt = _to_utc(base_dt) + timedelta(hours=int(horizon_hours))
    target_ts = _iso_z(target_dt)
    model_used = meta.get("model_used", "LSTM_Attention_Multi")
    doc_id = ESIndexer.build_document_id(
        "v2", "forecast", station, str(horizon_hours), target_ts
    )
    pollutants = risk_payload.get("pollutants") or {}
    return es_indexer.index_prediction(
        {
            "document_id": doc_id,
            "station": station,
            "pm25_pred": round(float(preds["pm25"]), 2),
            "no2_pred": round(float(preds["no2"]), 2),
            "o3_pred": round(float(preds["o3"]), 2),
            "prediction_pm25": round(float(preds["pm25"]), 2),
            "target_timestamp": target_ts,
            "horizon_hours": int(horizon_hours),
            "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "model_used": model_used,
            "forecast_method": meta.get("forecast_method"),
            "risk_pm25": pollutants.get("pm25", {}).get("level"),
            "risk_no2": pollutants.get("no2", {}).get("level"),
            "risk_o3": pollutants.get("o3", {}).get("level"),
            "worst_pollutant": risk_payload.get("worst", {}).get("pollutant"),
            "worst_level": risk_payload.get("worst", {}).get("level"),
            "prediction_type": "forecast",
            "source": "api_predict_horizons",
        }
    )


def backfill_actuals_range(
    es_indexer: ESIndexer,
    since: datetime,
    until: datetime | None = None,
    stations: list[str] | None = None,
) -> dict[str, Any]:
    """
    Indexa histórico de aire_realtime como documentos ``actual`` (rellena hueco en Kibana).
    """
    stations = stations or V2_STATIONS_DEFAULT
    until = until or datetime.now(timezone.utc)
    since = _to_utc(since)
    until = _to_utc(until)

    client, coll = _mongo_air_collection()
    if coll is None:
        return {"indexed": 0, "error": "Mongo no configurado"}

    query = {
        "estacion": {"$in": stations},
        "fecha": {"$gte": since, "$lte": until},
        "is_synthetic": {"$ne": True},
    }
    projection = {"estacion": 1, "fecha": 1, "pm25": 1, "no2": 1, "o3": 1}

    indexed = 0
    skipped = 0
    try:
        cursor = coll.find(query, projection).sort("fecha", 1)
        for doc in cursor:
            st = doc.get("estacion")
            if not st:
                skipped += 1
                continue
            if index_actual_from_mongo_doc(es_indexer, st, doc):
                indexed += 1
            else:
                skipped += 1
    finally:
        try:
            client.close()
        except Exception:
            pass

    return {
        "indexed": indexed,
        "skipped": skipped,
        "since": _iso_z(since),
        "until": _iso_z(until),
        "stations": stations,
    }


def _parse_mongo_datetime(value) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return _to_utc(value)
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(timezone.utc)


def history_doc_to_es_payload(pred: dict) -> dict | None:
    """Convierte un doc de ``predictions_history`` al formato del índice v2."""
    station = pred.get("station") or pred.get("estacion")
    fecha_target = _parse_mongo_datetime(pred.get("fecha_target"))
    horizon_h = pred.get("horizon_h")
    if horizon_h is None:
        horizon_h = pred.get("horizon_hours")
    if not station or fecha_target is None or horizon_h is None:
        return None

    target_ts = _iso_z(fecha_target)
    made_at = _parse_mongo_datetime(pred.get("made_at")) or fecha_target
    generated_at = _iso_z(made_at)

    pm25 = pred.get("pm25_pred")
    no2 = pred.get("no2_pred")
    o3 = pred.get("o3_pred")
    nested = pred.get("predictions") or {}
    if pm25 is None:
        pm25 = nested.get("pm25")
    if no2 is None:
        no2 = nested.get("no2")
    if o3 is None:
        o3 = nested.get("o3")
    if pm25 is None and no2 is None and o3 is None:
        return None

    def _r(v):
        return round(float(v), 2) if v is not None else None

    doc_id = ESIndexer.build_document_id(
        "v2", "forecast", station, str(int(horizon_h)), target_ts
    )
    return {
        "document_id": doc_id,
        "station": station,
        "pm25_pred": _r(pm25),
        "no2_pred": _r(no2),
        "o3_pred": _r(o3),
        "prediction_pm25": _r(pm25),
        "target_timestamp": target_ts,
        "horizon_hours": int(horizon_h),
        "generated_at": generated_at,
        "model_used": pred.get("model_used", "LSTM_Attention_Multi"),
        "prediction_type": "forecast",
        # Mismo valor que predict_horizons para que los Lens del dashboard los incluyan
        "source": "api_predict_horizons",
    }


def backfill_forecasts_from_history(
    es_indexer: ESIndexer,
    since: datetime,
    until: datetime | None = None,
    stations: list[str] | None = None,
) -> dict[str, Any]:
    """
    Indexa ``predictions_history`` como documentos ``forecast`` en ES.
    """
    stations = stations or V2_STATIONS_DEFAULT
    until = until or datetime.now(timezone.utc)
    since = _to_utc(since)
    until = _to_utc(until)

    client, coll = _mongo_predictions_history_collection()
    if coll is None:
        return {"indexed": 0, "error": "Mongo no configurado"}

    query: dict[str, Any] = {
        "station": {"$in": stations},
        "fecha_target": {"$gte": since, "$lte": until},
    }
    projection = {
        "station": 1,
        "fecha_target": 1,
        "horizon_h": 1,
        "made_at": 1,
        "pm25_pred": 1,
        "no2_pred": 1,
        "o3_pred": 1,
    }

    batch: list[dict] = []
    skipped = 0
    indexed = 0
    batch_size = 500

    try:
        cursor = coll.find(query, projection).sort("fecha_target", 1)
        for pred in cursor:
            payload = history_doc_to_es_payload(pred)
            if payload is None:
                skipped += 1
                continue
            batch.append(payload)
            if len(batch) >= batch_size:
                ok, _err = es_indexer.index_bulk(batch)
                indexed += ok
                batch.clear()
        if batch:
            ok, _err = es_indexer.index_bulk(batch)
            indexed += ok
    finally:
        try:
            client.close()
        except Exception:
            pass

    return {
        "indexed": indexed,
        "skipped": skipped,
        "since": _iso_z(since),
        "until": _iso_z(until),
        "stations": stations,
        "collection": coll.name if coll is not None else "predictions_history",
    }
