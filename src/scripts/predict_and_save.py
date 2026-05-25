from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta, timezone
from typing import Dict, Tuple


ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT_DIR)

try:  # pragma: no cover
    from dotenv import load_dotenv

    load_dotenv(os.path.join(ROOT_DIR, ".env"))
except Exception:  # pragma: no cover
    pass

V2_STATIONS = [
    "Francia",
    "Molí del Sol",
    "Pista de Silla",
    "Puerto Moll Trans. Ponent",
    "Puerto Valencia",
    "Puerto llit antic Túria",
    "Universidad Politécnica",
]

HORIZONS_HOURS = [0, 24, 48, 72]
MODEL_NAME = "LSTM_Attention_Multi"


def _mongo_predictions_cache() -> Tuple[object | None, object | None]:
    mongo_uri = (os.getenv("MONGO_URI") or "").strip()
    if not mongo_uri:
        return None, None
    try:
        from pymongo import MongoClient
    except Exception as e:  # pragma: no cover
        raise RuntimeError(f"pymongo no disponible: {e}") from e
    client = MongoClient(mongo_uri)
    db = client["airvlc_db"]
    return client, db["predictions_cache"]


def _save_prediction_cache(
    station: str,
    horizon_hours: int,
    preds: dict,
    risk_payload: dict,
    meta: dict,
) -> None:
    client, coll = _mongo_predictions_cache()
    if coll is None:
        raise RuntimeError("Mongo no configurado (falta MONGO_URI).")
    try:
        now = datetime.now(timezone.utc)
        model_used = meta.get("model_used", MODEL_NAME)
        forecast_method = meta.get("forecast_method", "lstm_attention_multi")
        doc = {
            "station": station,
            "horizon_hours": int(horizon_hours),
            "predictions": {
                "pm25": round(float(preds["pm25"]), 2),
                "no2": round(float(preds["no2"]), 2),
                "o3": round(float(preds["o3"]), 2),
            },
            "pollutants": risk_payload.get("pollutants", {}),
            "worst": risk_payload.get("worst", {}),
            "model_used": model_used,
            "forecast_method": forecast_method,
            "generated_at": now,
            "expires_at": now + timedelta(hours=2),
        }
        coll.update_one(
            {"station": station, "horizon_hours": int(horizon_hours)},
            {"$set": doc},
            upsert=True,
        )
    finally:
        try:
            client.close()
        except Exception:
            pass


def _infer_one(
    feature_extractor,
    model_loader,
    risk_classifier,
    station: str,
    horizon_hours: int,
) -> dict:
    from src.ml.forecast_v2_infer import infer_station_horizon_v2
    from src.ml.predictions_log_v2 import append_predictions_log_v2

    real_station, preds, risk_payload, meta = infer_station_horizon_v2(
        feature_extractor,
        model_loader,
        risk_classifier,
        station,
        horizon_hours,
        model_name=MODEL_NAME,
    )

    if int(horizon_hours) > 0:
        append_predictions_log_v2(
            real_station,
            int(horizon_hours),
            {"pm25": preds["pm25"], "no2": preds["no2"], "o3": preds["o3"]},
            model_name=MODEL_NAME,
            forecast_method=meta.get("forecast_method"),
        )

    return {
        "station": real_station,
        "horizon_hours": int(horizon_hours),
        "preds": preds,
        "risk": risk_payload,
        "meta": meta or {},
    }


def main() -> int:
    mongo_uri = (os.getenv("MONGO_URI") or "").strip()
    if not mongo_uri:
        print("❌ Falta MONGO_URI en variables de entorno.")
        return 2

    models_dir = os.path.join(ROOT_DIR, "models")

    print("\n" + "=" * 72)
    print("AirVLC — predict_and_save (Mongo cache + Elasticsearch v2)")
    print("=" * 72)

    from src.api.es_indexer import ESIndexer
    from src.api.feature_extractor_v2 import FeatureExtractorV2
    from src.api.model_loader import ModelLoader
    from src.api.predictions_es_sync import (
        fetch_latest_actuals_by_station,
        index_forecast,
        index_latest_actuals,
    )
    from src.ml.append_to_dataset_v2 import append_to_dataset_v2
    from src.ml.prediction_tracker import observation_base_from_meta, record_prediction_history
    from src.ml.risk_classifier_v2 import RiskClassifierV2

    es_indexer = ESIndexer(index_name="airvlc-predictions-v2")
    es_ok = es_indexer.is_connected
    if es_ok:
        n_actuals = index_latest_actuals(es_indexer, V2_STATIONS)
        print(f"📤 ES: {n_actuals} actuals (último Mongo por estación)")
    else:
        print(
            "⚠️  ES no conectado — Kibana no se actualizará. "
            f"ES_HOST={os.getenv('ES_HOST', 'http://localhost:9200')}"
        )
    base_ts_by_station = fetch_latest_actuals_by_station(V2_STATIONS) if es_ok else {}

    try:
        append_result = append_to_dataset_v2()
        print(f"📊 append_to_dataset_v2: {append_result}")
    except Exception as e:
        print(f"⚠️ append_to_dataset_v2: {e}")

    feature_extractor = FeatureExtractorV2()
    model_loader = ModelLoader(models_dir)
    if not getattr(model_loader, "is_ready", False):
        print("❌ ModelLoader no está listo.")
        return 3
    risk_classifier = RiskClassifierV2()

    try:
        inject_out = feature_extractor.inject_latest_from_mongo()
        print(f"🔄 Mongo inject: {inject_out}")
    except Exception as e:
        print(f"⚠️ Mongo inject: {e}")

    results: dict = {"stations": {}, "errors": []}

    for st in V2_STATIONS:
        results["stations"][st] = {}
        for h in HORIZONS_HOURS:
            try:
                out = _infer_one(feature_extractor, model_loader, risk_classifier, st, h)
                _save_prediction_cache(out["station"], h, out["preds"], out["risk"], out["meta"])
                base_dt = base_ts_by_station.get(out["station"]) or base_ts_by_station.get(st)
                if base_dt is None:
                    base_dt = observation_base_from_meta(out.get("meta"))
                if es_ok:
                    index_forecast(
                        es_indexer,
                        out["station"],
                        h,
                        out["preds"],
                        out["risk"],
                        out["meta"],
                        base_dt,
                    )
                target_dt = base_dt + timedelta(hours=int(h))
                record_prediction_history(
                    station=out["station"],
                    horizon_h=h,
                    pm25=out["preds"]["pm25"],
                    no2=out["preds"]["no2"],
                    o3=out["preds"]["o3"],
                    made_at=base_dt,
                    fecha_target=target_dt,
                )
                results["stations"][st][f"+{h}h"] = {
                    "pm25": round(float(out["preds"]["pm25"]), 2),
                    "no2": round(float(out["preds"]["no2"]), 2),
                    "o3": round(float(out["preds"]["o3"]), 2),
                    "worst_level": out["risk"].get("worst", {}).get("level"),
                    "model": MODEL_NAME,
                }
                print(
                    f"✅ {out['station']:<28} h={h:<2}  "
                    f"pm25={out['preds']['pm25']:<6}  no2={out['preds']['no2']:<6}  "
                    f"o3={out['preds']['o3']:<6}  ({MODEL_NAME})"
                )
            except Exception as e:
                msg = f"{st} h={h}: {e}"
                results["errors"].append(msg)
                print(f"❌ {msg}")

    print(f"\nDone. errors={len(results['errors'])}")
    return 4 if results["errors"] else 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
