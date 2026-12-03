"""One feature row per complete (ship, record) trajectory."""

import numpy as np
import pandas as pd

from fishnet.preprocessing import KEYS, TARGET, prepare_points

FEATURES = [
    "n_points",
    "duration_s",
    "path_length",
    "displacement",
    "straightness",
    "step_mean",
    "step_std",
    "coord_rate_mean",
    "velocity_mean",
    "velocity_std",
    "velocity_observed",
    "turn_mean",
    "turn_std",
    "latitude_span",
    "longitude_span",
]


def extract_features(frame: pd.DataFrame) -> pd.DataFrame:
    data = prepare_points(frame)
    g = data.groupby(KEYS, sort=False)
    dy = g["latitude"].diff()
    dx = g["longitude"].diff()
    data["step"] = np.hypot(dx, dy)
    dt = g["seconds"].diff()
    data["coord_rate"] = data["step"] / dt.where(dt > 0)
    course_delta = g["course"].diff()
    data["turn"] = ((course_delta + 180) % 360 - 180).abs()
    g = data.groupby(KEYS, sort=False)
    result = g.agg(
        n_points=("seconds", "size"),
        t_min=("seconds", "min"),
        t_max=("seconds", "max"),
        path_length=("step", "sum"),
        step_mean=("step", "mean"),
        step_std=("step", "std"),
        coord_rate_mean=("coord_rate", "mean"),
        velocity_mean=("velocity", "mean"),
        velocity_std=("velocity", "std"),
        velocity_observed=("velocity", "count"),
        turn_mean=("turn", "mean"),
        turn_std=("turn", "std"),
        lat_first=("latitude", "first"),
        lat_last=("latitude", "last"),
        lon_first=("longitude", "first"),
        lon_last=("longitude", "last"),
        lat_min=("latitude", "min"),
        lat_max=("latitude", "max"),
        lon_min=("longitude", "min"),
        lon_max=("longitude", "max"),
    )
    result["duration_s"] = result["t_max"] - result["t_min"]
    result["displacement"] = np.hypot(
        result["lat_last"] - result["lat_first"], result["lon_last"] - result["lon_first"]
    )
    result["straightness"] = result["displacement"] / result["path_length"].where(
        result["path_length"] > 0
    )
    result["velocity_observed"] /= result["n_points"]
    result["latitude_span"] = result["lat_max"] - result["lat_min"]
    result["longitude_span"] = result["lon_max"] - result["lon_min"]
    result[FEATURES] = result[FEATURES].replace([np.inf, -np.inf], np.nan).fillna(0.0)
    if TARGET in data:
        result[TARGET] = g[TARGET].first().astype(int)
    return result[FEATURES + ([TARGET] if TARGET in data else [])].reset_index()
