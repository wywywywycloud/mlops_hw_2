"""Simple Streamlit dashboard for interacting with the ML service."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import requests
import streamlit as st


def get_base_url() -> str:
    """Read base URL from user input."""
    return st.sidebar.text_input(
        "API base URL",
        value="http://localhost:8000",
        help="Base URL of FastAPI service.",
    ).rstrip("/")


def get_api_key() -> Optional[str]:
    """Read optional API key from sidebar."""
    key = st.sidebar.text_input(
        "API key (optional)",
        type="password",
        help="Value for X-API-Key header if your service requires authentication.",
    )
    return key or None


def build_headers(api_key: Optional[str]) -> Dict[str, str]:
    """Construct headers for outgoing HTTP requests."""
    headers: Dict[str, str] = {"Content-Type": "application/json"}
    if api_key:
        headers["X-API-Key"] = api_key
    return headers


def main() -> None:
    """Entry point for Streamlit dashboard."""
    st.title("ML model dashboard")
    base_url = get_base_url()
    api_key = get_api_key()
    headers = build_headers(api_key)

    st.header("Available model classes")
    try:
        resp = requests.get(f"{base_url}/model_classes", timeout=10)
        resp.raise_for_status()
        classes = resp.json()
        st.json(classes)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Failed to load model classes: {exc}")
        classes = []

    st.header("Train new model")
    class_keys = [c["key"] for c in classes] if classes else []
    selected_class = st.selectbox("Model class", options=class_keys)
    raw_hyperparams = st.text_area(
        "Hyperparameters as JSON",
        value="{}",
        help='Example: {"C": 0.5, "max_iter": 200}',
    )
    if st.button("Train model"):
        try:
            hyperparams = json.loads(raw_hyperparams) if raw_hyperparams.strip() else {}
        except json.JSONDecodeError as exc:
            st.error(f"Hyperparameters JSON is invalid: {exc}")
        else:
            payload = {"model_class": selected_class, "hyperparams": hyperparams}
            try:
                resp = requests.post(
                    f"{base_url}/models/train",
                    headers=headers,
                    data=json.dumps(payload),
                    timeout=30,
                )
                resp.raise_for_status()
                st.success(f"Training started: {resp.json()}")
            except Exception as exc:  # noqa: BLE001
                st.error(f"Failed to train model: {exc}")

    st.header("Trained models")
    try:
        resp = requests.get(f"{base_url}/models", headers=headers, timeout=10)
        resp.raise_for_status()
        models = resp.json()
        st.json(models)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Failed to load models: {exc}")
        models = []

    model_ids = [m["id"] for m in models] if models else []
    selected_model_id = st.selectbox("Model for prediction", options=model_ids)

    st.header("Prediction")
    default_features = "[[5.1, 3.5, 1.4, 0.2]]"
    raw_data = st.text_area(
        "Feature vectors as JSON",
        value=default_features,
        help="List of feature vectors, each with four floats.",
    )
    if st.button("Run prediction"):
        try:
            data = json.loads(raw_data)
        except json.JSONDecodeError as exc:
            st.error(f"Prediction data JSON is invalid: {exc}")
        else:
            payload = {"data": data}
            try:
                resp = requests.post(
                    f"{base_url}/models/{selected_model_id}/predict",
                    headers=headers,
                    data=json.dumps(payload),
                    timeout=10,
                )
                resp.raise_for_status()
                st.success("Prediction result:")
                st.json(resp.json())
            except Exception as exc:  # noqa: BLE001
                st.error(f"Failed to run prediction: {exc}")


if __name__ == "__main__":
    main()
