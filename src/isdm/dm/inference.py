"""Inference for the paper's contrasts, computed once for every consumer.

The paper's claims rest on a handful of measurements beyond the arm tables: paired
intervals under two designs, the threshold-anchored type gain, the refusal
mechanism, a rerun without the deterministic band, how the request arm spends its
splits, and the risk--coverage trade-off of the acceptance threshold.

Each is computed here and nowhere else. The grounding notebook displays
:func:`scored_inference`, ``scripts/summarize_grounding.py`` writes its markdown to
``runs/grounding/results_summary.md``, and ``scripts/export_paper_constants.py``
turns the same object into LaTeX macros. A number in the paper therefore has one
producer, and the notebook cell and the ``runs/`` file that carry it are the same
computation.

Interval conventions used throughout:

* An interval is ``(mean, low, high)``.
* *Naive* is a two-sided 95% t interval on the five fold differences, which treats
  the folds as independent and is too narrow.
* *Corrected* applies the Nadeau--Bengio variance correction, with the test/train
  ratio implied by k equal folds (one quarter for five).
* *LOAO* is a cluster bootstrap over applications on leave-one-application-out
  predictions; *OOF* is the same bootstrap on the five-fold out-of-fold predictions.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from isdm.dm import ablation, baseline, cart
from isdm.frames import column, numeric_column

#: The contrasts reported in the paired-difference table, arm A minus arm B.
PAIRS: list[tuple[str, str]] = [
    ("score+type", "score"),
    ("score+type+request", "score+type"),
    ("score+type+matcher", "score+type"),
    ("score+request", "score"),
]

#: The two metrics every contrast is reported on.
METRICS: tuple[str, str] = ("balanced_accuracy", "roc_auc")

#: The request contrast; the paper's bound is a statement about this one.
REQUEST_PAIR: tuple[str, str] = ("score+type+request", "score+type")

N_SPLITS = 5
MAX_DEPTH = 4
MIN_SAMPLES_LEAF = 5
N_BOOT = 2000
BOOT_SEED = 7
#: Seed of the grouped split. Every arm is scored with the ablation's default seed;
#: naming it here lets the fold composition be reported for the same split.
FOLD_SEED = 42

#: Equivalence margin, pre-stated and the same on AUC and balanced accuracy. The paper
#: compares intervals against it; every comparison it prints is computed from this value.
EQUIVALENCE_MARGIN = 0.02

Interval = tuple[float, float, float]


# ---------------------------------------------------------------------------
# Intervals
# ---------------------------------------------------------------------------


def naive_interval(values) -> Interval:
    """Two-sided 95% t interval on per-fold differences, folds taken as independent.

    Args:
        values: one difference per fold.

    Returns:
        ``(mean, low, high)``.
    """
    array = np.asarray(values, dtype=float)
    mean = float(array.mean())
    half = ablation.T_CRITICAL_4DF * float(array.std(ddof=1)) / float(np.sqrt(len(array)))
    return mean, mean - half, mean + half


def corrected_interval(values, n_rows: int, n_splits: int = N_SPLITS) -> Interval:
    """Nadeau--Bengio corrected 95% interval on per-fold differences.

    With k folds that partition ``n_rows``, a test fold averages ``n_rows / k`` rows
    and its training set the rest, so the test/train ratio the correction needs is
    ``1 / (k - 1)`` whatever the exact fold sizes.

    Args:
        values: one difference per fold.
        n_rows: rows the folds partition.
        n_splits: number of folds.

    Returns:
        ``(mean, low, high)``.
    """
    array = np.asarray(values, dtype=float)
    mean = float(array.mean())
    n_test = n_rows / n_splits
    n_train = n_rows - n_test
    half = ablation.corrected_half_width(array, n_train, n_test)
    return mean, mean - half, mean + half


def fold_size_ratio(n_splits: int = N_SPLITS) -> float:
    """Test/train size ratio of k equal folds, ``1 / (k - 1)``.

    This is the ratio :func:`corrected_interval` feeds the Nadeau--Bengio correction,
    so it is the one the paper quotes, not the ratio of a particular split.

    Args:
        n_splits: number of folds.

    Returns:
        The ratio of test-fold size to training-set size.
    """
    return 1 / (n_splits - 1)


def half_width(interval: Interval) -> float:
    """Half the length of an interval, ``(high - low) / 2``."""
    _, low, high = interval
    return (high - low) / 2


def wider_interval(first: Interval, second: Interval) -> Interval:
    """The wider of two intervals, the first on a tie.

    The paper bounds a claim by the wider of its two interval designs, so this is the
    interval a comparison against the margin is decided on.
    """
    return second if half_width(second) > half_width(first) else first


def margin_excess(interval: Interval, margin: float = EQUIVALENCE_MARGIN) -> tuple[float, float]:
    """How far each end of an interval lies beyond ``±margin``.

    Args:
        interval: ``(mean, low, high)``.
        margin: the equivalence margin.

    Returns:
        ``(below, above)``: how far ``low`` lies under ``-margin`` and how far ``high``
        lies over ``+margin``. Positive means that end is outside the margin; zero or
        negative means it is inside.
    """
    _, low, high = interval
    return -margin - low, high - margin


def inside_margin(interval: Interval, margin: float = EQUIVALENCE_MARGIN) -> bool:
    """Whether both ends of an interval lie within ``±margin``, ends included."""
    below, above = margin_excess(interval, margin)
    return below <= 0 and above <= 0


def _wider_by_metric(
    first: dict[str, Interval], second: dict[str, Interval]
) -> dict[str, Interval]:
    """The wider of two designs' intervals, metric by metric."""
    return {metric: wider_interval(first[metric], second[metric]) for metric in first}


