"""Feature-group ablation: which information does the failure model actually use?

The published model mixes two kinds of input. Some features describe the request
(application, screen size, instruction length and wording, how many text boxes the
OCR pass found). Others are produced by the matcher itself (its score, its margin
over the runner-up, the chosen candidate's OCR confidence, the candidate count and
the candidate's text length). A tree fitted on all of them cannot say which group
carries the signal, and the leading feature is a matcher output, so any claim that
"request metadata predicts failure" needs the groups separated.

This module fits the same learner on nested feature sets, with identical folds,
depth, leaf size and class weighting, and reports each arm. The comparison is
designed so that the only thing changing between arms is the feature set:

* ``score`` -- the matcher's own confidence alone.
* ``score+type`` -- adds the benchmark's target-type annotation.
* ``request`` -- request features only, with the score and every other matcher
  output removed.
* ``score+request`` -- the two groups together, without the type annotation.
* ``all`` -- the complete feature set, which is the model the paper reports.

Reading the arms in that order separates three questions that a single model
conflates: how much the score carries, how much the target type adds, and how
much the remaining request metadata adds once both are present.
"""

from __future__ import annotations

from typing import cast

import numpy as np
import pandas as pd
from sklearn.metrics import balanced_accuracy_score, roc_auc_score

from isdm.dm.cart import evaluate_cart, fit_and_predict, grouped_folds
from isdm.dm.features import CATEGORICAL_FEATURES, REQUEST_FEATURES
from isdm.frames import column

#: Features produced by the matcher, not known before it runs.
MATCHER_FEATURES = [
    "score",
    "score_margin",
    "candidate_conf",
    "n_candidates",
    "candidate_text_len",
    "candidate_n_words",
]

#: Matcher outputs other than the score itself. Separated because the score is the
#: leading feature, and a group that mixes the two cannot say which added what.
OTHER_MATCHER_FEATURES = [name for name in MATCHER_FEATURES if name != "score"]

#: Features that describe the request and are known before the matcher runs.
#: ``ui_type`` is deliberately absent: it is a benchmark annotation, so it is
#: neither a request property nor a matcher output.
REQUEST_ONLY_FEATURES = [name for name in REQUEST_FEATURES if name not in MATCHER_FEATURES]

#: The benchmark annotation that states whether a target is text or an icon.
TYPE_FEATURE = "ui_type"

#: Arm name -> (categorical columns, numeric columns).
#:
#: The ladder exists so that each step changes one group. ``type`` and ``score``
#: are single-column arms; ``score+type`` adds the annotation; ``score+type+request``
#: adds the request features and nothing else; ``score+type+matcher`` adds the
#: remaining matcher outputs and nothing else; ``all`` is what a practitioner fits.
FEATURE_ARMS: dict[str, tuple[list[str], list[str]]] = {
    "type": ([TYPE_FEATURE], []),
    "score": ([], ["score"]),
    "score+type": ([TYPE_FEATURE], ["score"]),
    "score+type+request": (
        [TYPE_FEATURE, "application", "group"],
        ["score", *REQUEST_ONLY_FEATURES],
    ),
    "score+type+matcher": ([TYPE_FEATURE], ["score", *OTHER_MATCHER_FEATURES]),
    "request": (["application", "group"], list(REQUEST_ONLY_FEATURES)),
    "score+request": (["application", "group"], ["score", *REQUEST_ONLY_FEATURES]),
    "all": (list(CATEGORICAL_FEATURES), list(REQUEST_FEATURES)),
}

METRIC_COLUMNS = ["accuracy", "balanced_accuracy", "f1_macro", "roc_auc"]

#: Confidence level, in percent, of every interval the analysis reports: the t
#: intervals on fold differences and the percentile bootstrap.
CI_LEVEL_PERCENT = 95

#: Percentiles that bound a two-sided bootstrap interval at that level, (2.5, 97.5).
#: Integer arithmetic on the level keeps both bounds exact.
CI_PERCENTILES = ((100 - CI_LEVEL_PERCENT) / 2, 100 - (100 - CI_LEVEL_PERCENT) / 2)

#: Two-sided critical value at CI_LEVEL_PERCENT for a t distribution with 4 degrees
#: of freedom, which is what five folds give a paired difference. Typed rather than
#: computed so the reported intervals stay as published; a test checks it against the
#: t quantile for the level and the fold count.
T_CRITICAL_4DF = 2.776


