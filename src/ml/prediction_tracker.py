from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Iterable, Optional

import numpy as np

try:
    from pymongo import ASCENDING, DESCENDING, MongoClient, UpdateOne
    from pymongo.collection import Collection
except ImportError:  # pragma: no cover
    MongoClient = None  # type: ignore[misc, assignment]
    Collection = object  # type: ignore[misc, assignment]

TARGETS = ("pm25", "no2", "o3")
DEFAULT_HORIZONS = (0, 24, 48, 72)


@dataclass
class TrackerConfig:
    mongo_uri: str
    db_name: str = "airvlc_db"
    realtime_collection: str = "aire_realtime"
    predictions_collection: str = "predictions_history"
    accuracy_collection: str = "prediction_accuracy"
    horizons: tuple[int, ...] = field(default_factory=lambda: DEFAULT_HORIZONS)

    @classmethod
    def from_env(cls) -> TrackerConfig:
        mongo_uri = os.environ.get("MONGO_URI", "").strip()
        if not mongo_uri:
            raise RuntimeError("MONGO_URI no está definida en el entorno.")
        return cls(
            mongo_uri=mongo_uri,
            db_name=os.environ.get("AIRVLC_DB_NAME", "airvlc_db"),
            realtime_collection=os.environ.get(
                "AIRVLC_REALTIME_COLLECTION", "aire_realtime"
            ),
            predictions_collection=os.environ.get(
                "AIRVLC_PREDICTIONS_COLLECTION", "predictions_history"
            ),
            accuracy_collection=os.environ.get(
                "AIRVLC_ACCURACY_COLLECTION", "prediction_accuracy"
            ),
        )


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _hour_floor(dt: datetime) -> datetime:
    dt = _ensure_utc(dt)
    return dt.replace(minute=0, second=0, microsecond=0)


def _realtime_hour_bounds(fecha_target: datetime) -> tuple[datetime, datetime]:
    """Ventana [inicio, fin) UTC para emparejar lecturas GVA (p. ej. 06:35:22)."""
    start = _hour_floor(fecha_target)
    return start, start + timedelta(hours=1)


def observation_base_from_meta(meta: dict | None) -> datetime:
    """Timestamp de la observación usada en inferencia (meta.data_timestamp del extractor)."""
    raw = (meta or {}).get("data_timestamp")
    if not raw:
        return _hour_floor(datetime.now(timezone.utc))
    if isinstance(raw, datetime):
        return _ensure_utc(raw)
    return datetime.fromisoformat(str(raw).replace("Z", "+00:00")).astimezone(timezone.utc)


def find_realtime_for_target(
    realtime_col: Collection,
    station: str,
    fecha_target: datetime,
) -> dict | None:
    """Busca el dato real en la misma hora UTC que fecha_target (no exige igualdad exacta)."""
    hour_start, hour_end = _realtime_hour_bounds(fecha_target)
    return realtime_col.find_one(
        {"estacion": station, "fecha": {"$gte": hour_start, "$lt": hour_end}},
        projection={"pm25": 1, "no2": 1, "o3": 1, "fecha": 1, "_id": 0},
        sort=[("fecha", DESCENDING)],
    )


def _pred_fields(pred: dict) -> tuple[str, datetime, int, dict[str, float | None]]:
    """Normaliza documentos del tracker o del esquema legacy en predictions_cache."""
    station = pred.get("station") or pred.get("estacion")
    if not station:
        raise ValueError("Predicción sin campo station/estacion")

    horizon_h = pred.get("horizon_h")
    if horizon_h is None:
        horizon_h = pred.get("horizon_hours")
    if horizon_h is None:
        raise ValueError("Predicción sin horizonte (horizon_h / horizon_hours)")

    fecha_target = pred.get("fecha_target")
    if fecha_target is None and pred.get("made_at") is not None:
        fecha_target = _ensure_utc(pred["made_at"]) + timedelta(hours=int(horizon_h))
    if fecha_target is None and pred.get("generated_at") is not None:
        fecha_target = _ensure_utc(pred["generated_at"]) + timedelta(hours=int(horizon_h))

    if fecha_target is None:
        raise ValueError("Predicción sin fecha_target ni made_at/generated_at")

    values: dict[str, float | None] = {}
    nested = pred.get("predictions") or {}
    for t in TARGETS:
        raw = pred.get(f"{t}_pred")
        if raw is None and nested:
            raw = nested.get(t)
        if raw is None:
            values[t] = None
        else:
            try:
                values[t] = float(raw)
            except (TypeError, ValueError):
                values[t] = None

    return str(station), _ensure_utc(fecha_target), int(horizon_h), values