def n_wider_inside_margin(
    first: dict[str, Interval],
    second: dict[str, Interval],
    margin: float = EQUIVALENCE_MARGIN,
) -> int:
    """Metrics on which the wider of two designs' intervals lies inside ``±margin``.

    The paper bounds a claim by the wider design, so equivalence holds on a metric
    only when that interval is inside; a narrower interval inside the margin does not
    count.

    Args:
        first: ``{metric: interval}`` from one design.
        second: ``{metric: interval}`` from the other, on the same metrics.
        margin: the equivalence margin.
    """
    wider = _wider_by_metric(first, second).values()
    return sum(inside_margin(interval, margin) for interval in wider)


def n_wider_above_margin(
    first: dict[str, Interval],
    second: dict[str, Interval],
    margin: float = EQUIVALENCE_MARGIN,
) -> int:
    """Metrics on which the wider interval's lower end lies above ``+margin``.

    Those are the metrics where an effect of at least margin size is shown, rather
    than only an effect above zero. Arguments as for :func:`n_wider_inside_margin`.
    """
    return sum(low > margin for _, low, _ in _wider_by_metric(first, second).values())


def paired_intervals(
    scored: pd.DataFrame, pairs: list[tuple[str, str]] = PAIRS
) -> dict[tuple[str, str], dict[str, dict[str, Interval]]]:
    """Naive and corrected intervals for every contrast and metric.

    Args:
        scored: the scored-target frame.
        pairs: contrasts to compute, arm A minus arm B.

    Returns:
        ``{pair: {metric: {"naive": Interval, "corrected": Interval}}}``.
    """
    out: dict[tuple[str, str], dict[str, dict[str, Interval]]] = {}
    for arm_a, arm_b in pairs:
        per_fold, _ = ablation.paired_differences(
            scored,
            arm_a,
            arm_b,
            max_depth=MAX_DEPTH,
            min_samples_leaf=MIN_SAMPLES_LEAF,
            n_splits=N_SPLITS,
        )
        out[(arm_a, arm_b)] = {
            metric: {
                "naive": naive_interval(per_fold[metric]),
                "corrected": corrected_interval(per_fold[metric], len(scored)),
            }
            for metric in METRICS
        }
    return out


