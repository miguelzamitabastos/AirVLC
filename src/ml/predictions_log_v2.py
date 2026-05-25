from __future__ import annotations

import csv
import os
import shutil
from datetime import datetime
from typing import Dict, Optional

PREDICTIONS_LOG_HEADER = (
    "timestamp,station,horizon_hours,model,pm25,no2,o3,"
    "pm25_rmse,no2_rmse,o3_rmse,pm25_r2,no2_r2,o3_r2,"
    "forecast_method,climatology_used,"
    "pm25_clim,no2_clim,o3_clim,pm25_bias,no2_bias,o3_bias"
)

LEGACY_HEADER = (
    "timestamp,station,horizon_hours,model,pm25,no2,o3,"
    "pm25_rmse,no2_rmse,o3_rmse,pm25_r2,no2_r2,o3_r2"
)


def _project_root() -> str:
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def predictions_log_path() -> str:
    return os.path.join(_project_root(), "data", "logs", "predictions_log.csv")


def _migrate_log_file_if_needed(log_file: str) -> None:
    """Si el CSV tiene cabecera antigua, migra añadiendo columnas vacías en filas previas."""
    if not os.path.exists(log_file):
        return
    with open(log_file, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)
    if not rows:
        return
    header = rows[0]
    if "forecast_method" in header:
        return

    backup = log_file + ".bak"
    shutil.copy2(log_file, backup)

    new_rows = [PREDICTIONS_LOG_HEADER.split(",")]
    for row in rows[1:]:
        padded = row + [""] * (len(PREDICTIONS_LOG_HEADER.split(",")) - len(row))
        new_rows.append(padded[: len(PREDICTIONS_LOG_HEADER.split(","))])

    with open(log_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(new_rows)


def append_predictions_log_v2(
    real_station: str,
    horizon_hours: int,
    preds: Dict[str, float],
    *,
    model_name: str = "LSTM_Attention_Multi",
    model_metrics: Optional[dict] = None,
    forecast_method: Optional[str] = None,
    climatology: Optional[Dict[str, float]] = None,
    bias_applied: Optional[Dict[str, float]] = None,
) -> None:
    """Añade una fila al CSV de predicciones (crea o migra cabecera si hace falta)."""
    try:
        log_dir = os.path.join(_project_root(), "data", "logs")
        os.makedirs(log_dir, exist_ok=True)
        log_file = predictions_log_path()
        _migrate_log_file_if_needed(log_file)

        m = model_metrics or {}
        pm = m.get("pm25", {})
        n2 = m.get("no2", {})
        o3m = m.get("o3", {})

        clim_used = "1" if (
            forecast_method == "climatology_bias_corrected"
            or (climatology is not None and horizon_hours > 0)
        ) else "0"

        def _clim(pol: str) -> str:
            if not climatology or pol not in climatology:
                return ""
            return str(climatology[pol])

        def _bias(pol: str) -> str:
            if not bias_applied or pol not in bias_applied:
                return ""
            return str(bias_applied[pol])

        row = [
            datetime.now().isoformat(),
            real_station,
            str(int(horizon_hours)),
            model_name,
            str(preds["pm25"]),
            str(preds["no2"]),
            str(preds["o3"]),
            str(pm.get("rmse", "")),
            str(n2.get("rmse", "")),
            str(o3m.get("rmse", "")),
            str(pm.get("r2", "")),
            str(n2.get("r2", "")),
            str(o3m.get("r2", "")),
            forecast_method or "",
            clim_used,
            _clim("pm25"),
            _clim("no2"),
            _clim("o3"),
            _bias("pm25"),
            _bias("no2"),
            _bias("o3"),
        ]

        write_header = not os.path.exists(log_file) or os.path.getsize(log_file) == 0
        with open(log_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if write_header:
                writer.writerow(PREDICTIONS_LOG_HEADER.split(","))
            writer.writerow(row)
    except Exception as e:
        print(f"⚠️ Error guardando log de predicción: {e}")