def corrected_half_width(
    values, n_train: float, n_test: float, t_critical: float = T_CRITICAL_4DF
) -> float:
    """95% half-width for a cross-validated difference, Nadeau and Bengio corrected.

    A plain ``sd / sqrt(k)`` treats the k fold estimates as independent. They are
    not: every training set shares most of its rows with every other, so the
    variance of the mean difference is understated. Nadeau and Bengio's correction
    adds the ratio of test to training size to the variance term, which for five
    folds of this corpus inflates the standard error by about a factor of 1.5.

    Args:
        values: per-fold differences.
        n_train: rows in one training fold; an average over folds may be fractional.
        n_test: rows in one test fold, likewise.
        t_critical: two-sided critical value; 2.776 for four degrees of freedom.

    Returns:
        The half-width of the corrected 95% interval.
    """
    array = np.asarray(values, dtype=float)
    sd = float(np.std(array, ddof=1))
    standard_error = sd * float(np.sqrt(1.0 / len(array) + n_test / n_train))
    return t_critical * standard_error


def scored_only(frame: pd.DataFrame) -> pd.DataFrame:
    """Return the requests the matcher scored, with failure redefined within them.

    The matcher rejects a request when no candidate reaches its acceptance
    threshold, so a ``not_found`` label is a deterministic function of the score:
    every rejected row in this corpus scores below 0.30 and every correct row
    scores above 0.43. Keeping those rows in the target lets a model recover
    them from the score by construction rather than by prediction.

    Dropping them leaves the question this paper actually wants answered: among
    requests the matcher was willing to answer, which ones did it place wrong?

    Args:
        frame: feature table from :func:`isdm.dm.features.model_frame`.

    Returns:
        The frame without ``not_found`` rows, with ``failure`` recomputed so that
        ``mislocalized`` is the positive class.
    """
    kept = frame.loc[column(frame, "label") != "not_found"].copy()
    kept["failure"] = (kept["label"] != "correct").astype(int)
    kept["correct"] = 1 - kept["failure"]
    return kept