def fold_applications(scored: pd.DataFrame, n_splits: int = N_SPLITS) -> list[tuple[int, int]]:
    """Applications on the training and test side of each fold every arm is scored on.

    Rebuilds the grouped split :func:`ablation.paired_differences` uses, rows with a
    missing target or application dropped first as :func:`cart.evaluate_cart` does.

    Returns:
        One ``(n_train_applications, n_test_applications)`` pair per fold.
    """
    data = scored.dropna(subset=["failure", "application"])
    application = column(data, "application").astype(str).to_numpy()
    folds = cart.grouped_folds(data, "failure", "application", n_splits, FOLD_SEED)
    return [(len(set(application[train])), len(set(application[test]))) for train, test in folds]


def _bootstrap_intervals(table: pd.DataFrame) -> dict[str, Interval]:
    """Turn a bootstrap result table into ``{metric: (mean, low, high)}``."""
    return {
        metric: (
            float(table.loc[metric, "mean_difference"]),
            float(table.loc[metric, "ci95_low"]),
            float(table.loc[metric, "ci95_high"]),
        )
        for metric in METRICS
    }


def loao_bootstrap(
    scored: pd.DataFrame, pairs: list[tuple[str, str]] = PAIRS
) -> dict[tuple[str, str], dict[str, Interval]]:
    """Cluster bootstrap over applications on leave-one-application-out predictions."""
    return {
        pair: _bootstrap_intervals(
            ablation.bootstrap_contrast(
                scored,
                *pair,
                n_boot=N_BOOT,
                seed=BOOT_SEED,
                max_depth=MAX_DEPTH,
                min_samples_leaf=MIN_SAMPLES_LEAF,
            )
        )
        for pair in pairs
    }


def oof_bootstrap(
    scored: pd.DataFrame, pairs: list[tuple[str, str]] = PAIRS
) -> dict[tuple[str, str], dict[str, Interval]]:
    """The same cluster bootstrap on five-fold out-of-fold predictions.

    Running both bootstraps on the same resampling scheme isolates what differs
    between the designs: the fitted models, not the pooling.
    """
    out = {}
    for arm_a, arm_b in pairs:
        left = ablation.out_of_fold_predictions(
            scored,
            arm_a,
            n_splits=N_SPLITS,
            max_depth=MAX_DEPTH,
            min_samples_leaf=MIN_SAMPLES_LEAF,
        )
        right = ablation.out_of_fold_predictions(
            scored,
            arm_b,
            n_splits=N_SPLITS,
            max_depth=MAX_DEPTH,
            min_samples_leaf=MIN_SAMPLES_LEAF,
        )
        out[(arm_a, arm_b)] = _bootstrap_intervals(
            ablation.bootstrap_from_predictions(left, right, n_boot=N_BOOT, seed=BOOT_SEED)
        )
    return out


def threshold_anchor(scored: pd.DataFrame) -> dict[str, dict[str, Interval]]:
    """The score+type tree against a one-cut threshold on the score, same folds.

    The depth-four score tree quantises the score, so a gain measured against it
    partly recovers what the tree lost. The threshold rule reads the score directly
    and is the harder anchor.

    Returns:
        ``{metric: {"naive": Interval, "corrected": Interval}}``.
    """
    tree = cart.evaluate_cart(
        scored,
        *ablation.FEATURE_ARMS["score+type"],
        max_depth=MAX_DEPTH,
        min_samples_leaf=MIN_SAMPLES_LEAF,
        n_splits=N_SPLITS,
    )
    rule = baseline.evaluate_score_threshold(scored, n_splits=N_SPLITS)
    tree_folds = tree.fold_metrics.set_index("fold")
    rule_folds = rule.fold_metrics.set_index("fold")
    out = {}
    for metric in METRICS:
        diff = (tree_folds[metric] - rule_folds[metric]).to_numpy()
        out[metric] = {
            "naive": naive_interval(diff),
            "corrected": corrected_interval(diff, len(scored)),
        }
    return out


# ---------------------------------------------------------------------------
# The refusal mechanism
# ---------------------------------------------------------------------------