def save_prediction(
    predictions_col: Collection,
    station: str,
    made_at: datetime,
    horizon_h: int,
    pm25: float,
    no2: float,
    o3: float,
    fecha_target: datetime | None = None,
) -> None:
    """Guarda una predicción en el historial (idempotente por estación × target × horizonte)."""
    made_at = _hour_floor(made_at)
    if fecha_target is None:
        fecha_target = made_at + timedelta(hours=int(horizon_h))
    else:
        fecha_target = _hour_floor(fecha_target)

    doc = {
        "station": station,
        "fecha_target": fecha_target,
        "horizon_h": int(horizon_h),
        "made_at": made_at,
        "pm25_pred": float(pm25) if pm25 is not None else None,
        "no2_pred": float(no2) if no2 is not None else None,
        "o3_pred": float(o3) if o3 is not None else None,
    }
    predictions_col.update_one(
        {"station": station, "fecha_target": fecha_target, "horizon_h": int(horizon_h)},
        {"$set": doc},
        upsert=True,
    )


def record_prediction_history(
    station: str,
    horizon_h: int,
    pm25: float,
    no2: float,
    o3: float,
    made_at: datetime | None = None,
    fecha_target: datetime | None = None,
    mongo_uri: str | None = None,
) -> bool:
    """Registra una predicción en Mongo. Devuelve False si Mongo no está configurado."""
    uri = (mongo_uri or os.environ.get("MONGO_URI") or "").strip()
    if not uri or MongoClient is None:
        return False
    cfg = TrackerConfig.from_env() if mongo_uri is None else TrackerConfig(mongo_uri=uri)
    client = MongoClient(cfg.mongo_uri)
    try:
        db = client[cfg.db_name]
        predictions_col = db[cfg.predictions_collection]
        accuracy_col = db[cfg.accuracy_collection]
        ensure_indexes(predictions_col, accuracy_col)
        save_prediction(
            predictions_col,
            station=station,
            made_at=made_at or datetime.now(timezone.utc),
            horizon_h=horizon_h,
            pm25=pm25,
            no2=no2,
            o3=o3,
            fecha_target=fecha_target,
        )
        return True
    finally:
        client.close()


def ensure_indexes(predictions_col: Collection, accuracy_col: Collection) -> None:
    predictions_col.create_index(
        [("station", ASCENDING), ("fecha_target", ASCENDING), ("horizon_h", ASCENDING)],
        unique=True,
        name="uniq_station_target_horizon",
    )
    predictions_col.create_index([("fecha_target", DESCENDING)], name="fecha_target_desc")
    accuracy_col.create_index(
        [("window_end", DESCENDING), ("horizon_h", ASCENDING), ("target", ASCENDING)],
        name="window_horizon_target",
    )


def _r2(y_true: np.ndarray, y_pred: np.ndarray) -> Optional[float]:
    if len(y_true) < 2:
        return None
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - y_true.mean()) ** 2))
    if ss_tot == 0:
        return None
    return 1.0 - ss_res / ss_tot


