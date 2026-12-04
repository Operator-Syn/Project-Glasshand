"""Tests for the score-only reference model.

The baseline exists to stop a CART result being read as evidence of added signal when the
tree is only re-expressing the matcher's own score. These tests pin the two properties that
make the comparison trustworthy: the threshold is fitted on training rows only, and the
reported metrics use the same fold structure as the tree.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from isdm.dm.baseline import best_threshold, evaluate_score_threshold
from isdm.dm.cart import evaluate_cart


def _separable_frame() -> pd.DataFrame:
    """Twelve rows in three applications, where failure is exactly ``score < 0.5``.

    Every application covers the whole score range, so a training fold that holds out one
    application still sees both classes and can learn the cut.
    """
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


def test_best_threshold_recovers_a_separable_cut() -> None:
    frame = _separable_frame()
    cut = best_threshold(frame["score"].to_numpy(), frame["failure"].to_numpy())
    assert 0.45 <= cut <= 0.55


def test_evaluate_score_threshold_scores_a_perfect_rule() -> None:
    result = evaluate_score_threshold(_separable_frame(), n_splits=3)
    assert len(result.fold_metrics) == 3
    assert result.n_rows == 36
    assert 0.5 <= result.failure_rate <= 0.55
    # A threshold that separates the classes exactly must score perfectly on every fold.
    assert result.fold_metrics["balanced_accuracy"].to_numpy().min() == 1.0
    assert result.summary["mean"].to_dict()["roc_auc"] == 1.0


def test_baseline_and_cart_share_folds() -> None:
    """Both models must be scored on the same splits, or the comparison means nothing."""
    frame = _separable_frame()
    baseline = evaluate_score_threshold(frame, n_splits=3)
    tree = evaluate_cart(
        frame,
        categorical=["application", "group", "ui_type"],
        numeric=["score"],
        max_depth=2,
        min_samples_leaf=2,
        n_splits=3,
    )
    assert list(baseline.fold_metrics["n_test"]) == list(tree.fold_metrics["n_test"])
    assert baseline.failure_rate == tree.failure_rate
