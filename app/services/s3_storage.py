"""Helpers for storing model files in Minio S3 (Simple Storage Service) backend."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import boto3
from botocore.client import Config

from app.core.config import settings

logger = logging.getLogger(__name__)


def _get_client() -> Optional["boto3.client"]:
    """Create S3 client for Minio or return None if configuration is incomplete."""
    if (
        settings.minio_endpoint is None
        or settings.minio_access_key is None
        or settings.minio_secret_key is None
        or settings.minio_bucket is None
    ):
        return None

    session = boto3.session.Session()
    client = session.client(
        "s3",
        endpoint_url=settings.minio_endpoint,
        aws_access_key_id=settings.minio_access_key,
        aws_secret_access_key=settings.minio_secret_key,
        config=Config(signature_version="s3v4"),
        region_name="us-east-1",
        use_ssl=settings.minio_secure,
    )
    return client


def upload_model(model_id: str, path: Path) -> None:
    """Upload model file to Minio S3 bucket."""
    client = _get_client()
    if client is None:
        return
    key = f"models/{model_id}.joblib"
    try:
        client.upload_file(str(path), settings.minio_bucket, key)
        logger.info(
            "Uploaded model_id=%s to bucket=%s key=%s",
            model_id,
            settings.minio_bucket,
            key,
        )
    except Exception:
        logger.exception("Failed to upload model_id=%s to S3", model_id)


def delete_model(model_id: str) -> None:
    """Delete model file from Minio S3 bucket."""
    client = _get_client()
    if client is None:
        return
    key = f"models/{model_id}.joblib"
    try:
        client.delete_object(Bucket=settings.minio_bucket, Key=key)
        logger.info(
            "Deleted model_id=%s from S3 bucket=%s key=%s",
            model_id,
            settings.minio_bucket,
            key,
        )
    except Exception:
        logger.exception("Failed to delete model_id=%s from S3", model_id)