def paired_differences(
    frame: pd.DataFrame,
    arm_a: str,
    arm_b: str,
    arms: dict[str, tuple[list[str], list[str]]] | None = None,
    max_depth: int = 4,
    min_samples_leaf: int = 5,
    n_splits: int = 5,
    seed: int = 42,
    class_weight: str | None = "balanced",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per-fold metric differences between two arms, and their summary.

    A difference between two arms is a paired quantity: both are scored on the
    same folds, so its spread is the spread of the per-fold differences, not the
    spread of either arm across folds. Comparing a difference to a marginal
    standard deviation overstates how noisy it is.

    Args:
        frame: feature table.
        arm_a: name of the arm subtracted from.
        arm_b: name of the arm subtracted.
        arms: arm definitions; defaults to :data:`FEATURE_ARMS`.
        max_depth: tree depth cap.
        min_samples_leaf: minimum rows per leaf.
        n_splits: number of grouped folds.
        seed: random seed.
        class_weight: class weighting, identical for both arms.

    Returns:
        ``(per_fold, summary)``. ``per_fold`` has one row per fold with the
        difference in each metric. ``summary`` has the mean, the standard
        deviation and a 95% interval half-width from a t distribution with
        ``n_splits - 1`` degrees of freedom; with five folds that interval is
        wide on purpose.
    """
    selected = arms if arms is not None else FEATURE_ARMS
    results = {}
    for name in (arm_a, arm_b):
        categorical, numeric = selected[name]
        results[name] = evaluate_cart(
            frame,
            categorical,
            numeric,
            max_depth=max_depth,
            min_samples_leaf=min_samples_leaf,
            n_splits=n_splits,
            seed=seed,
            class_weight=class_weight,
        )

    per_fold = pd.DataFrame({"fold": results[arm_a].fold_metrics["fold"]})
    for metric in METRIC_COLUMNS:
        per_fold[metric] = (
            results[arm_a].fold_metrics[metric].to_numpy()
            - results[arm_b].fold_metrics[metric].to_numpy()
        )

    rows = []
    for metric in METRIC_COLUMNS:
        values = column(per_fold, metric)
        mean = float(values.mean())
        # pandas annotates ``std`` for frames too (a Series of column results); a Series
        # has one axis, so the result is a scalar.
        sd = float(cast(float, values.std()))
        half = T_CRITICAL_4DF * sd / (len(values) ** 0.5)
        rows.append(
            {
                "metric": metric,
                "mean_difference": mean,
                "sd": sd,
                "ci95_low": mean - half,
                "ci95_high": mean + half,
            }
        )
    summary = pd.DataFrame(rows).set_index("metric")
    return per_fold, summary


def evaluate_feature_arms(
    frame: pd.DataFrame,
    arms: dict[str, tuple[list[str], list[str]]] | None = None,
    max_depth: int = 4,
    min_samples_leaf: int = 5,
    n_splits: int = 5,
    seed: int = 42,
    class_weight: str | None = "balanced",
) -> pd.DataFrame:
    """Fit one CART per feature arm and return their cross-validated metrics.

    Every arm uses the same grouped folds (same seed, same grouping column), the
    same depth and leaf size, and the same class weighting. Only the feature set
    differs, so a difference between rows is attributable to the features.

    Args:
        frame: feature table from :func:`isdm.dm.features.model_frame`.
        arms: mapping of arm name to ``(categorical, numeric)`` columns. Defaults
            to :data:`FEATURE_ARMS`.
        max_depth: tree depth cap, applied to every arm.
        min_samples_leaf: minimum rows per leaf, applied to every arm.
        n_splits: number of application-grouped folds.
        seed: random seed; the folds are identical for every arm.
        class_weight: ``"balanced"`` or ``None``, applied to every arm. Defaults
            to balanced so a row's accuracy cannot rise merely by predicting the
            majority class.

    Returns:
        One row per arm with ``arm``, the mean and standard deviation of each
        metric, and the number of rows used.
    """
    selected = arms if arms is not None else FEATURE_ARMS
    rows: list[dict[str, object]] = []
    for name, (categorical, numeric) in selected.items():
        result = evaluate_cart(
            frame,
            categorical,
            numeric,
            max_depth=max_depth,
            min_samples_leaf=min_samples_leaf,
            n_splits=n_splits,
            seed=seed,
            class_weight=class_weight,
        )
        row: dict[str, object] = {"arm": name, "n_rows": result.n_rows}
        for metric in METRIC_COLUMNS:
            row[f"{metric}_mean"] = float(result.summary.loc[metric, "mean"])
            row[f"{metric}_std"] = float(result.summary.loc[metric, "std"])
        rows.append(row)
    return pd.DataFrame(rows)


def arm_table(table: pd.DataFrame) -> pd.DataFrame:
    """Render the ablation as one compact table for a report.

    Args:
        table: output of :func:`evaluate_feature_arms`.

    Returns:
        A frame indexed by arm with one column per metric, each cell reading
        ``mean ± std`` so a reader can see the spread the mean is hiding.
    """
    out = pd.DataFrame(index=column(table, "arm"))
    for metric in METRIC_COLUMNS:
        out[metric] = [
            f"{mean:.3f} ± {std:.3f}"
            for mean, std in zip(table[f"{metric}_mean"], table[f"{metric}_std"], strict=True)
        ]
    return out


def leave_one_application_out(
    frame: pd.DataFrame,
    arm: str,
    arms: dict[str, tuple[list[str], list[str]]] | None = None,
    max_depth: int = 4,
    min_samples_leaf: int = 5,
    class_weight: str | None = "balanced",
    seed: int = 42,
) -> pd.DataFrame:
    """Out-of-fold predictions with one application held out at a time.

    With \nApplications{} applications this gives one prediction per row from a
    model that never saw that row's application, which is the same guarantee the
    grouped folds give and a finer-grained one.

    Args:
        frame: feature table.
        arm: arm name.
        arms: arm definitions; defaults to :data:`FEATURE_ARMS`.
        max_depth: tree depth cap.
        min_samples_leaf: minimum rows per leaf.
        class_weight: class weighting.
        seed: random seed.

    Returns:
        One row per input row with ``application``, ``y``, ``score`` and ``pred``.
    """
    selected = arms if arms is not None else FEATURE_ARMS
    categorical, numeric = selected[arm]
    data = frame.reset_index(drop=True)
    application = data["application"].astype(str).to_numpy()
    parts = []
    for app in sorted(set(application)):
        test_index = np.flatnonzero(application == app)
        train_index = np.flatnonzero(application != app)
        scores, predictions = fit_and_predict(
            data,
            categorical,
            numeric,
            train_index,
            test_index,
            max_depth=max_depth,
            min_samples_leaf=min_samples_leaf,
            class_weight=class_weight,
            seed=seed,
        )
        parts.append(
            pd.DataFrame(
                {
                    "application": app,
                    "y": data["failure"].to_numpy()[test_index],
                    "score": scores,
                    "pred": predictions,
                }
            )
        )
    return pd.concat(parts, ignore_index=True)


def _pooled_metrics(y, score, pred) -> tuple[float, float]:
    """Pooled AUC and balanced accuracy, or ``(nan, nan)`` for a single-class draw."""
    if len(np.unique(y)) < 2:
        return float("nan"), float("nan")
    return float(roc_auc_score(y, score)), float(balanced_accuracy_score(y, pred))


def out_of_fold_predictions(
    frame: pd.DataFrame,
    arm: str,
    arms: dict[str, tuple[list[str], list[str]]] | None = None,
    n_splits: int = 5,
    max_depth: int = 4,
    min_samples_leaf: int = 5,
    class_weight: str | None = "balanced",
    seed: int = 42,
) -> pd.DataFrame:
    """Five-fold out-of-fold predictions for one arm.

    Used to run the application-level bootstrap on the same fold structure the
    paper reports, so a difference between the two bootstrap designs can be
    attributed to the estimand rather than to the resampling.

    Args:
        frame: feature table.
        arm: arm name.
        arms: arm definitions; defaults to :data:`FEATURE_ARMS`.
        n_splits: grouped folds.
        max_depth: tree depth cap.
        min_samples_leaf: minimum rows per leaf.
        class_weight: class weighting.
        seed: random seed.

    Returns:
        One row per input row with ``application``, ``y``, ``score`` and ``pred``.
    """
    selected = arms if arms is not None else FEATURE_ARMS
    categorical, numeric = selected[arm]
    data = frame.reset_index(drop=True)
    folds = grouped_folds(data, "failure", "application", n_splits=n_splits, seed=seed)
    parts = []
    for train_index, test_index in folds:
        scores, predictions = fit_and_predict(
            data,
            categorical,
            numeric,
            train_index,
            test_index,
            max_depth=max_depth,
            min_samples_leaf=min_samples_leaf,
            class_weight=class_weight,
            seed=seed,
        )
        parts.append(
            pd.DataFrame(
                {
                    "application": data["application"].astype(str).to_numpy()[test_index],
                    "y": data["failure"].to_numpy()[test_index],
                    "score": scores,
                    "pred": predictions,
                }
            )
        )
    return pd.concat(parts, ignore_index=True)


def bootstrap_from_predictions(
    left: pd.DataFrame,
    right: pd.DataFrame,
    n_boot: int = 2000,
    seed: int = 0,
) -> pd.DataFrame:
    """Cluster bootstrap over applications for two aligned prediction frames.

    Args:
        left: predictions for arm A.
        right: predictions for arm B, same rows in the same order.
        n_boot: bootstrap draws.
        seed: random seed.

    Returns:
        One row per metric with the pooled mean difference and the percentile 95%
        interval.
    """
    application = left["application"].to_numpy()
    blocks = {app: np.flatnonzero(application == app) for app in set(application)}
    recorded = {}
    for metric, position in (("balanced_accuracy", 1), ("roc_auc", 0)):
        a = _pooled_metrics(
            left["y"].to_numpy(), left["score"].to_numpy(), left["pred"].to_numpy()
        )[position]
        b = _pooled_metrics(
            right["y"].to_numpy(), right["score"].to_numpy(), right["pred"].to_numpy()
        )[position]
        recorded[metric] = a - b

    rng = np.random.default_rng(seed)
    apps = np.array(sorted(blocks))
    draws = {"balanced_accuracy": [], "roc_auc": []}
    for _ in range(n_boot):
        pick = rng.choice(apps, size=len(apps), replace=True)
        rows = np.concatenate([blocks[app] for app in pick])
        y = left["y"].to_numpy()[rows]
        auc_a, bal_a = _pooled_metrics(
            y, left["score"].to_numpy()[rows], left["pred"].to_numpy()[rows]
        )
        auc_b, bal_b = _pooled_metrics(
            y, right["score"].to_numpy()[rows], right["pred"].to_numpy()[rows]
        )
        if np.isfinite(auc_a) and np.isfinite(auc_b):
            draws["roc_auc"].append(auc_a - auc_b)
            draws["balanced_accuracy"].append(bal_a - bal_b)

    rows = []
    for metric in ("balanced_accuracy", "roc_auc"):
        values = np.asarray(draws[metric], dtype=float)
        rows.append(
            {
                "metric": metric,
                "mean_difference": recorded[metric],
                "ci95_low": float(np.percentile(values, CI_PERCENTILES[0])),
                "ci95_high": float(np.percentile(values, CI_PERCENTILES[1])),
                "n_draws": int(len(values)),
            }
        )
    return pd.DataFrame(rows).set_index("metric")


def bootstrap_contrast(
    frame: pd.DataFrame,
    arm_a: str,
    arm_b: str,
    n_boot: int = 2000,
    seed: int = 0,
    **kwargs,
) -> pd.DataFrame:
    """Cluster bootstrap over applications on leave-one-application-out predictions.

    The rows of one application are not independent, so resampling rows would
    understate the interval exactly as the naive fold interval does. Resampling
    whole applications keeps the within-application dependence intact.

    Args:
        frame: feature table.
        arm_a: arm subtracted from.
        arm_b: arm subtracted.
        n_boot: bootstrap draws.
        seed: random seed for the resampling.
        **kwargs: forwarded to :func:`leave_one_application_out`.

    Returns:
        One row per metric with the pooled mean difference and the percentile 95%
        interval over the bootstrap draws.
    """
    left = leave_one_application_out(frame, arm_a, **kwargs)
    right = leave_one_application_out(frame, arm_b, **kwargs)
    return bootstrap_from_predictions(left, right, n_boot=n_boot, seed=seed)