def collect_matched_pairs(
    predictions_col: Collection,
    realtime_col: Collection,
    horizons: Iterable[int],
    window_end: datetime,
    window_days: int = 7,
) -> list[dict]:
    """Pares predicción↔real en la ventana (una fila por estación × fecha_target × horizonte)."""
    window_end = _hour_floor(window_end)
    window_start = window_end - timedelta(days=window_days)
    pairs: list[dict] = []

    for horizon_h in horizons:
        preds_cursor = predictions_col.find(
            {
                "horizon_h": int(horizon_h),
                "fecha_target": {"$gte": window_start, "$lte": window_end},
            },
            projection={
                "station": 1,
                "estacion": 1,
                "fecha_target": 1,
                "made_at": 1,
                "generated_at": 1,
                "horizon_h": 1,
                "horizon_hours": 1,
                "pm25_pred": 1,
                "no2_pred": 1,
                "o3_pred": 1,
                "predictions": 1,
                "_id": 0,
            },
        )
        for pred in preds_cursor:
            try:
                station, fecha_target, horizon, values = _pred_fields(pred)
            except ValueError:
                continue
            real = find_realtime_for_target(realtime_col, station, fecha_target)
            if not real:
                continue
            made_raw = pred.get("made_at") or pred.get("generated_at")
            made_at = _ensure_utc(made_raw) if made_raw else None
            real_fecha = real.get("fecha")
            row: dict = {
                "station": station,
                "horizon_h": int(horizon),
                "made_at": made_at,
                "fecha_target": fecha_target,
                "real_fecha": _ensure_utc(real_fecha) if real_fecha else None,
            }
            has_any = False
            for t in TARGETS:
                pv, rv = values.get(t), real.get(t)
                if pv is None or rv is None:
                    row[f"{t}_pred"] = None
                    row[f"{t}_real"] = None
                    continue
                try:
                    row[f"{t}_pred"] = round(float(pv), 2)
                    row[f"{t}_real"] = round(float(rv), 2)
                    has_any = True
                except (TypeError, ValueError):
                    row[f"{t}_pred"] = None
                    row[f"{t}_real"] = None
            if has_any:
                pairs.append(row)

    return sort_pairs_chronological(pairs)


def _pair_horizon_h(p: dict) -> int:
    h = p.get("horizon_h")
    if h is None:
        h = p.get("horizon_hours")
    if h is None:
        return -1
    return int(h)


def _pair_made_at(p: dict) -> datetime:
    made = p.get("made_at")
    if made is not None:
        return _ensure_utc(made)
    ft = p.get("fecha_target")
    h = int(p.get("horizon_h") or 0)
    if ft is not None:
        return _ensure_utc(ft) - timedelta(hours=h)
    return datetime.min.replace(tzinfo=timezone.utc)


def sort_pairs_chronological(pairs: list[dict]) -> list[dict]:
    """Orden: predicción hecha (antiguo→nuevo), horizonte 0→24→48→72, estación."""

    def _key(p: dict) -> tuple:
        return (_pair_made_at(p), _pair_horizon_h(p), str(p.get("station") or ""))

    pairs.sort(key=_key)
    return pairs


def sort_pairs_recent_first(pairs: list[dict]) -> list[dict]:
    """Orden: predicción hecha (nuevo→antiguo), horizonte 0→24→48→72, estación."""

    def _key(p: dict) -> tuple:
        return (
            -_pair_made_at(p).timestamp(),
            _pair_horizon_h(p),
            str(p.get("station") or ""),
        )

    pairs.sort(key=_key)
    return pairs


