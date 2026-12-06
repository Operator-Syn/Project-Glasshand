"""Score-only reference model for the CART failure analysis.

The CART models place most of their importance on ``score``, which is the matcher's own
confidence. A tree that only re-expresses ``score`` would add nothing to reading the score
itself, so any claim that the tree finds conditions *beyond* the matcher's confidence needs
a one-feature alternative fitted on the same folds. This module provides that alternative:
a single threshold on ``score``, chosen on each training fold, with the same grouped
validation the tree uses.

Two numbers are reported per fold, and they answer different questions:

* ``roc_auc`` ranks requests by the raw score. It needs no threshold, so it measures how
  much ordering information ``score`` carries on its own.
* ``accuracy``, ``balanced_accuracy`` and ``f1_macro`` score the thresholded decision, so
  they measure the best operating point reachable from that single feature.

Comparing the tree against both is what separates "the tree ranks better" from "the tree
chooses a better cut-off". Thresholds are fitted on training rows only; a threshold tuned on
the test fold would inflate every metric.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import cast

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    roc_auc_score,
)

from isdm.dm.cart import MacroF1, grouped_folds
from isdm.frames import column, numeric_column

# The cast restates f1_score's documented signature (see :class:`isdm.dm.cart.MacroF1`);
# it is the same function object.
_f1_score = cast(MacroF1, f1_score)

METRIC_COLUMNS = ["accuracy", "balanced_accuracy", "f1_macro", "roc_auc"]


@dataclass
class BaselineResult:
    """Everything a report needs from one score-threshold fit.

    The field names mirror :class:`isdm.dm.cart.CartResult` so one summary table can hold a
    tree and its baseline without special-casing either.
    """

    fold_metrics: pd.DataFrame
    summary: pd.DataFrame
    n_rows: int
    failure_rate: float


def best_threshold(scores: np.ndarray, y: np.ndarray) -> float:
    """Return the score cut that maximises balanced accuracy on one training fold.

    The rule under test is "predict failure when ``score <= t``". Balanced accuracy is the
    selection criterion rather than plain accuracy because failure is the majority class in
    this corpus: maximising accuracy would push every threshold to "predict failure always"
    and the comparison would be with the base rate instead of with the tree.

    Args:
        scores: matcher scores for the training rows.
        y: binary failure labels for the training rows.

    Returns:
        The best score cut. When the fold cannot discriminate — one class only, or fewer
        than two distinct scores — the median score is returned so the caller still gets a
        defined rule.
    """
    candidates = np.unique(scores)
    if len(candidates) < 2 or len(np.unique(y)) < 2:
        return float(np.median(scores)) if len(scores) else 0.5

    best_cut = float(candidates[0])
    best_balanced = -np.inf
    for cut in candidates:
        predicted = (scores <= cut).astype(int)
        balanced = balanced_accuracy_score(y, predicted)
        if balanced > best_balanced:
            best_cut, best_balanced = float(cut), float(balanced)
    return best_cut


def evaluate_score_threshold(
    frame: pd.DataFrame,
    target: str = "failure",
    group_col: str = "application",
    score_col: str = "score",
    n_splits: int = 5,
    seed: int = 42,
) -> BaselineResult:
    """Cross-validate a one-feature score threshold with application-grouped folds.

    Args:
        frame: feature table from :func:`isdm.dm.features.model_frame`.
        target: binary target column, default ``failure``.
        group_col: grouping column for validation, default ``application``.
        score_col: the feature under test, default ``score``.
        n_splits: number of grouped folds.
        seed: random seed; the folds are built by
            :func:`isdm.dm.cart.grouped_folds`, so passing the same seed gives the same
            splits the CART models used.

    Returns:
        A :class:`BaselineResult` with per-fold metrics and their mean and standard
        deviation. ``roc_auc`` is the AUC of the raw score as a ranker, not of the
        thresholded prediction.
    """
    data = frame.dropna(subset=[target, group_col, score_col]).copy()
    scores = numeric_column(data, score_col, errors="coerce").to_numpy(dtype=float)
    y = column(data, target).astype(int).to_numpy()
    folds = grouped_folds(data, target, group_col, n_splits, seed)

    rows: list[dict[str, float | int]] = []
    for fold, (train_index, test_index) in enumerate(folds, start=1):
        cut = best_threshold(scores[train_index], y[train_index])
        predicted = (scores[test_index] <= cut).astype(int)
        y_test = y[test_index]

        # The score is continuous, so ranking is available even when a thresholded
        # prediction is not: negate it because a low score means failure.
        if len(np.unique(y_test)) > 1:
            auc = float(roc_auc_score(y_test, -scores[test_index]))
        else:
            auc = float("nan")

        matrix = confusion_matrix(y_test, predicted, labels=[0, 1])
        tn, fp, fn, tp = matrix.ravel()
        rows.append(
            {
                "fold": fold,
                "n_train": len(train_index),
                "n_test": len(test_index),
                "threshold": cut,
                "accuracy": float(accuracy_score(y_test, predicted)),
                "balanced_accuracy": float(balanced_accuracy_score(y_test, predicted)),
                "f1_macro": float(_f1_score(y_test, predicted, average="macro", zero_division=0)),
                "roc_auc": auc,
                "tn": int(tn),
                "fp": int(fp),
                "fn": int(fn),
                "tp": int(tp),
            }
        )

    fold_metrics = pd.DataFrame(rows)
    summary = fold_metrics[METRIC_COLUMNS].agg(["mean", "std"]).T

    return BaselineResult(
        fold_metrics=fold_metrics,
        summary=summary,
        n_rows=len(data),
        failure_rate=float(y.mean()),
    )