def acceptance_threshold(records: pd.DataFrame) -> float:
    """The matcher's acceptance threshold, read from the run that made the labels.

    Raises:
        ValueError: if the records carry no threshold, or more than one, because a
            mixed run has no single refusal rule to describe.
    """
    if "min_score" not in records.columns:
        raise ValueError("records carry no 'min_score' column; cannot state the threshold")
    values = numeric_column(records, "min_score").dropna().unique()
    if len(values) != 1:
        raise ValueError(f"expected one acceptance threshold in the run, found {sorted(values)}")
    return float(values[0])


@dataclass
class RefusalSeparation:
    """How completely the score separates refused, answered and correct requests."""

    min_score: float
    n_refused: int
    refused_max: float
    answered_min: float
    answered_at_or_below_refused_max: int
    correct_min: float
    #: Answered failures scoring below every correct request.
    n_band: int
    #: Correct requests a threshold at ``correct_min`` would refuse; zero by construction.
    band_cost: int


def refusal_separation(frame: pd.DataFrame, min_score: float) -> RefusalSeparation:
    """Measure the gap the acceptance threshold leaves between outcome groups.

    Args:
        frame: the full-target frame, with ``label`` and ``score``.
        min_score: the matcher's acceptance threshold.

    Returns:
        A :class:`RefusalSeparation`.
    """
    score = numeric_column(frame, "score")
    label = column(frame, "label")
    refused = label == "not_found"
    correct = label == "correct"
    answered_failure = label == "mislocalized"
    refused_max = float(score[refused].max())
    correct_min = float(score[correct].min())
    return RefusalSeparation(
        min_score=min_score,
        n_refused=int(refused.sum()),
        refused_max=refused_max,
        answered_min=float(score[~refused].min()),
        answered_at_or_below_refused_max=int((score[~refused] <= refused_max).sum()),
        correct_min=correct_min,
        n_band=int((answered_failure & (score < correct_min)).sum()),
        band_cost=int((correct & (score < correct_min)).sum()),
    )


@dataclass
class BandRerun:
    """The request contrast repeated without the answered failures below ``correct_min``."""

    n_dropped: int
    n_rows: int
    #: ``{metric: {"naive": Interval, "corrected": Interval}}``, as in :func:`paired_intervals`.
    intervals: dict[str, dict[str, Interval]]


def band_rerun(scored: pd.DataFrame, correct_min: float) -> BandRerun:
    """Repeat the request contrast without the answered failures below ``correct_min``.

    Those rows are certain failures in this sample, so a contrast could be carried
    by them rather than by anything the features predict.

    Returns:
        A :class:`BandRerun`.
    """
    band = (numeric_column(scored, "score") < correct_min) & (column(scored, "failure") == 1)
    clean = scored.loc[~band].reset_index(drop=True)
    intervals = paired_intervals(clean, [REQUEST_PAIR])[REQUEST_PAIR]
    return BandRerun(n_dropped=int(band.sum()), n_rows=len(clean), intervals=intervals)


# ---------------------------------------------------------------------------
# Splits and rules
# ---------------------------------------------------------------------------


@dataclass
class SplitUsage:
    """Which columns one fitted arm splits on, and its rules as printed by sklearn."""

    arm: str
    split_features: list[str]
    request_splits: list[str]
    #: Splits under which every leaf predicts the same class, so the split refines
    #: the leaf proportions without changing any prediction.
    inert_splits: list[str]
    rules: str

    @property
    def inert_request_splits(self) -> list[str]:
        """Request splits that change no prediction."""
        return [name for name in self.inert_splits if _is_request_column(name)]


def _is_request_column(name: str) -> bool:
    """True for a request feature, including one-hot application and group columns."""
    return name in ablation.REQUEST_ONLY_FEATURES or name.startswith(("application_", "group_"))


