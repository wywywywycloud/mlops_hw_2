"""Helpers for loading training datasets from local files.

Dataset is versioned with DVC (Data Version Control) and stored in Minio S3 (Simple Storage Service).
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Tuple

import pandas as pd

logger = logging.getLogger(__name__)

DEFAULT_DATA_PATH = Path("data") / "iris.csv"


def load_training_data(path: Path | None = None) -> Tuple:
    """Load training features and labels from CSV file.

    Parameters
    ----------
    path:
        Optional path to dataset file. If omitted, default path ``data/iris.csv`` is used.

    Returns
    -------
    X, y:
        Tuple of features matrix and target vector.
    """
    dataset_path = path or DEFAULT_DATA_PATH
    if not dataset_path.exists():
        message = (
            f"Training dataset file '{dataset_path}' is missing. "
            "Make sure you have run 'dvc pull' and Minio S3 storage is available."
        )
        logger.error(message)
        raise FileNotFoundError(message)

    df = pd.read_csv(dataset_path)
    if "target" not in df.columns:
        message = "Expected 'target' column in training dataset."
        logger.error(message)
        raise ValueError(message)

    X = df.drop(columns=["target"]).values
    y = df["target"].values
    return X, y
