"""Pydantic schemas for API requests and responses."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class HyperparamInfoSchema(BaseModel):
    """Schema for hyperparameter description."""

    name: str
    type: str
    default: Any | None = None
    description: str


class ModelClassSchema(BaseModel):
    """Schema for model class description."""

    key: str
    name: str
    description: str
    hyperparams: List[HyperparamInfoSchema]


class TrainModelRequest(BaseModel):
    """Request body for model training."""

    model_class: str = Field(
        ...,
        description="Key of model class, for example 'logreg' or 'rf'.",
    )
    hyperparams: Dict[str, Any] = Field(
        default_factory=dict,
        description="Dictionary of hyperparameters specific to the chosen model class.",
    )


class TrainModelResponse(BaseModel):
    """Response after training."""

    model_id: str
    status: str


class TrainedModelInfo(BaseModel):
    """Information about already trained model."""

    id: str
    model_class: str
    hyperparams: Dict[str, Any]
    status: str
    created_at: datetime
    updated_at: datetime


class PredictRequest(BaseModel):
    """Request body for prediction.

    Data should be a list of feature vectors. For the Iris dataset each vector
    must contain four floats.
    """

    data: List[List[float]]


class PredictResponse(BaseModel):
    """Prediction results."""

    model_id: str
    predictions: List[int]
    probabilities: Optional[List[List[float]]] = None