def split_usage(scored: pd.DataFrame, arm: str = "score+type+request") -> SplitUsage:
    """Fit ``arm`` on the whole scored target and read its splits from the tree.

    The tree indexes the transformed matrix, so split indices are mapped through the
    pipeline's readable feature names rather than the input columns.
    """
    result = cart.evaluate_cart(
        scored,
        *ablation.FEATURE_ARMS[arm],
        max_depth=MAX_DEPTH,
        min_samples_leaf=MIN_SAMPLES_LEAF,
        n_splits=N_SPLITS,
    )
    tree = result.model.named_steps["tree"]
    used = [result.feature_names[index] for index in tree.tree_.feature if index >= 0]
    inert = [result.feature_names[tree.tree_.feature[node]] for node in inert_nodes(tree)]
    return SplitUsage(
        arm=arm,
        split_features=used,
        request_splits=[name for name in used if _is_request_column(name)],
        inert_splits=inert,
        rules=result.rules,
    )


def inert_nodes(tree) -> list[int]:
    """Internal nodes whose every descendant leaf predicts the same class.

    Walks the fitted tree once, bottom-up. For each node it records the set of
    classes its leaves predict (the arg-max of the stored class weights, which is
    what ``predict`` returns); an internal node whose set has one member makes no
    difference to any prediction.

    Args:
        tree: a fitted ``DecisionTreeClassifier``.

    Returns:
        Node indices of the inert internal nodes, in node order.
    """
    structure = tree.tree_
    classes: dict[int, set[int]] = {}

    def leaf_classes(node: int) -> set[int]:
        left, right = structure.children_left[node], structure.children_right[node]
        if left == right:  # a leaf: both children are the sentinel -1
            classes[node] = {int(np.argmax(structure.value[node]))}
        else:
            classes[node] = leaf_classes(left) | leaf_classes(right)
        return classes[node]

    leaf_classes(0)
    return [
        node
        for node in sorted(classes)
        if structure.children_left[node] != structure.children_right[node]
        and len(classes[node]) == 1
    ]


# ---------------------------------------------------------------------------
# Risk and coverage
# ---------------------------------------------------------------------------


def risk_coverage(frame: pd.DataFrame, min_score: float) -> pd.DataFrame:
    """Failure rate among answered requests as the acceptance threshold rises.

    For each candidate threshold t at or above the matcher's own, a request is
    answered when its score is at least t. Coverage is the answered share of all
    requests; risk is the failure rate among the answered ones.

    Args:
        frame: requests with ``score`` and ``failure``.
        min_score: the matcher's threshold, where the curve starts.

    Returns:
        One row per threshold: ``threshold``, ``coverage``, ``risk``,
        ``n_answered`` and ``n_correct``.
    """
    score = numeric_column(frame, "score").to_numpy(dtype=float)
    failure = column(frame, "failure").astype(int).to_numpy()
    thresholds = np.unique(np.concatenate([[min_score], score[score >= min_score]]))
    rows = []
    for threshold in thresholds:
        answered = score >= threshold
        n_answered = int(answered.sum())
        if n_answered == 0:
            continue
        rows.append(
            {
                "threshold": float(threshold),
                "coverage": n_answered / len(frame),
                "risk": float(failure[answered].mean()),
                "n_answered": n_answered,
                "n_correct": int((answered & (failure == 0)).sum()),
            }
        )
    return pd.DataFrame(rows)


@dataclass
class OperatingPoint:
    """One row of a risk--coverage curve."""

    threshold: float
    coverage: float
    risk: float
    n_answered: int
    n_correct: int


def operating_point(curve: pd.DataFrame, threshold: float) -> OperatingPoint:
    """The curve row at the lowest threshold at or above ``threshold``.

    Raises:
        IndexError: if every threshold on the curve lies below ``threshold``.
    """
    row = int(np.flatnonzero(column(curve, "threshold").to_numpy(dtype=float) >= threshold)[0])

    def value(name: str) -> float:
        return float(column(curve, name).to_numpy(dtype=float)[row])

    return OperatingPoint(
        threshold=value("threshold"),
        coverage=value("coverage"),
        risk=value("risk"),
        n_answered=int(value("n_answered")),
        n_correct=int(value("n_correct")),
    )


