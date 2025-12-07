"""Script to materialize Iris dataset into CSV under data/ directory.

Dataset is versioned with DVC (Data Version Control) and stored in Minio S3 (Simple Storage Service).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.datasets import load_iris


def main() -> None:
    """Save Iris dataset to data/iris.csv with features and target column."""
    dataset = load_iris()
    X = dataset.data
    y = dataset.target
    columns = ["sepal_length", "sepal_width", "petal_length", "petal_width"]

    data_dir = Path("data")
    data_dir.mkdir(parents=True, exist_ok=True)
    csv_path = data_dir / "iris.csv"

    df = pd.DataFrame(X, columns=columns)
    df["target"] = y
    df.to_csv(csv_path, index=False)
    print(f"Saved Iris dataset to {csv_path}")


if __name__ == "__main__":
    main()
