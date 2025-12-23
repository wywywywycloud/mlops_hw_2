from __future__ import annotations

from pathlib import Path

from app.services.s3_storage import upload_model


def test_upload_model_uses_s3_client(s3_client_mock, tmp_path: Path) -> None:
    model_id = "abc-123"
    file_path = tmp_path / "model.joblib"
    file_path.write_bytes(b"dummy")

    upload_model(model_id, file_path)

    s3_client_mock.upload_file.assert_called_once()
    args, _ = s3_client_mock.upload_file.call_args

    assert args[0] == str(file_path)          # filename
    assert args[1] == "models"                # bucket из settings (в фикстуре)
    assert args[2] == f"models/{model_id}.joblib"  # key