def plot_risk_coverage(
    curves: dict[str, pd.DataFrame],
    marks: dict[str, float],
    figsize: tuple[float, float] = (3.4, 2.5),
):
    """Draw one risk--coverage line per subset, marking named thresholds.

    Args:
        curves: label -> output of :func:`risk_coverage`.
        marks: label -> threshold to mark on every curve.
        figsize: inches; the default fits one IEEE column.

    Returns:
        The matplotlib figure.
    """
    figure, axis = plt.subplots(figsize=figsize)

    markers = ["o", "s", "^", "D"]
    for label, curve in curves.items():
        axis.plot(curve["coverage"], curve["risk"], linewidth=1.2, label=label)
        for threshold, marker in zip(marks.values(), markers, strict=False):
            point = operating_point(curve, threshold)
            axis.plot(
                point.coverage,
                point.risk,
                marker=marker,
                markersize=4,
                color="black",
                linestyle="none",
            )
    for mark_label, marker in zip(marks, markers, strict=False):
        axis.plot(
            [], [], marker=marker, markersize=4, color="black", linestyle="none", label=mark_label
        )
    axis.set_xlabel("Coverage (share of requests answered)", fontsize=8)
    axis.set_ylabel("Failure rate among answered", fontsize=8)
    axis.tick_params(labelsize=7)
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1)
    axis.grid(True, linewidth=0.3)
    # The curve sweeps the full width as the threshold rises, so no in-axes corner is
    # reliably empty, and an axes-level legend below the plot lands on the x label.
    # A figure-level legend plus a reserved strip at the bottom keeps the two apart.
    handles, labels = axis.get_legend_handles_labels()
    figure.legend(
        handles,
        labels,
        fontsize=6.5,
        frameon=False,
        ncol=2,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.01),
        handlelength=1.4,
        handletextpad=0.4,
        columnspacing=1.0,
    )
    figure.tight_layout(rect=(0, 0.13, 1, 1))
    return figure


def save_figure(figure, path) -> None:
    """Write a figure, keeping SVG labels as text rather than vector outlines.

    Matplotlib's SVG backend reads ``svg.fonttype`` when it writes, not when the
    figure is built, so the setting has to wrap the save. Keeping text as text means
    the included figure carries readable labels at a known size and the PDF can be
    searched, audited and restyled like any other paragraph.

    Args:
        figure: the matplotlib figure.
        path: destination; the suffix chooses the format.
    """
    destination = Path(path)
    with plt.rc_context({"svg.fonttype": "none"}):
        figure.savefig(destination, dpi=200 if destination.suffix == ".png" else None)
    plt.close(figure)


# ---------------------------------------------------------------------------
# Everything together
# ---------------------------------------------------------------------------


@dataclass
class ScoredInference:
    """Every inference result the paper reports, from one computation."""

    n_scored: int
    paired: dict[tuple[str, str], dict[str, dict[str, Interval]]]
    loao: dict[tuple[str, str], dict[str, Interval]]
    oof: dict[tuple[str, str], dict[str, Interval]]
    anchor: dict[str, dict[str, Interval]]
    refusal: RefusalSeparation
    band: BandRerun
    splits: SplitUsage
    curves: dict[str, pd.DataFrame]

    def to_markdown(self) -> str:
        """Render the report as the markdown section of ``results_summary.md``."""
        return render_markdown(self)


def scored_inference(frame: pd.DataFrame, min_score: float) -> ScoredInference:
    """Compute every inference result the paper reports.

    Args:
        frame: the full-target model frame (``label``, ``score``, ``failure`` and the
            feature columns).
        min_score: the matcher's acceptance threshold for the run.

    Returns:
        A :class:`ScoredInference`.
    """
    scored = ablation.scored_only(frame).reset_index(drop=True)
    refusal = refusal_separation(frame, min_score)
    return ScoredInference(
        n_scored=len(scored),
        paired=paired_intervals(scored),
        loao=loao_bootstrap(scored),
        oof=oof_bootstrap(scored),
        anchor=threshold_anchor(scored),
        refusal=refusal,
        band=band_rerun(scored, refusal.correct_min),
        splits=split_usage(scored),
        curves={
            "all targets": risk_coverage(frame, min_score),
            "text targets": risk_coverage(frame.loc[column(frame, "ui_type") == "text"], min_score),
        },
    )


