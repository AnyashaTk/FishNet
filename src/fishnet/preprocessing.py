"""Validate and order points without mixing trajectories."""

import numpy as np
import pandas as pd

KEYS = ["ship", "record"]
REQUIRED = KEYS + ["time", "latitude", "longitude", "course", "velocity"]
TARGET = "sure_tral"


def prepare_points(frame: pd.DataFrame) -> pd.DataFrame:
    """Return sorted points; coordinates remain in source units."""
    missing = set(REQUIRED) - set(frame.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    if frame.empty:
        raise ValueError("No observations")
    data = frame[REQUIRED + ([TARGET] if TARGET in frame else [])].copy()
    if data[KEYS].isna().any().any():
        raise ValueError("Missing trajectory identifier")
    if not data["time"].astype(str).str.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d").all():
        raise ValueError("time must be HH:MM:SS")
    data["seconds"] = pd.to_timedelta(data["time"]).dt.total_seconds()
    for col in ["latitude", "longitude", "course", "velocity"]:
        data[col] = pd.to_numeric(data[col], errors="coerce").replace([np.inf, -np.inf], np.nan)
    if data[["latitude", "longitude"]].isna().any().any():
        raise ValueError("Invalid coordinates")
    # 511 appears in the source; only angles in [0, 360) are used.
    data["course"] = data["course"].where(data["course"].between(0, 360, inclusive="left"))
    data["velocity"] = data["velocity"].where(data["velocity"] >= 0)
    if TARGET in data:
        data[TARGET] = pd.to_numeric(data[TARGET], errors="coerce")
        if not data[TARGET].isin([0, 1]).all():
            raise ValueError("sure_tral must contain only 0 and 1")
        if (data.groupby(KEYS)[TARGET].nunique() > 1).any():
            raise ValueError("Mixed labels within a trajectory; define a label policy first")
    return data.sort_values(KEYS + ["seconds"], kind="stable").reset_index(drop=True)
