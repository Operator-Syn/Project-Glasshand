"""Figures for the grounding + CART analysis.

Each ``plot_*`` function returns a Figure and renders nothing, so the notebook owns display.
The notebook displays every figure through :func:`show`, which attaches alternative text to
the PNG output; HTML exports read it from the output metadata.
"""

from __future__ import annotations

from typing import cast

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from IPython.display import display

from isdm.dm.cart import CartResult
from isdm.dm.summary import accuracy_by, label_counts
from isdm.frames import column

PALETTE = {"correct": "#4c956c", "mislocalized": "#e09f3e", "not_found": "#9e2a2b"}


def show(figure: plt.Figure, alt: str) -> None:
    """Display a figure inline with alternative text, then close it.

    Why not ``plt.show()``: the inline backend publishes the PNG with no ``alt``, so an HTML
    export has nothing to describe the image with. The text has to travel on the output
    itself, because committed notebooks are stripped and outputs only exist once a cell runs.

    Args:
        figure: the figure to display.
        alt: plain-language description of what the figure shows.
    """
    display(figure, metadata={"image/png": {"alt": alt}})
    # Closing keeps the inline backend's end-of-cell flush from publishing it a second time.
    plt.close(figure)


def plot_label_counts(records: pd.DataFrame) -> plt.Figure:
    """Stacked bars of outcome labels for icon and text targets."""
    table = label_counts(records)
    table = table.reindex(columns=["correct", "mislocalized", "not_found"], fill_value=0)
    figure, axis = plt.subplots(figsize=(7, 3.8))
    table.plot(
        kind="bar",
        stacked=True,
        ax=axis,
        color=[PALETTE[column] for column in table.columns],
    )
    axis.set_title("Grounding outcomes by target type")
    axis.set_xlabel("Annotated target type")
    axis.set_ylabel("Grounding requests (count)")
    axis.legend(title="Outcome", frameon=False)
    axis.tick_params(axis="x", rotation=0)
    figure.tight_layout()
    return figure


def plot_accuracy_by_application(records: pd.DataFrame) -> plt.Figure:
    """Horizontal bars of point-in-box accuracy per application."""
    table = accuracy_by(records, "application")
    figure, axis = plt.subplots(figsize=(8, 6))
    axis.barh(table.index, table["accuracy"] * 100, color="#457b9d")
    axis.set_title("Grounding accuracy by application")
    axis.set_xlabel("Point-in-box accuracy (%)")
    axis.set_ylabel("Application")
    axis.set_xlim(0, 100)
    # tolist() yields Python scalars; the annotations state the dtypes accuracy_by builds.
    accuracy: list[float] = column(table, "accuracy").tolist()
    counts: list[int] = column(table, "n").tolist()
    for position, (share, count) in enumerate(zip(accuracy, counts, strict=True)):
        axis.text(
            share * 100 + 1,
            position,
            f"{share:.0%} (n={count})",
            va="center",
            fontsize=8,
        )
    figure.tight_layout()
    return figure


def plot_error_distance(records: pd.DataFrame) -> plt.Figure:
    """Distribution of pixel distance for mislocalized predictions."""
    # A boolean mask selects rows, so this is a DataFrame; pandas annotates
    # ``DataFrame.__getitem__`` as Series | DataFrame for every key, and the cast narrows it.
    misses = cast(pd.DataFrame, records[column(records, "label") == "mislocalized"])
    figure, axis = plt.subplots(figsize=(7, 4))
    sns.histplot(
        data=misses,
        x="distance_px",
        hue="ui_type",
        bins=30,
        ax=axis,
        element="step",
    )
    axis.set_title("Distance from predicted point to target box")
    axis.set_xlabel("Distance to nearest box edge (pixels)")
    axis.set_ylabel("Requests (count)")
    figure.tight_layout()
    return figure


def plot_importance(result: CartResult, top_n: int = 15) -> plt.Figure:
    """Horizontal bars of CART impurity importance."""
    data = result.importance.head(top_n).iloc[::-1]
    figure, axis = plt.subplots(figsize=(8, max(3, 0.35 * len(data))))
    axis.barh(data["feature"], data["importance"], color="#6d597a")
    axis.set_title("CART feature importance")
    axis.set_xlabel("Impurity importance")
    axis.set_ylabel("Feature")
    figure.tight_layout()
    return figure
