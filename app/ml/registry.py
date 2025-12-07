"""Definitions of available ML model classes and factory to create estimators."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression


@dataclass
class HyperparamInfo:
    """Description of a single hyperparameter."""

    name: str
    type: str
    default: Any
    description: str


@dataclass
class ModelClassInfo:
    """Description of a model class available for training."""

    key: str
    name: str
    description: str
    hyperparams: List[HyperparamInfo]


MODEL_CLASSES: Dict[str, ModelClassInfo] = {
    "logreg": ModelClassInfo(
        key="logreg",
        name="Logistic regression",
        description="Logistic regression classifier on the Iris dataset.",
        hyperparams=[
            HyperparamInfo(
                name="C",
                type="float",
                default=1.0,
                description="Inverse of regularization strength.",
            ),
            HyperparamInfo(
                name="max_iter",
                type="int",
                default=100,
                description="Maximum number of iterations.",
            ),
        ],
    ),
    "rf": ModelClassInfo(
        key="rf",
        name="Random forest",
        description="Random forest classifier on the Iris dataset.",
        hyperparams=[
            HyperparamInfo(
                name="n_estimators",
                type="int",
                default=100,
                description="Number of trees in the forest.",
            ),
            HyperparamInfo(
                name="max_depth",
                type="Optional[int]",
                default=None,
                description="Maximum depth of the tree.",
            ),
        ],
    ),
}


def list_model_classes() -> List[ModelClassInfo]:
    """Return list of all available model classes."""
    return list(MODEL_CLASSES.values())


def get_model_class(key: str) -> ModelClassInfo:
    """Return model class info by key or raise KeyError."""
    try:
        return MODEL_CLASSES[key]
    except KeyError as exc:
        raise KeyError(f"Unknown model_class '{key}'.") from exc


def create_estimator(model_key: str, hyperparams: Dict[str, Any]) -> Any:
    """Create scikit-learn estimator instance for the requested model class."""
    if model_key == "logreg":
        allowed = {"C", "max_iter"}
        filtered = {k: v for k, v in hyperparams.items() if k in allowed}
        return LogisticRegression(**filtered)
    if model_key == "rf":
        allowed = {"n_estimators", "max_depth"}
        filtered = {k: v for k, v in hyperparams.items() if k in allowed}
        return RandomForestClassifier(**filtered)
    raise KeyError(f"Unknown model_class '{model_key}'.")