def _fmt(interval: Interval) -> str:
    mean, low, high = interval
    return f"{mean:+.3f} [{low:+.3f}, {high:+.3f}]"


def render_markdown(report: ScoredInference) -> str:
    """Markdown for the inference section of the run summary."""
    lines = [
        "## Inference on the scored target",
        "",
        f"{report.n_scored} answered requests. Naive: t interval on five fold differences.",
        "Corrected: Nadeau--Bengio, test/train ratio 1/4. LOAO: cluster bootstrap over",
        f"applications on leave-one-application-out predictions, {N_BOOT} draws, percentile.",
        "OOF: the same bootstrap on five-fold out-of-fold predictions.",
        "",
        "| contrast | metric | naive | corrected | LOAO bootstrap | OOF bootstrap |",
        "|---|---|---|---|---|---|",
    ]
    for pair in report.paired:
        for metric in METRICS:
            lines.append(
                f"| {pair[0]} - {pair[1]} | {metric} | "
                f"{_fmt(report.paired[pair][metric]['naive'])} | "
                f"{_fmt(report.paired[pair][metric]['corrected'])} | "
                f"{_fmt(report.loao[pair][metric])} | {_fmt(report.oof[pair][metric])} |"
            )
    for metric in METRICS:
        lines.append(
            f"| score+type - threshold rule | {metric} | "
            f"{_fmt(report.anchor[metric]['naive'])} | "
            f"{_fmt(report.anchor[metric]['corrected'])} | | |"
        )

    r = report.refusal
    lines += [
        "",
        "### Refusal separation",
        "",
        f"- acceptance threshold (`min_score` in the run): {r.min_score:.3f}",
        f"- refused requests: {r.n_refused}, highest score {r.refused_max:.3f}",
        f"- lowest score among answered requests: {r.answered_min:.3f}",
        "- answered requests at or below the refused maximum: "
        f"{r.answered_at_or_below_refused_max}",
        f"- lowest score among correct requests: {r.correct_min:.3f}",
        f"- answered failures below that: {r.n_band}; correct requests below it: {r.band_cost}",
        "",
        f"### Request contrast without those {report.band.n_dropped} rows "
        f"({report.band.n_rows} remain)",
        "",
    ]
    for metric in METRICS:
        lines.append(
            f"- {metric}: naive {_fmt(report.band.intervals[metric]['naive'])}, "
            f"corrected {_fmt(report.band.intervals[metric]['corrected'])}"
        )

    s = report.splits
    lines += [
        "",
        f"### Splits of the {s.arm} tree, fitted on the whole scored target",
        "",
        f"{len(s.split_features)} splits, {len(s.request_splits)} on request columns: "
        f"{', '.join(s.request_splits)}. {len(s.inert_splits)} splits change no prediction, "
        f"{len(s.inert_request_splits)} of them on request columns.",
        "",
        "```text",
        s.rules.rstrip(),
        "```",
        "",
        "### Risk and coverage of the acceptance threshold",
        "",
    ]
    for label, curve in report.curves.items():
        start = operating_point(curve, r.min_score)
        band_edge = operating_point(curve, r.correct_min)
        lines.append(
            f"- {label}: at {r.min_score:.3f}, coverage {start.coverage:.3f}, "
            f"risk {start.risk:.3f}; at {r.correct_min:.3f}, coverage "
            f"{band_edge.coverage:.3f}, risk {band_edge.risk:.3f}, correct answers "
            f"{start.n_correct} -> {band_edge.n_correct}"
        )
    return "\n".join(lines) + "\n"
