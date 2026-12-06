"""Tests for the feature-group ablation.

The ablation is the paper's central experiment, so these tests pin the two
properties that make its rows comparable: every arm is fitted with the same
folds, depth, leaf size and class weighting, and an arm with no categorical
columns still fits.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from isdm.dm import ablation, inference
from isdm.dm.ablation import FEATURE_ARMS, evaluate_feature_arms


def _frame() -> pd.DataFrame:
    """Three applications, paired labels, and a score that tracks the label."""
    rng = np.random.default_rng(7)
    rows = []
    for app in ("alpha", "beta", "gamma"):
        for i in range(20):
            failure = int(i % 2 == 0)
            rows.append(
                {
                    "ui_type": "icon" if failure else "text",
                    "application": app,
                    "group": "one",
                    "score": float(0.9 - 0.8 * failure + rng.normal(0, 0.02)),
                    "score_margin": float(rng.random() * 0.1),
                    "candidate_conf": float(rng.uniform(80, 99)),
                    "n_candidates": int(rng.integers(1, 40)),
                    "candidate_text_len": int(rng.integers(2, 20)),
                    "candidate_n_words": int(rng.integers(1, 4)),
                    "screen_megapixels": 2.1,
                    "instruction_chars": int(rng.integers(5, 40)),
                    "instruction_words": int(rng.integers(1, 6)),
                    "mentions_position": 0,
                    "mentions_application": 0,
                    "ocr_boxes": int(rng.integers(10, 200)),
                    "failure": failure,
                }
            )
    return pd.DataFrame(rows)


def test_every_arm_is_fitted_and_finite() -> None:
    table = evaluate_feature_arms(_frame(), n_splits=3, min_samples_leaf=2)
    assert list(table["arm"]) == list(FEATURE_ARMS)
    for metric in ("accuracy", "balanced_accuracy", "f1_macro", "roc_auc"):
        values = table[f"{metric}_mean"]
        assert np.isfinite(values).all(), f"{metric} produced a non-finite mean"
        assert values.between(0, 1).all(), f"{metric} outside [0, 1]"
    assert np.all(table["n_rows"].to_numpy() == 60)


def test_score_only_arm_fits_without_categorical_columns() -> None:
    """The score arm has no categorical feature, which once raised at fit time."""
    table = evaluate_feature_arms(
        _frame(), arms={"score": ([], ["score"])}, n_splits=3, min_samples_leaf=2
    )
    assert len(table) == 1
    assert table.loc[0, "arm"] == "score"
    assert np.isfinite(table.loc[0, "roc_auc_mean"])


def test_arm_table_reports_mean_and_spread() -> None:
    from isdm.dm.ablation import arm_table

    table = arm_table(evaluate_feature_arms(_frame(), n_splits=3, min_samples_leaf=2))
    assert "±" in table.loc["score", "accuracy"]
    assert set(table.index) == set(FEATURE_ARMS)


def test_type_only_arm_fits_without_numeric_columns() -> None:
    """The type arm has a categorical column and no numeric one."""
    table = evaluate_feature_arms(
        _frame(), arms={"type": (["ui_type"], [])}, n_splits=3, min_samples_leaf=2
    )
    assert table.loc[0, "arm"] == "type"
    assert np.isfinite(table.loc[0, "balanced_accuracy_mean"])


def test_scored_only_drops_rejections_and_relabels() -> None:
    """A rejected request leaves the target, and failure is redefined without it."""
    from isdm.dm.ablation import scored_only

    frame = _frame()
    frame["label"] = np.where(frame["failure"] == 1, "mislocalized", "correct")
    frame.loc[frame.index[:10], "label"] = "not_found"

    kept = scored_only(frame)

    assert "not_found" not in set(kept["label"])
    assert len(kept) == len(frame) - 10
    assert set(kept["failure"].unique()) <= {0, 1}
    assert int(kept["failure"].to_numpy().sum()) == len(kept[kept["label"] == "mislocalized"])


def test_paired_differences_reports_per_fold_and_an_interval() -> None:
    from isdm.dm.ablation import paired_differences

    per_fold, summary = paired_differences(
        _frame(), "score", "type", n_splits=3, min_samples_leaf=2
    )
    assert len(per_fold) == 3
    assert list(summary.index) == ["accuracy", "balanced_accuracy", "f1_macro", "roc_auc"]
    for metric in summary.index:
        low = summary.loc[metric, "ci95_low"]
        high = summary.loc[metric, "ci95_high"]
        mean = summary.loc[metric, "mean_difference"]
        assert low <= mean <= high


def test_t_critical_value_is_the_one_for_the_reported_level_and_fold_count() -> None:
    """The t intervals use a typed critical value; it must be the two-sided quantile at
    the level the paper prints, on the degrees of freedom the folds give, or a changed
    level or fold count would print a caption the intervals do not match."""
    upper = 1 - (100 - ablation.CI_LEVEL_PERCENT) / 200
    exact = float(stats.t.ppf(upper, inference.N_SPLITS - 1))
    assert ablation.T_CRITICAL_4DF == round(exact, 3)


def _predictions(seed: int) -> pd.DataFrame:
    """Aligned predictions over five applications, both classes in every one."""
    rng = np.random.default_rng(seed)
    y = np.tile([0, 1], 25)
    score = np.clip(y * 0.4 + rng.uniform(0, 0.6, size=len(y)), 0, 1)
    return pd.DataFrame(
        {
            "application": np.repeat(list("abcde"), 10),
            "y": y,
            "score": score,
            "pred": (score > 0.5).astype(int),
        }
    )


def test_bootstrap_interval_takes_its_bounds_from_the_reported_percentiles(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The percentile bootstrap reads its bounds from CI_PERCENTILES: at the reported
    level the interval has width, and with both bounds at the median it collapses."""
    left, right = _predictions(1), _predictions(2)
    reported = ablation.bootstrap_from_predictions(left, right, n_boot=200)
    assert np.all(reported["ci95_low"].to_numpy() < reported["ci95_high"].to_numpy())

    monkeypatch.setattr(ablation, "CI_PERCENTILES", (50.0, 50.0))
    median = ablation.bootstrap_from_predictions(left, right, n_boot=200)
    assert np.array_equal(median["ci95_low"].to_numpy(), median["ci95_high"].to_numpy())
