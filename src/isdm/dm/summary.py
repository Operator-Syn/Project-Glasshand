"""Small summary tables shared by the grounding notebook and report."""

from __future__ import annotations

from typing import Protocol, cast

import pandas as pd

from isdm.frames import column, numeric_column


class ModelResult(Protocol):
    """The part of a fitted-model result :func:`model_summary` reads.

    Both :class:`isdm.dm.cart.CartResult` and :class:`isdm.dm.baseline.BaselineResult`
    satisfy it.
    """

    @property
    def summary(self) -> pd.DataFrame: ...

    @property
    def failure_rate(self) -> float: ...


def label_counts(records: pd.DataFrame) -> pd.DataFrame:
    """Count outcome labels by target type."""
    # Grouping a frame and taking ``size()`` returns a Series (as_index defaults to True).
    counts = cast(pd.Series, records.groupby(["ui_type", "label"]).size())
    return counts.unstack(fill_value=0).sort_index()


def accuracy_by(records: pd.DataFrame, by: str) -> pd.DataFrame:
    """Return n, correct, failure and accuracy per group, ordered by accuracy."""
    table = records.groupby(by).agg(
        n=("id", "size"),
        correct=("label", lambda values: int((values == "correct").sum())),
        failure=("label", lambda values: int((values != "correct").sum())),
    )
    table["accuracy"] = table["correct"] / table["n"]
    return table.sort_values("accuracy")


def overall_accuracy(records: pd.DataFrame) -> float:
    """Return the point-in-box accuracy over all records."""
    return float((column(records, "label") == "correct").mean())


def relaxed_accuracy(records: pd.DataFrame, tolerance_px: float = 50.0) -> float:
    """Treat a mislocalized point within ``tolerance_px`` as a near miss."""
    distance = numeric_column(records, "distance_px", errors="coerce")
    success = (column(records, "label") == "correct") | (distance <= tolerance_px)
    return float(success.mean())


def relaxed_accuracy_by(records: pd.DataFrame, by: str, tolerance_px: float = 50.0) -> pd.DataFrame:
    """Near-miss accuracy per group."""
    frame = records.copy()
    frame["distance_px"] = pd.to_numeric(frame["distance_px"], errors="coerce")
    frame["within_tolerance"] = (frame["label"] == "correct") | (
        frame["distance_px"] <= tolerance_px
    )
    table = frame.groupby(by).agg(
        n=("id", "size"),
        within_tolerance=("within_tolerance", "sum"),
    )
    table["accuracy"] = table["within_tolerance"] / table["n"]
    return table.sort_values("accuracy")


# Corpus composition of the 1,020 Windows requests. The evaluation sample is balanced
# (150 icon / 150 text), so this reweights the per-type rates back to the corpus.
CORPUS_TYPE_SHARES = {"icon": 398 / 1020, "text": 622 / 1020}


def corpus_weighted_accuracy(records: pd.DataFrame, tolerance_px: float | None = None) -> float:
    """Estimate corpus-level accuracy by reweighting the balanced sample.

    Args:
        records: harness records.
        tolerance_px: when set, count correct predictions and mislocalized points within
            this many pixels. When ``None``, use strict point-in-box only.

    Returns:
        The weighted accuracy over icon and text targets.
    """
    if tolerance_px is None:
        table = accuracy_by(records, "ui_type")
    else:
        table = relaxed_accuracy_by(records, "ui_type", tolerance_px)
    weights = table.index.to_series().map(CORPUS_TYPE_SHARES).astype(float)
    return float((table["accuracy"] * weights).sum() / weights.sum())


def error_distance_summary(records: pd.DataFrame) -> pd.DataFrame:
    """Describe pixel distance for mislocalized predictions by target type."""
    misses = records[column(records, "label") == "mislocalized"].copy()
    return pd.DataFrame(misses.groupby("ui_type")["distance_px"].describe())


def model_summary(*results: tuple[str, ModelResult]) -> pd.DataFrame:
    """Stitch several model summaries into one comparison table.

    Each column is one model. Besides the cross-validated metrics, every column carries
    ``base_failure_rate``: the share of failures in that model's rows. A tree's accuracy is
    only meaningful next to the rate it would achieve by always predicting failure, so the
    table states it rather than leaving the reader to work it out.

    Args:
        results: ``(label, result)`` pairs, where each result exposes a ``summary`` frame
            indexed by metric name with a ``mean`` column and a ``failure_rate`` float.
            Both :class:`isdm.dm.cart.CartResult` and
            :class:`isdm.dm.baseline.BaselineResult` satisfy this.

    Returns:
        A frame indexed by metric with one column per model, rounded to three decimals.
    """
    columns: dict[str, pd.Series] = {}
    for name, result in results:
        values = column(result.summary, "mean").copy()
        values["base_failure_rate"] = result.failure_rate
        columns[name] = values
    return pd.DataFrame(columns).round(3)
