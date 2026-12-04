"""Tests for the shared summary tables.

``model_summary`` is the table the paper quotes, so it must carry the base rate every
accuracy figure has to be read against. Without it a tree that predicts the majority class
looks like a model that learned something.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from isdm.dm.baseline import BaselineResult, evaluate_score_threshold
from isdm.dm.cart import CartResult, evaluate_cart
from isdm.dm.summary import model_summary


@dataclass
class _StubResult:
    """The surface ``model_summary`` needs: a summary frame and a failure rate."""

    summary: pd.DataFrame
    failure_rate: float


def _stub(means: dict[str, float], failure_rate: float) -> _StubResult:
    return _StubResult(pd.DataFrame({"mean": means, "std": 0.0}), failure_rate)


def _frame() -> pd.DataFrame:
    """Three applications, each covering the whole score range, failure exactly below 0.5."""
    rows = []
    for app in ("alpha", "beta", "gamma"):
        for score in np.linspace(0.0, 1.0, 12):
            rows.append(
                {
                    "ui_type": "text",
                    "application": app,
                    "group": "one",
                    "score": float(score),
                    "failure": int(score < 0.5),
                }
            )
    return pd.DataFrame(rows)


def test_model_summary_reports_the_base_rate_per_model() -> None:
    first = _stub(
        {"accuracy": 0.841, "balanced_accuracy": 0.663, "f1_macro": 0.668, "roc_auc": 0.878},
        0.811,
    )
    second = _stub(
        {"accuracy": 0.728, "balanced_accuracy": 0.743, "f1_macro": 0.707, "roc_auc": 0.827},
        0.701,
    )
    table = model_summary(("all targets", first), ("text only", second))

    assert list(table.columns) == ["all targets", "text only"]
    assert table.loc["base_failure_rate", "all targets"] == 0.811
    assert table.loc["base_failure_rate", "text only"] == 0.701
    assert table.loc["accuracy", "all targets"] == 0.841


def test_model_summary_accepts_real_cart_and_baseline_results() -> None:
    """Both result types must share enough surface to sit in one table."""
    frame = _frame()
    baseline = evaluate_score_threshold(frame, n_splits=3)
    tree = evaluate_cart(
        frame,
        categorical=["application", "group", "ui_type"],
        numeric=["score"],
        max_depth=2,
        min_samples_leaf=2,
        n_splits=3,
    )
    assert isinstance(baseline, BaselineResult)
    assert isinstance(tree, CartResult)

    table = model_summary(("tree", tree), ("score only", baseline))
    assert "base_failure_rate" in table.index
    # Same rows, same folds, so both columns must state the same base rate.
    assert table.loc["base_failure_rate"].nunique() == 1
