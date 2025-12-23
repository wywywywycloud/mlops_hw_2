from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from app.core.config import settings


@pytest.fixture()
def s3_client_mock(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """
    Фикстура/мок S3: патчим _get_client(), чтобы не ходить в реальный Minio.
    Параллельно гарантируем, что settings.minio_bucket задан.
    """
    import app.services.s3_storage as s3_storage

    mock_client = MagicMock(name="s3_client")

    monkeypatch.setattr(settings, "minio_bucket", "models", raising=False)
    monkeypatch.setattr(s3_storage, "_get_client", lambda: mock_client)

    return mock_client
