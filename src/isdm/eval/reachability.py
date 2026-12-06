"""Attribute grounding failures to perception or to matching.

The matcher can only choose among OCR text boxes. If no candidate's centre falls inside the
annotated target box, the answer was never in the candidate list: a text-based matcher could
not have succeeded on that request whatever its scoring rule. Measuring that property turns
"icons score 1.8%" into two separable causes — a perception ceiling and a matching error.

The function reads the candidate cache written by the harness, so it needs no OCR run and no
matcher run. A missing cache entry is reported as unknown, never as unreachable.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from isdm.eval.harness import candidate_cache_path
from isdm.frames import column


def load_cached_candidates(
    cache_dir: Path,
    image_filename: str,
    backend: str,
    tesseract_psm: tuple[int, ...],
) -> pd.DataFrame | None:
    """Return the cached OCR candidates for one screenshot, or ``None`` when absent.

    Args:
        cache_dir: directory holding the harness candidate cache.
        image_filename: annotation filename, part of the cache key.
        backend: OCR backend used for the run.
        tesseract_psm: page-segmentation modes used for the run.

    Returns:
        The candidate table, or ``None`` when no cache file exists for that configuration.
    """
    path = candidate_cache_path(cache_dir, image_filename, backend, tesseract_psm)
    if not path.is_file():
        return None
    return pd.read_csv(path, encoding="utf-8")


def candidate_reachability(
    records: pd.DataFrame,
    cache_dir: Path,
    backend: str = "ensemble",
    tesseract_psm: tuple[int, ...] = (3, 11),
) -> pd.DataFrame:
    """Mark whether any OCR candidate could have scored a hit for each request.

    A request is *reachable* when at least one candidate centre lies inside the ground-truth
    box. The predicted point is a candidate centre, so an unreachable request is unwinnable
    for this matcher by construction. Requests whose screenshot has no cache file get
    ``reachable = None`` so the caller can report them as unknown rather than as failures.

    Args:
        records: request records with ``img_filename``, ``ui_type``, ``label`` and the four
            ``bbox_*`` columns.
        cache_dir: directory holding the harness candidate cache.
        backend: OCR backend used for the run.
        tesseract_psm: page-segmentation modes used for the run.

    Returns:
        One row per request with ``id``, ``ui_type``, ``label``, ``n_candidates`` and
        ``reachable`` (True, False, or None when the cache is missing).
    """
    rows: list[dict[str, object]] = []
    cache: dict[str, pd.DataFrame | None] = {}

    # A frame with no rows has no requests to check. Returning before the column lookups
    # keeps an empty frame with no columns valid input, as it is for any zero-row frame.
    if len(records) == 0:
        return pd.DataFrame(rows)

    for request_id, ui_type, label, filename, bbox_x1, bbox_y1, bbox_x2, bbox_y2 in zip(
        column(records, "id"),
        column(records, "ui_type"),
        column(records, "label"),
        column(records, "img_filename"),
        column(records, "bbox_x1"),
        column(records, "bbox_y1"),
        column(records, "bbox_x2"),
        column(records, "bbox_y2"),
        strict=True,
    ):
        if filename not in cache:
            cache[filename] = load_cached_candidates(cache_dir, filename, backend, tesseract_psm)
        candidates = cache[filename]

        if candidates is None:
            reachable: bool | None = None
            n_candidates = 0
        elif candidates.empty:
            reachable = False
            n_candidates = 0
        else:
            # A candidate is reachable when its centre falls inside the target box, because
            # the matcher predicts exactly that centre. Overlap alone would overstate the
            # ceiling: a large OCR line can clip a small button whose centre is never chosen.
            centre_x = candidates["left"] + candidates["width"] / 2
            centre_y = candidates["top"] + candidates["height"] / 2
            inside = (
                (centre_x >= bbox_x1)
                & (centre_x <= bbox_x2)
                & (centre_y >= bbox_y1)
                & (centre_y <= bbox_y2)
            )
            reachable = bool(inside.any())
            n_candidates = int(len(candidates))

        rows.append(
            {
                "id": request_id,
                "ui_type": ui_type,
                "label": label,
                "n_candidates": n_candidates,
                "reachable": reachable,
            }
        )

    return pd.DataFrame(rows)


def reachability_table(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize reachability per target type.

    Args:
        frame: output of :func:`candidate_reachability`.

    Returns:
        One row per ``ui_type`` with request count, cached count, reachable count and the
        reachable share among cached requests.
    """
    known = frame[frame["reachable"].notna()]
    cached = known.groupby("ui_type")["reachable"].agg(n_cached="size", n_reachable="sum")
    table = cached.reindex(frame["ui_type"].drop_duplicates()).fillna(0)
    table["n"] = frame.groupby("ui_type").size()
    table["n_reachable"] = table["n_reachable"].astype(int)
    table["reachable_share"] = (table["n_reachable"] / table["n_cached"]).round(3)
    columns = ["n", "n_cached", "n_reachable", "reachable_share"]
    return pd.DataFrame(table[columns])


def reachability_by_outcome(frame: pd.DataFrame) -> pd.DataFrame:
    """Cross-tabulate outcome labels against reachability.

    Args:
        frame: output of :func:`candidate_reachability`.

    Returns:
        A table indexed by ``(ui_type, reachable)`` with one column per outcome label.
    """
    known = frame[frame["reachable"].notna()]
    return pd.crosstab([known["ui_type"], known["reachable"]], known["label"])
