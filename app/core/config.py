"""Application configuration.

Here we read environment variables and define simple settings object.
"""

from __future__ import annotations

import os
from pathlib import Path


class Settings:
    """Simple settings container.

    Attributes
    ----------
    api_key:
        Optional API key. If set, protected endpoints will require header ``X-API-Key``.
    models_dir:
        Directory where trained ML models are stored.
    minio_endpoint:
        URL of Minio S3 endpoint, for example ``http://minio:9000``.
    minio_access_key:
        Access key for Minio.
    minio_secret_key:
        Secret key for Minio.
    minio_bucket:
        Bucket name where models are stored.
    minio_secure:
        Flag that controls HTTPS usage when connecting to Minio.
    mlflow_tracking_uri:
        URI for MLFlow tracking server, for example ``http://mlflow:5000``.
    """

    def __init__(self) -> None:
        self.api_key: str | None = os.getenv("API_KEY")

        base_dir = Path(os.getenv("MODELS_DIR", "models_storage"))
        base_dir.mkdir(parents=True, exist_ok=True)
        self.models_dir: Path = base_dir

        self.minio_endpoint: str | None = os.getenv("MINIO_ENDPOINT")
        self.minio_access_key: str | None = os.getenv("MINIO_ACCESS_KEY")
        self.minio_secret_key: str | None = os.getenv("MINIO_SECRET_KEY")
        self.minio_bucket: str | None = os.getenv("MINIO_BUCKET")
        self.minio_secure: bool = os.getenv("MINIO_SECURE", "0") == "1"

        self.mlflow_tracking_uri: str | None = os.getenv("MLFLOW_TRACKING_URI")


settings = Settings()
