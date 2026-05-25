"""
CLI del prediction tracker (ventana móvil MAE / RMSE / R² en Mongo).

  python -m src.scripts.prediction_tracker --dry-run --window-days 7
  python -m src.scripts.prediction_tracker --update --window-days 7
  python -m src.scripts.prediction_tracker --backfill --since 2026-04-01
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT_DIR)

try:
    from dotenv import load_dotenv

    load_dotenv(os.path.join(ROOT_DIR, ".env"))
except Exception:
    pass

from src.ml.prediction_tracker import TrackerConfig, cmd_backfill, cmd_update


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Tracker de fiabilidad del modelo AirVLC sobre predicciones reales."
    )
    p.add_argument(
        "--window-days",
        type=int,
        default=7,
        help="Ancho de la ventana móvil en días (default: 7)",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Calcula e imprime, no escribe en Mongo",
    )
    p.add_argument(
        "--update",
        action="store_true",
        help="Calcula métricas para la ventana actual y las escribe",
    )
    p.add_argument(
        "--backfill",
        action="store_true",
        help="Recalcula ventanas día a día desde --since hasta hoy",
    )
    p.add_argument(
        "--since",
        type=str,
        default=None,
        help="Fecha ISO de inicio para --backfill (ej: 2026-04-01)",
    )
    p.add_argument(
        "--show-pairs",
        action="store_true",
        help="Lista predicho vs real por estación/horizonte (tras la tabla de métricas)",
    )
    p.add_argument(
        "--pairs-limit",
        type=int,
        default=40,
        help="Máximo de pares en consola con --show-pairs (0 = todos; default: 40, desde el más antiguo)",
    )
    p.add_argument(
        "--show-pairs-recent",
        type=int,
        metavar="N",
        default=None,
        help="Últimas N tandas de predicción (made_at): en cada una, todos los horizontes 0/24/48/72",
    )
    p.add_argument(
        "--recent-mode",
        choices=("batches", "balanced", "chronological"),
        default="batches",
        help="batches=N horas de predicción con todos los horizontes (default); balanced/chronological=alternativas",
    )
    p.add_argument(
        "--horizon",
        type=int,
        choices=(0, 24, 48, 72),
        default=None,
        help="Filtra pares y métricas a un solo horizonte (ej. 24)",
    )
    p.add_argument(
        "--export-csv",
        nargs="?",
        const="AUTO",
        default=None,
        help="Exporta todos los pares a CSV (sin valor: data/logs/tracker_pairs.csv)",
    )
    return p


def main() -> int:
    args = build_parser().parse_args()
    cfg = TrackerConfig.from_env()

    if args.backfill:
        if not args.since:
            print("ERROR: --backfill requiere --since YYYY-MM-DD", file=sys.stderr)
            return 1
        since = datetime.fromisoformat(args.since)
        cmd_backfill(cfg, since, args.window_days)
        return 0

    export_path = None
    if args.export_csv:
        if args.export_csv == "AUTO":
            export_path = os.path.join(ROOT_DIR, "data", "logs", "tracker_pairs.csv")
        else:
            export_path = args.export_csv

    if args.show_pairs and args.show_pairs_recent is not None:
        print(
            "AVISO: --show-pairs-recent tiene prioridad; se ignora --show-pairs.",
            file=sys.stderr,
        )

    cmd_update(
        cfg,
        args.window_days,
        dry_run=args.dry_run or not args.update,
        show_pairs=args.show_pairs,
        pairs_limit=max(0, int(args.pairs_limit)),
        show_pairs_recent=args.show_pairs_recent,
        recent_mode=args.recent_mode,
        horizon_filter=args.horizon,
        export_csv=export_path,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
