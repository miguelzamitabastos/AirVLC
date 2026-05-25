#!/usr/bin/env python3
"""
Backfill Mongo → Elasticsearch para el dashboard Forecast vs Real (v2).

- ``aire_realtime`` → documentos ``actual`` (pm25_actual, no2_actual, o3_actual)
- ``predictions_history`` → documentos ``forecast`` (pm25_pred, no2_pred, o3_pred)

Ejemplos:
  python -m src.scripts.backfill_es_actuals --since 2026-05-14 --all
  python -m src.scripts.backfill_es_actuals --since 2026-05-14 --forecasts
  python -m src.scripts.backfill_es_actuals --since 2026-05-14 --actuals
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime, timezone

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT_DIR)

try:
    from dotenv import load_dotenv

    load_dotenv(os.path.join(ROOT_DIR, ".env"))
except Exception:
    pass

from src.api.es_indexer import ESIndexer
from src.api.predictions_es_sync import (
    V2_STATIONS_DEFAULT,
    backfill_actuals_range,
    backfill_forecasts_from_history,
)


def _parse_date(s: str) -> datetime:
    if len(s) == 10:
        return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Backfill actuals y/o forecasts desde Mongo hacia airvlc-predictions-v2"
    )
    parser.add_argument("--since", required=True, help="Fecha inicio (YYYY-MM-DD o ISO)")
    parser.add_argument("--until", default=None, help="Fecha fin (default: ahora UTC)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--actuals", action="store_true", help="Solo aire_realtime → actual")
    mode.add_argument("--forecasts", action="store_true", help="Solo predictions_history → forecast")
    mode.add_argument("--all", action="store_true", help="Actuals + forecasts (por defecto)")
    args = parser.parse_args()

    do_actuals = args.actuals or args.all or (not args.actuals and not args.forecasts)
    do_forecasts = args.forecasts or args.all or (not args.actuals and not args.forecasts)

    since = _parse_date(args.since)
    until = _parse_date(args.until) if args.until else None

    es = ESIndexer(index_name="airvlc-predictions-v2")
    if not es.is_connected:
        print("❌ Elasticsearch no accesible. ¿docker compose up -d elasticsearch?")
        print(f"   ES_HOST={os.getenv('ES_HOST', 'http://localhost:9200')}")
        return 2

    print(f"📤 Backfill → {es.index_name}")
    print(f"   desde {since.date()} hasta {until.date() if until else 'ahora'}")

    exit_code = 0

    if do_actuals:
        print("\n--- Actuals (aire_realtime) ---")
        result = backfill_actuals_range(
            es, since=since, until=until, stations=V2_STATIONS_DEFAULT
        )
        print(f"✅ Actuals indexados: {result.get('indexed', 0)}  omitidos: {result.get('skipped', 0)}")
        if result.get("error"):
            print(f"❌ {result['error']}")
            exit_code = 3

    if do_forecasts:
        print("\n--- Forecasts (predictions_history) ---")
        result = backfill_forecasts_from_history(
            es, since=since, until=until, stations=V2_STATIONS_DEFAULT
        )
        print(
            f"✅ Forecasts indexados: {result.get('indexed', 0)}  "
            f"omitidos: {result.get('skipped', 0)}  "
            f"colección: {result.get('collection', 'predictions_history')}"
        )
        if result.get("error"):
            print(f"❌ {result['error']}")
            exit_code = 3

    print(
        "\nℹ️  Para el ciclo horario actual (si aún no lo hiciste):\n"
        "   python -m src.scripts.predict_and_save"
    )
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