def compute_window_metrics(
    predictions_col: Collection,
    realtime_col: Collection,
    horizons: Iterable[int],
    window_end: datetime,
    window_days: int = 7,
    pairs: list[dict] | None = None,
) -> list[dict]:
    window_end = _hour_floor(window_end)
    window_start = window_end - timedelta(days=window_days)
    if pairs is None:
        pairs = collect_matched_pairs(
            predictions_col, realtime_col, horizons, window_end, window_days
        )

    rows: list[dict] = []
    for horizon_h in horizons:
        actuals_by_target: dict[str, list[float]] = {t: [] for t in TARGETS}
        preds_by_target: dict[str, list[float]] = {t: [] for t in TARGETS}

        for pair in pairs:
            if pair["horizon_h"] != int(horizon_h):
                continue
            for t in TARGETS:
                pv = pair.get(f"{t}_pred")
                rv = pair.get(f"{t}_real")
                if pv is None or rv is None:
                    continue
                preds_by_target[t].append(float(pv))
                actuals_by_target[t].append(float(rv))

        for t in TARGETS:
            yp = np.array(preds_by_target[t], dtype=np.float64)
            yt = np.array(actuals_by_target[t], dtype=np.float64)
            if len(yp) < 5:
                rows.append(
                    {
                        "window_start": window_start,
                        "window_end": window_end,
                        "window_days": window_days,
                        "horizon_h": int(horizon_h),
                        "target": t,
                        "n": int(len(yp)),
                        "mae": None,
                        "rmse": None,
                        "r2": None,
                        "computed_at": datetime.now(timezone.utc),
                    }
                )
                continue
            mae = float(np.mean(np.abs(yt - yp)))
            rmse = float(np.sqrt(np.mean((yt - yp) ** 2)))
            r2 = _r2(yt, yp)
            rows.append(
                {
                    "window_start": window_start,
                    "window_end": window_end,
                    "window_days": window_days,
                    "horizon_h": int(horizon_h),
                    "target": t,
                    "n": int(len(yp)),
                    "mae": round(mae, 4),
                    "rmse": round(rmse, 4),
                    "r2": round(r2, 4) if r2 is not None else None,
                    "computed_at": datetime.now(timezone.utc),
                }
            )

    return rows


def write_metrics(accuracy_col: Collection, rows: list[dict]) -> int:
    if not rows:
        return 0
    ops = []
    for r in rows:
        key = {
            "window_end": r["window_end"],
            "horizon_h": r["horizon_h"],
            "target": r["target"],
            "window_days": r["window_days"],
        }
        ops.append(UpdateOne(key, {"$set": r}, upsert=True))
    res = accuracy_col.bulk_write(ops, ordered=False)
    return (res.upserted_count or 0) + (res.modified_count or 0)


def _fmt_ts(dt: datetime | None) -> str:
    if dt is None:
        return "--"
    return _ensure_utc(dt).strftime("%Y-%m-%d %H:%M UTC")


def _print_pair_rows(shown: list[dict], header: str) -> None:
    if header:
        print(header)
    for p in shown:
        print(
            f"\n{p['station']}  |  predicción hecha: {_fmt_ts(p.get('made_at'))}  "
            f"|  hora objetivo: {_fmt_ts(p.get('fecha_target'))}  "
            f"|  horizonte: {p['horizon_h']}h  |  real GVA: {_fmt_ts(p.get('real_fecha'))}"
        )
        for t, label in (("pm25", "PM2.5"), ("no2", "NO₂"), ("o3", "O₃")):
            pred_v = p.get(f"{t}_pred")
            real_v = p.get(f"{t}_real")
            if pred_v is None and real_v is None:
                continue
            pred_s = f"{pred_v:.2f}" if pred_v is not None else "  --"
            real_s = f"{real_v:.2f}" if real_v is not None else "  --"
            print(f"  {label:5}  predicho: {pred_s:>8}  |  real: {real_s:>8}")


def print_matched_pairs(pairs: list[dict], limit: int = 40) -> None:
    """Muestra predicho vs real (orden: made_at ↑, horizonte 0→72, estación)."""
    if not pairs:
        print("\n--- Pares predicción ↔ real: ninguno en la ventana ---")
        return
    ordered = sort_pairs_chronological(list(pairs))
    if limit > 0 and len(ordered) > limit:
        shown = ordered[:limit]
        hdr = (
            f"\n--- Pares predicción ↔ real (primeros {limit} de {len(ordered)}; "
            f"made_at ↑, horizonte 0→72; --pairs-limit 0 = todos) ---"
        )
    else:
        shown = ordered
        hdr = (
            f"\n--- Pares predicción ↔ real ({len(shown)}; made_at ↑, horizonte 0→72) ---"
        )
    _print_pair_rows(shown, hdr)


def select_recent_pairs_chronological(pairs: list[dict], limit: int) -> list[dict]:
    """N pares con made_at más reciente (suele ser casi todo h=0)."""
    ordered = sort_pairs_recent_first(list(pairs))
    return ordered[:limit]


