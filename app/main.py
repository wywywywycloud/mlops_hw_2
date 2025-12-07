"""FastAPI application entry point."""

from __future__ import annotations

from datetime import datetime
from typing import List

from fastapi import Depends, FastAPI, HTTPException, status

from app.core.config import settings
from app.core.logging_config import configure_logging
from app.core.security import enforce_api_key
from app.schemas.models import (
    ModelClassSchema,
    PredictRequest,
    PredictResponse,
    TrainModelRequest,
    TrainModelResponse,
    TrainedModelInfo,
)
from app.services.model_service import ModelRegistry

configure_logging()

app = FastAPI(
    title="ML Model Service",
    description="Service for training and using simple ML models on the Iris dataset.",
    version="0.1.0",
)

registry = ModelRegistry(storage_dir=settings.models_dir)


@app.get("/health")
def health() -> dict:
    """Simple health check endpoint."""
    return {
        "status": "ok",
        "time_utc": datetime.utcnow().isoformat(),
        "models_in_memory": len(registry.list_models()),
    }


@app.get("/model_classes", response_model=List[ModelClassSchema])
def get_model_classes() -> List[ModelClassSchema]:
    """Return list of available model classes and their hyperparameters."""
    return [ModelClassSchema(**item) for item in registry.list_classes()]


@app.get("/models", response_model=List[TrainedModelInfo], dependencies=[Depends(enforce_api_key)])
def list_models() -> List[TrainedModelInfo]:
    """Return list of trained models."""
    return [
        TrainedModelInfo(
            id=m.id,
            model_class=m.model_class,
            hyperparams=m.hyperparams,
            status=m.status,
            created_at=m.created_at,
            updated_at=m.updated_at,
        )
        for m in registry.list_models()
    ]


@app.post(
    "/models/train",
    response_model=TrainModelResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(enforce_api_key)],
)
def train_model(req: TrainModelRequest) -> TrainModelResponse:
    """Train a new model."""
    try:
        trained = registry.train_model(req.model_class, req.hyperparams)
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    return TrainModelResponse(model_id=trained.id, status=trained.status)


@app.post(
    "/models/{model_id}/retrain",
    response_model=TrainModelResponse,
    dependencies=[Depends(enforce_api_key)],
)
def retrain_model(model_id: str, req: TrainModelRequest | None = None) -> TrainModelResponse:
    """Retrain existing model.

    If request body is omitted, previous hyperparameters are reused.
    """
    hyperparams = req.hyperparams if req is not None else None
    try:
        trained = registry.retrain_model(model_id, hyperparams)
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    return TrainModelResponse(model_id=trained.id, status=trained.status)


@app.delete(
    "/models/{model_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(enforce_api_key)],
)
def delete_model(model_id: str) -> None:
    """Delete trained model."""
    try:
        registry.delete_model(model_id)
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@app.post(
    "/models/{model_id}/predict",
    response_model=PredictResponse,
    dependencies=[Depends(enforce_api_key)],
)
def predict(model_id: str, req: PredictRequest) -> PredictResponse:
    """Get prediction from a trained model."""
    try:
        preds, probs = registry.predict(model_id, req.data)
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    return PredictResponse(model_id=model_id, predictions=preds, probabilities=probs)
