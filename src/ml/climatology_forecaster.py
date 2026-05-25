from __future__ import annotations

import math
import os
import threading
from datetime import datetime, timezone
from typing import Dict, Optional, Tuple


POLLUTANTS = ("pm25", "no2", "o3")
MIN_SAMPLES_PER_BIN = 20      # umbral para considerar (est, mes, hora) fiable
DEFAULT_BIAS_DECAY_HOURS = 48  # tau del decay exponencial del sesgo
# Percentiles usados como rango "razonable" para clipear la predicción y evitar
# que un sesgo grande de una hora pico contamine una hora valle (o viceversa).
CLIP_PERCENTILES = (5, 95)


class ClimatologyForecaster:
    """Pronóstico por climatología empírica con corrección de sesgo persistente."""

    def __init__(self, dataset_path: Optional[str] = None):
        if dataset_path is None:
            root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
            dataset_path = os.path.join(
                root, "data", "processed", "master_dataset_colab_v2.csv"
            )
        self.dataset_path = dataset_path
        self._lock = threading.Lock()

        self._clim_by_month_hour: Dict[Tuple[str, str, int, int], float] = {}
        self._clim_by_hour: Dict[Tuple[str, str, int], float] = {}
        self._clim_global_month_hour: Dict[Tuple[str, int, int], float] = {}
        self._n_by_month_hour: Dict[Tuple[str, str, int, int], int] = {}
        # Percentil bajo/alto por (est, pol, mes, hora) — usado para clipear el resultado
        self._p_low_by_month_hour: Dict[Tuple[str, str, int, int], float] = {}
        self._p_high_by_month_hour: Dict[Tuple[str, str, int, int], float] = {}
        self._p_low_by_hour: Dict[Tuple[str, str, int], float] = {}
        self._p_high_by_hour: Dict[Tuple[str, str, int], float] = {}

        self._compute()

    def _compute(self) -> None:
        import pandas as pd

        if not os.path.exists(self.dataset_path):
            raise FileNotFoundError(
                f"ClimatologyForecaster: dataset no encontrado en {self.dataset_path}"
            )
        print(f"📊 ClimatologyForecaster: cargando {self.dataset_path}")
        df = pd.read_csv(
            self.dataset_path,
            usecols=["fecha", "station_name", "pm25", "no2", "o3", "hora_del_dia", "mes"],
        )
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
        df = df.dropna(subset=["fecha", "station_name"])
        for pol in POLLUTANTS:
            df[pol] = pd.to_numeric(df[pol], errors="coerce")
        df = df.dropna(subset=list(POLLUTANTS))

        # Aseguramos hora/mes como int (el CSV los trae como float)
        df["hora_del_dia"] = df["hora_del_dia"].astype(int)
        df["mes"] = df["mes"].astype(int)

        plow, phigh = CLIP_PERCENTILES
        for pol in POLLUTANTS:
            # 1) Climatología detallada (estación, mes, hora)
            g = df.groupby(["station_name", "mes", "hora_del_dia"])[pol]
            medians = g.median()
            counts = g.size()
            q_low = g.quantile(plow / 100.0)
            q_high = g.quantile(phigh / 100.0)
            for (st, mo, hr), val in medians.items():
                key = (str(st), pol, int(mo), int(hr))
                self._clim_by_month_hour[key] = float(val)
                self._n_by_month_hour[key] = int(counts.loc[(st, mo, hr)])
                self._p_low_by_month_hour[key] = float(q_low.loc[(st, mo, hr)])
                self._p_high_by_month_hour[key] = float(q_high.loc[(st, mo, hr)])

            # 2) Fallback: (estación, hora) — sin partición mensual
            g2 = df.groupby(["station_name", "hora_del_dia"])[pol]
            q_low2 = g2.quantile(plow / 100.0)
            q_high2 = g2.quantile(phigh / 100.0)
            for (st, hr), val in g2.median().items():
                key2 = (str(st), pol, int(hr))
                self._clim_by_hour[key2] = float(val)
                self._p_low_by_hour[key2] = float(q_low2.loc[(st, hr)])
                self._p_high_by_hour[key2] = float(q_high2.loc[(st, hr)])

            # 3) Fallback global: (mes, hora) — para casos extremos
            g3 = df.groupby(["mes", "hora_del_dia"])[pol]
            for (mo, hr), val in g3.median().items():
                self._clim_global_month_hour[(pol, int(mo), int(hr))] = float(val)

        stations = sorted(df["station_name"].unique())
        print(
            f"✅ Climatología v2 lista — {len(stations)} estaciones, "
            f"{len(self._clim_by_month_hour)} bins detallados, "
            f"rango temporal: {df['fecha'].min()} → {df['fecha'].max()}"
        )

    def _lookup(self, station: str, pollutant: str, month: int, hour: int) -> Tuple[float, str]:
        """Devuelve (valor, fuente) usando los 3 niveles de fallback."""
        key = (station, pollutant, int(month), int(hour))
        v = self._clim_by_month_hour.get(key)
        if v is not None and self._n_by_month_hour.get(key, 0) >= MIN_SAMPLES_PER_BIN:
            return float(v), "station_month_hour"

        v2 = self._clim_by_hour.get((station, pollutant, int(hour)))
        if v2 is not None:
            return float(v2), "station_hour"

        v3 = self._clim_global_month_hour.get((pollutant, int(month), int(hour)))
        if v3 is not None:
            return float(v3), "global_month_hour"

        return 0.0, "fallback_zero"

    def _lookup_range(
        self, station: str, pollutant: str, month: int, hour: int
    ) -> Tuple[Optional[float], Optional[float]]:
        """Devuelve (p_low, p_high) para clipear la predicción. Mismo orden de fallback."""
        key = (station, pollutant, int(month), int(hour))
        lo = self._p_low_by_month_hour.get(key)
        hi = self._p_high_by_month_hour.get(key)
        if (
            lo is not None
            and hi is not None
            and self._n_by_month_hour.get(key, 0) >= MIN_SAMPLES_PER_BIN
        ):
            return float(lo), float(hi)

        key2 = (station, pollutant, int(hour))
        lo2 = self._p_low_by_hour.get(key2)
        hi2 = self._p_high_by_hour.get(key2)
        if lo2 is not None and hi2 is not None:
            return float(lo2), float(hi2)
        return None, None

    def forecast(
        self,
        station: str,
        target_dt: datetime,
        current_observed: Optional[Dict[str, float]] = None,
        now_dt: Optional[datetime] = None,
        bias_decay_hours: float = DEFAULT_BIAS_DECAY_HOURS,
    ) -> Dict[str, Dict[str, object]]:
       
        if now_dt is None:
            now_dt = datetime.now(timezone.utc)
        if target_dt.tzinfo is None:
            target_dt = target_dt.replace(tzinfo=timezone.utc)
        if now_dt.tzinfo is None:
            now_dt = now_dt.replace(tzinfo=timezone.utc)

        horizon_hours = max(0.0, (target_dt - now_dt).total_seconds() / 3600.0)
        decay = math.exp(-horizon_hours / max(1.0, float(bias_decay_hours)))

        out: Dict[str, Dict[str, object]] = {}
        for pol in POLLUTANTS:
            clim_target, src_target = self._lookup(
                station, pol, target_dt.month, target_dt.hour
            )
            p_low, p_high = self._lookup_range(
                station, pol, target_dt.month, target_dt.hour
            )
            bias_applied = 0.0
            if current_observed and pol in current_observed and current_observed[pol] is not None:
                clim_now, _ = self._lookup(station, pol, now_dt.month, now_dt.hour)
                obs_now = float(current_observed[pol])
                bias_now = obs_now - clim_now
                bias_applied = bias_now * decay

            raw_value = clim_target + bias_applied
            # Clip al rango (P5, P95) observado para esa estación/mes/hora para
            # evitar que un sesgo grande de una hora pico domine una hora valle.
            if p_low is not None and p_high is not None:
                clipped = max(p_low, min(p_high, raw_value))
            else:
                clipped = raw_value
            value = max(0.0, clipped)

            out[pol] = {
                "value": round(float(value), 2),
                "climatology": round(float(clim_target), 2),
                "bias_applied": round(float(bias_applied), 2),
                "horizon_hours": round(horizon_hours, 2),
                "source": src_target,
                "p_low": round(float(p_low), 2) if p_low is not None else None,
                "p_high": round(float(p_high), 2) if p_high is not None else None,
            }
        return out

    def forecast_values(
        self,
        station: str,
        target_dt: datetime,
        current_observed: Optional[Dict[str, float]] = None,
        now_dt: Optional[datetime] = None,
        bias_decay_hours: float = DEFAULT_BIAS_DECAY_HOURS,
    ) -> Dict[str, float]:
        """Versión simplificada: devuelve sólo {pm25, no2, o3} sin metadata."""
        full = self.forecast(
            station=station,
            target_dt=target_dt,
            current_observed=current_observed,
            now_dt=now_dt,
            bias_decay_hours=bias_decay_hours,
        )
        return {pol: float(v["value"]) for pol, v in full.items()}

    def has_station(self, station: str) -> bool:
        """True si tenemos climatología por hora para esta estación."""
        for pol in POLLUTANTS:
            for hr in range(24):
                if (station, pol, hr) in self._clim_by_hour:
                    return True
        return False