def select_recent_pairs_balanced(
    pairs: list[dict],
    limit: int,
    horizons: Iterable[int] = DEFAULT_HORIZONS,
) -> list[dict]:
    """N pares mezclando horizontes: el más reciente de cada h, luego el siguiente, etc."""
    horizon_list = [int(h) for h in horizons]
    buckets: dict[int, list[dict]] = {h: [] for h in horizon_list}
    for p in sort_pairs_recent_first(list(pairs)):
        h = _pair_horizon_h(p)
        if h in buckets:
            buckets[h].append(p)

    shown: list[dict] = []
    while len(shown) < limit and any(buckets[h] for h in horizon_list):
        for h in horizon_list:
            if buckets[h] and len(shown) < limit:
                shown.append(buckets[h].pop(0))
    return shown


def filter_pairs_by_horizon(pairs: list[dict], horizon_h: int | None) -> list[dict]:
    if horizon_h is None:
        return pairs
    return [p for p in pairs if _pair_horizon_h(p) == int(horizon_h)]


def select_recent_pairs_by_batches(
    pairs: list[dict],
    num_batches: int,
    horizons: Iterable[int] = DEFAULT_HORIZONS,
) -> tuple[list[dict], list[datetime]]:
    """Últimas N tandas (made_at): en cada una, todos los horizontes 0→24→48→72 emparejados."""
    horizon_set = {int(h) for h in horizons}
    by_made: dict[datetime, list[dict]] = {}
    for p in pairs:
        if _pair_horizon_h(p) not in horizon_set:
            continue
        made = _pair_made_at(p)
        by_made.setdefault(made, []).append(p)

    batch_times = sorted(by_made.keys(), reverse=True)[:num_batches]
    shown: list[dict] = []
    for made in batch_times:
        shown.extend(sort_pairs_chronological(by_made[made]))
    return shown, batch_times


def print_matched_pairs_recent(
    pairs: list[dict],
    limit: int,
    *,
    mode: str = "batches",
    horizons: Iterable[int] = DEFAULT_HORIZONS,
) -> None:
    """Muestra pares recientes. batches=N tandas made_at con todos los horizontes cada una."""
    if not pairs:
        print("\n--- Pares predicción ↔ real: ninguno en la ventana ---")
        return
    if limit <= 0:
        print("ERROR: --show-pairs-recent requiere N > 0", file=sys.stderr)
        return

    horizon_list = list(horizons)

    if mode == "batches":
        shown, batch_times = select_recent_pairs_by_batches(pairs, limit, horizons=horizons)
        hdr = (
            f"\n--- Pares predicción ↔ real ({len(shown)} pares en {len(batch_times)} tandas; "
            f"made_at ↓; por tanda: horizonte 0→24→48→72, estación) ---"
        )
        print(hdr)
        by_made: dict[datetime, list[dict]] = {}
        for p in shown:
            by_made.setdefault(_pair_made_at(p), []).append(p)
        for made in batch_times:
            block = sort_pairs_chronological(by_made.get(made, []))
            if not block:
                continue
            horizons_present = sorted({int(p["horizon_h"]) for p in block})
            print(
                f"\n{'─' * 60}\n"
                f"Tanda (predicción hecha): {_fmt_ts(made)}  ·  "
                f"{len(block)} pares  ·  horizontes: {horizons_present}\n"
                f"{'─' * 60}"
            )
            _print_pair_rows(block, "")
        if not shown:
            print("(ningún par emparejado en esas tandas; prueba más tandas o más días de ventana)")
        return

    if mode == "chronological":
        shown = select_recent_pairs_chronological(pairs, limit)
        mode_note = "made_at ↓ fila a fila (suele llenarse solo con h=0)"
    else:
        shown = select_recent_pairs_balanced(pairs, limit, horizons=horizons)
        mode_note = "mezcla rotando horizontes"

    hdr = f"\n--- Pares predicción ↔ real ({len(shown)} de {len(pairs)}; {mode_note}) ---"
    _print_pair_rows(shown, hdr)


