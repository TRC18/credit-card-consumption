"""Synthetic fixtures exercise the workflow without customer data."""
import numpy as np
import pandas as pd
import pytest

from src.data import FILES, load_customers
from src.model import score_customers, train_model


@pytest.fixture
def workbook_dir(tmp_path):
    rng = np.random.default_rng(17)
    n = 60
    ids = np.arange(n)
    target = rng.uniform(10, 500, n)
    target[-5:] = np.nan
    pd.DataFrame({"ID": ids, "cc_cons": target}).to_excel(tmp_path / FILES[0], index=False)
    pd.DataFrame({"ID": ids, "transactions": rng.integers(1, 30, n)}).to_excel(
        tmp_path / FILES[1], index=False)
    pd.DataFrame({"ID": ids, "account_type": ["A", "B"] * (n // 2),
                  "tenure": rng.integers(1, 20, n)}).to_excel(tmp_path / FILES[2], index=False)
    return tmp_path


def test_training_and_scoring(workbook_dir):
    customers = load_customers(workbook_dir)
    pipeline, metrics = train_model(customers, "linear")
    predictions = score_customers(pipeline, customers)
    assert metrics["train_rows"] + metrics["test_rows"] == 55
    assert all(np.isfinite(metrics[key]) for key in ("mae", "rmse", "r2"))
    assert list(predictions.columns) == ["ID", "cc_cons"]
    assert len(predictions) == 5
    assert np.isfinite(predictions["cc_cons"]).all()


def test_duplicate_ids_are_rejected(workbook_dir):
    path = workbook_dir / FILES[1]
    frame = pd.read_excel(path)
    pd.concat([frame, frame.iloc[[0]]]).to_excel(path, index=False)
    with pytest.raises(ValueError, match="duplicate IDs"):
        load_customers(workbook_dir)


def test_unknown_categories_are_supported(workbook_dir):
    customers = load_customers(workbook_dir)
    pipeline, _ = train_model(customers, "linear")
    customers.loc[customers["cc_cons"].isna(), "account_type"] = "NEW"
    assert len(score_customers(pipeline, customers)) == 5
