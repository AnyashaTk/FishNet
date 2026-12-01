"""Minimal API over the same prediction function."""

from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from fishnet.predict import load_model, predict

app = FastAPI(title="FishNet educational API")


class Point(BaseModel):
    ship: int
    record: int
    time: str
    latitude: float
    longitude: float
    course: float | None = None
    velocity: float | None = None


class PredictionRequest(BaseModel):
    points: list[Point] = Field(min_length=1, max_length=10000)
    threshold: float | None = Field(default=None, ge=0, le=1)


@app.get("/health")
def health():
    return {"model_exists": Path("artifacts/model.joblib").is_file()}


@app.post("/predict")
def predict_endpoint(request: PredictionRequest):
    try:
        bundle = load_model("artifacts/model.joblib")
    except FileNotFoundError as exc:
        raise HTTPException(503, "Train model first") from exc
    try:
        data = pd.DataFrame([point.model_dump() for point in request.points])
        return predict(data, bundle, request.threshold).to_dict(orient="records")
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