def export_pairs_csv(pairs: list[dict], path: str) -> None:
    import csv

    pairs = sort_pairs_chronological(list(pairs))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fields = [
        "station",
        "horizon_h",
        "made_at",
        "fecha_target",
        "real_fecha",
        "pm25_pred",
        "pm25_real",
        "no2_pred",
        "no2_real",
        "o3_pred",
        "o3_real",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for p in pairs:
            row = dict(p)
            for k in ("made_at", "fecha_target", "real_fecha"):
                if row.get(k) is not None:
                    row[k] = _ensure_utc(row[k]).isoformat()
            w.writerow(row)
    print(f"\n📄 CSV de pares guardado: {path} ({len(pairs)} filas)")


def cmd_update(
    cfg: TrackerConfig,
    window_days: int,
    dry_run: bool,
    show_pairs: bool = False,
    pairs_limit: int = 40,
    show_pairs_recent: int | None = None,
    recent_mode: str = "balanced",
    horizon_filter: int | None = None,
    export_csv: str | None = None,
) -> None:
    if MongoClient is None:
        print("ERROR: pymongo no instalado.", file=sys.stderr)
        raise SystemExit(1)

    client = MongoClient(cfg.mongo_uri)
    db = client[cfg.db_name]
    predictions_col = db[cfg.predictions_collection]
    realtime_col = db[cfg.realtime_collection]
    accuracy_col = db[cfg.accuracy_collection]

    ensure_indexes(predictions_col, accuracy_col)

    window_end = _hour_floor(datetime.now(timezone.utc))
    pairs = collect_matched_pairs(
        predictions_col, realtime_col, cfg.horizons, window_end, window_days
    )
    pairs = filter_pairs_by_horizon(pairs, horizon_filter)
    rows = compute_window_metrics(
        predictions_col,
        realtime_col,
        cfg.horizons,
        window_end,
        window_days,
        pairs=pairs,
    )

    print(
        f"\nVentana: {window_end - timedelta(days=window_days)} → {window_end} ({window_days}d)"
    )
    print(f"{'Horizonte':>10} {'Target':>8} {'n':>6} {'MAE':>8} {'RMSE':>8} {'R²':>8}")
    print("-" * 60)
    for r in rows:
        mae = f"{r['mae']:.2f}" if r["mae"] is not None else "  --"
        rmse = f"{r['rmse']:.2f}" if r["rmse"] is not None else "  --"
        r2 = f"{r['r2']:.3f}" if r["r2"] is not None else "  --"
        print(
            f"{r['horizon_h']:>9}h {r['target']:>8} {r['n']:>6} {mae:>8} {rmse:>8} {r2:>8}"
        )

    if show_pairs_recent is not None:
        print_matched_pairs_recent(
            pairs,
            limit=show_pairs_recent,
            mode=recent_mode,
            horizons=cfg.horizons,
        )
    elif show_pairs:
        print_matched_pairs(pairs, limit=pairs_limit)
    if export_csv:
        export_pairs_csv(pairs, export_csv)

    if dry_run:
        print("\n[dry-run] No se escriben métricas en Mongo.")
        client.close()
        return

    n = write_metrics(accuracy_col, rows)
    client.close()
    print(f"\n✅ Métricas escritas/actualizadas: {n}")


def cmd_backfill(cfg: TrackerConfig, since: datetime, window_days: int) -> None:
    if MongoClient is None:
        print("ERROR: pymongo no instalado.", file=sys.stderr)
        raise SystemExit(1)

    client = MongoClient(cfg.mongo_uri)
    db = client[cfg.db_name]
    predictions_col = db[cfg.predictions_collection]
    realtime_col = db[cfg.realtime_collection]
    accuracy_col = db[cfg.accuracy_collection]

    ensure_indexes(predictions_col, accuracy_col)

    now = _hour_floor(datetime.now(timezone.utc))
    cur = _ensure_utc(since).replace(hour=23, minute=0, second=0, microsecond=0)

    total = 0
    while cur <= now:
        rows = compute_window_metrics(
            predictions_col, realtime_col, cfg.horizons, cur, window_days
        )
        total += write_metrics(accuracy_col, rows)
        print(f"  {cur.date()}  →  filas: {len(rows)}")
        cur += timedelta(days=1)

    client.close()
    print(f"\n✅ Backfill completado: {total} métricas en Mongo.")
