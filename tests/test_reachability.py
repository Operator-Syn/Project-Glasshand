"""Tests for the perception-ceiling measurement."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from isdm.eval.harness import candidate_cache_path
from isdm.eval.reachability import (
    candidate_reachability,
    reachability_by_outcome,
    reachability_table,
)
from isdm.frames import column


def _records() -> pd.DataFrame:
    """Three requests: one with a candidate inside, one outside, one without a cache."""
    return pd.DataFrame(
        {
            "id": ["inside", "outside", "uncached"],
            "img_filename": ["app/a.png", "app/a.png", "app/b.png"],
            "ui_type": ["text", "text", "icon"],
            "label": ["correct", "mislocalized", "not_found"],
            "bbox_x1": [100, 500, 0],
            "bbox_y1": [100, 500, 0],
            "bbox_x2": [140, 540, 10],
            "bbox_y2": [140, 540, 10],
        }
    )


def test_candidate_reachability_separates_perception_from_matching(tmp_path: Path) -> None:
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()
    candidates = pd.DataFrame(
        {
            "candidate_id": [0, 1],
            "text": ["Copy", "Paste"],
            # Centre of row 0 is (120, 120), inside the annotated box; row 1 is far away.
            "candidate_type": ["line", "line"],
            "n_words": [1, 1],
            "conf": [90.0, 90.0],
            "left": [110, 900],
            "top": [110, 900],
            "width": [20, 20],
            "height": [20, 20],
        }
    )
    path = candidate_cache_path(cache_dir, "app/a.png", "ensemble", (3, 11))
    candidates.to_csv(path, index=False)

    frame = candidate_reachability(_records(), cache_dir)

    assert frame.loc[frame.id == "inside", "reachable"].item() is True
    assert frame.loc[frame.id == "outside", "reachable"].item() is False
    assert frame.loc[frame.id == "uncached", "reachable"].item() is None

    table = reachability_table(frame)
    assert table.loc["text", "n_cached"] == 2
    assert table.loc["text", "n_reachable"] == 1
    # The uncached icon request is reported as unknown, not as an unreachable failure.
    assert table.loc["icon", "n_cached"] == 0
    assert table.loc["icon", "n_reachable"] == 0

    outcomes = reachability_by_outcome(frame)
    assert int(outcomes.loc[("text", True), "correct"].item()) == 1
    assert int(outcomes.loc[("text", False), "mislocalized"].item()) == 1
    assert ("icon", True) not in outcomes.index


def test_reachability_table_handles_empty_cache(tmp_path: Path) -> None:
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    frame = candidate_reachability(_records(), empty_dir)
    assert column(frame, "reachable").isna().all()
    assert column(reachability_table(frame), "n_cached").sum() == 0


def test_candidate_reachability_returns_empty_frame_for_no_records(tmp_path: Path) -> None:
    # A records frame with no rows and no columns has no requests to check, so the result is
    # an empty frame rather than a missing-column error.
    frame = candidate_reachability(pd.DataFrame(), tmp_path)
    pd.testing.assert_frame_equal(frame, pd.DataFrame())
