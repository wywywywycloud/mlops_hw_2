from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.services.dataset import load_training_data


def test_load_training_data_ok(tmp_path: Path) -> None:
    csv_path = tmp_path / "iris.csv"
    df = pd.DataFrame(
        {
            "sepal_length": [5.1, 4.9],
            "sepal_width": [3.5, 3.0],
            "petal_length": [1.4, 1.4],
            "petal_width": [0.2, 0.2],
            "target": [0, 0],
        }
    )
    df.to_csv(csv_path, index=False)

    X, y = load_training_data(csv_path)

    assert X.shape == (2, 4)
    assert y.shape == (2,)
    assert int(y[0]) == 0
