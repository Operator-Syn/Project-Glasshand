"""Tests for the inference module the paper's numbers come from.

The paper prints intervals, a refusal account, a band rerun, split counts and a
risk--coverage curve that no arm table carries. These tests pin the properties that
make those numbers auditable: the two interval designs relate the way the paper says
they do, the refusal account is arithmetic on the labels, the band rerun drops only
the rows it claims to drop, and the risk--coverage curve is a real trade-off curve
rather than a row of unrelated points.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from isdm.dm import ablation, cart, inference
from isdm.frames import column


def _frame() -> pd.DataFrame:
    """Six applications with a score that tracks the label.

    Six rather than three because the grouped split needs at least as many
    applications as folds, and the paper's design is five.
    """
    rows = []
    for app, base in (
        ("alpha", 0.90),
        ("beta", 0.80),
        ("gamma", 0.70),
        ("delta", 0.60),
        ("epsilon", 0.50),
        ("zeta", 0.40),
    ):
        for i in range(10):
            failure = int(i < 5)
            rows.append(
                {
                    "application": app,
                    "group": "one",
                    "ui_type": "icon" if failure else "text",
                    "score": float(base if failure else min(base + 0.30, 0.99)),
                    "label": "mislocalized" if failure else "correct",
                    "failure": failure,
                    # The remaining feature columns the arms address, so the frame can
                    # be handed to any arm without a KeyError.
                    "score_margin": 0.01,
                    "candidate_conf": 90.0,
                    "n_candidates": 5,
                    "candidate_text_len": 4,
                    "candidate_n_words": 1,
                    "screen_megapixels": 2.1,
                    "instruction_chars": 12,
                    "instruction_words": 3,
                    "mentions_position": 0,
                    "mentions_application": 0,
                    "ocr_boxes": 50,
                }
            )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Intervals
# ---------------------------------------------------------------------------


def test_naive_interval_is_the_t_interval_on_the_fold_differences() -> None:
    values = np.array([0.10, 0.02, 0.06, 0.04, 0.08])
    mean, low, high = inference.naive_interval(values)
    expected_half = 2.776 * values.std(ddof=1) / np.sqrt(5)
    assert mean == pytest.approx(values.mean())
    assert high - mean == pytest.approx(expected_half)
    assert mean - low == pytest.approx(expected_half)


def test_corrected_interval_widens_the_naive_one_by_the_documented_factor() -> None:
    """Five equal folds give a test/train ratio of one quarter, so 1.50x, not 1.69x.

    The factor is what the paper quotes, and it comes from k equal folds rather than
    from whatever a particular split happened to produce.
    """
    values = np.array([0.10, 0.02, 0.06, 0.04, 0.08])
    naive = inference.naive_interval(values)
    corrected = inference.corrected_interval(values, n_rows=1_000, n_splits=5)
    ratio = (corrected[2] - corrected[0]) / (naive[2] - naive[0])
    assert ratio == pytest.approx(1.5, abs=0.01)
    assert corrected[0] == pytest.approx(naive[0])


def test_corrected_interval_keeps_the_mean_and_symmetry() -> None:
    values = np.array([0.30, 0.10, 0.20, 0.40, 0.15])
    mean, low, high = inference.corrected_interval(values, n_rows=756)
    assert mean == pytest.approx(values.mean())
    assert mean - low == pytest.approx(high - mean)


# ---------------------------------------------------------------------------
# The equivalence margin and the quantities the paper compares against it
# ---------------------------------------------------------------------------


def test_margin_excess_measures_each_end_beyond_the_margin() -> None:
    """Positive means that end lies outside ``±margin``; the lower end is not sign-flipped."""
    below, above = inference.margin_excess((0.001, -0.026, 0.028), margin=0.02)
    assert below == pytest.approx(0.006)
    assert above == pytest.approx(0.008)


def test_margin_excess_is_negative_for_an_end_inside_the_margin() -> None:
    below, above = inference.margin_excess((-0.033, -0.067, -0.004), margin=0.02)
    assert below == pytest.approx(0.047)
    assert above == pytest.approx(-0.024)


def test_inside_margin_needs_both_ends_inside() -> None:
    assert inference.inside_margin((0.0, -0.015, 0.019), margin=0.02)
    assert inference.inside_margin((0.0, -0.02, 0.02), margin=0.02)
    assert not inference.inside_margin((0.005, -0.011, 0.022), margin=0.02)
    assert not inference.inside_margin((-0.03, -0.05, -0.01), margin=0.02)


def test_margin_defaults_to_the_pre_stated_value() -> None:
    """The paper's margin is one constant in code, used whenever none is passed."""
    assert inference.EQUIVALENCE_MARGIN == pytest.approx(0.02)
    assert inference.margin_excess((0.0, -0.03, 0.01)) == pytest.approx((0.01, -0.01))


def test_wider_interval_is_the_one_a_claim_is_bounded_by() -> None:
    """The method bounds a claim by the wider of the two designs, whichever comes first."""
    corrected = (0.001, -0.026, 0.028)
    bootstrap = (0.008, -0.011, 0.022)
    assert inference.wider_interval(corrected, bootstrap) == corrected
    assert inference.wider_interval(bootstrap, corrected) == corrected


def test_half_width_is_half_the_interval_length() -> None:
    assert inference.half_width((0.010, -0.042, 0.061)) == pytest.approx(0.0515)


def test_fold_size_ratio_is_the_one_the_correction_uses() -> None:
    """k equal folds give test/train ``1/(k-1)``, and that ratio sets the 1.50x widening."""
    assert inference.fold_size_ratio(5) == pytest.approx(0.25)
    assert inference.fold_size_ratio(10) == pytest.approx(1 / 9)
    values = np.array([0.10, 0.02, 0.06, 0.04, 0.08])
    naive = inference.naive_interval(values)
    corrected = inference.corrected_interval(values, n_rows=1_000, n_splits=5)
    widening = inference.half_width(corrected) / inference.half_width(naive)
    assert widening == pytest.approx((1 + 5 * inference.fold_size_ratio(5)) ** 0.5, abs=0.01)


def test_wider_inside_margin_counts_the_wider_interval_not_the_narrower() -> None:
    """The paper's rule: a metric meets the margin only if its wider interval lies inside.

    On balanced accuracy the corrected interval below is inside ±0.02 while the wider
    bootstrap is not, which is the case the paper's data produce; counting the
    corrected interval would report the margin met.
    """
    corrected = {
        "balanced_accuracy": (-0.003, -0.0197, 0.0131),
        "roc_auc": (0.001, -0.0258, 0.0282),
    }
    bootstrap = {"balanced_accuracy": (-0.033, -0.067, -0.004), "roc_auc": (0.005, -0.0115, 0.0221)}
    assert inference.n_wider_inside_margin(corrected, bootstrap, margin=0.02) == 0


def test_wider_inside_margin_counts_each_metric_whose_wider_interval_is_inside() -> None:
    narrow = {"balanced_accuracy": (0.0, -0.005, 0.005), "roc_auc": (0.0, -0.004, 0.004)}
    wide = {"balanced_accuracy": (0.0, -0.018, 0.019), "roc_auc": (0.0, -0.030, 0.030)}
    assert inference.n_wider_inside_margin(narrow, wide, margin=0.02) == 1
    assert inference.n_wider_inside_margin(wide, narrow, margin=0.02) == 1
    assert inference.n_wider_inside_margin(narrow, narrow, margin=0.02) == 2


def test_wider_above_margin_needs_the_wider_lower_end_past_the_margin() -> None:
    """An effect of margin size is shown only where the wider interval's lower end clears it.

    The bootstrap's lower ends clear +0.02 on both metrics, but the corrected
    intervals are wider and their lower ends do not, so no metric qualifies.
    """
    corrected = {"balanced_accuracy": (0.068, 0.013, 0.123), "roc_auc": (0.101, 0.010, 0.192)}
    bootstrap = {"balanced_accuracy": (0.099, 0.050, 0.142), "roc_auc": (0.133, 0.089, 0.179)}
    assert inference.n_wider_above_margin(corrected, bootstrap, margin=0.02) == 0
    wide_and_clear = {"balanced_accuracy": (0.10, 0.03, 0.17), "roc_auc": (0.10, 0.01, 0.19)}
    assert inference.n_wider_above_margin(wide_and_clear, bootstrap, margin=0.02) == 1


def test_fold_applications_counts_the_applications_on_each_side_of_every_fold() -> None:
    """Six applications over five grouped folds: one fold tests two, the rest one each."""
    scored = ablation.scored_only(_frame())
    counts = inference.fold_applications(scored, n_splits=5)
    assert sorted(test for _, test in counts) == [1, 1, 1, 1, 2]
    assert all(train + test == 6 for train, test in counts)


def test_fold_applications_describes_the_folds_every_arm_is_scored_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The counts must describe the split every arm is scored on, not a split like it.

    Two seeds can give the same per-fold counts, so comparing counts cannot catch a
    seed that drifted from the arms'. A spy on the one splitter records every call:
    the call behind :func:`inference.fold_applications` must pass the arms' seed and
    fold count and get back the same row indices, fold by fold.
    """
    calls: list[tuple[int, int, list[tuple[np.ndarray, np.ndarray]]]] = []
    real = cart.grouped_folds

    def spy(
        frame: pd.DataFrame, target: str, group_col: str, n_splits: int, seed: int
    ) -> list[tuple[np.ndarray, np.ndarray]]:
        folds = real(frame, target, group_col, n_splits, seed)
        calls.append((n_splits, seed, folds))
        return folds

    monkeypatch.setattr(cart, "grouped_folds", spy)
    scored = ablation.scored_only(_frame())
    _ = inference.paired_intervals(scored, [inference.REQUEST_PAIR])
    arm_calls = list(calls)
    calls.clear()
    _ = inference.fold_applications(scored)

    assert len(arm_calls) == 2, "one split per arm of the contrast"
    [(n_splits, seed, folds)] = calls
    for arm_splits, arm_seed, arm_folds in arm_calls:
        assert (n_splits, seed) == (arm_splits, arm_seed)
        assert len(folds) == len(arm_folds)
        for (train, test), (arm_train, arm_test) in zip(folds, arm_folds, strict=True):
            np.testing.assert_array_equal(train, arm_train)
            np.testing.assert_array_equal(test, arm_test)


# ---------------------------------------------------------------------------
# The refusal account
# ---------------------------------------------------------------------------


def test_acceptance_threshold_reads_the_run() -> None:
    records = pd.DataFrame({"min_score": [0.30, 0.30, 0.30]})
    assert inference.acceptance_threshold(records) == pytest.approx(0.30)


def test_acceptance_threshold_refuses_a_mixed_run() -> None:
    records = pd.DataFrame({"min_score": [0.30, 0.35]})
    with pytest.raises(ValueError, match="one acceptance threshold"):
        inference.acceptance_threshold(records)


def test_acceptance_threshold_refuses_records_without_the_column() -> None:
    with pytest.raises(ValueError, match="min_score"):
        inference.acceptance_threshold(pd.DataFrame({"score": [0.5]}))


def _refusal_frame() -> pd.DataFrame:
    """Refused below 0.30, one answered failure under the lowest correct score."""
    return pd.DataFrame(
        {
            "label": ["not_found", "not_found", "mislocalized", "mislocalized", "correct"],
            "score": [0.10, 0.29, 0.40, 0.50, 0.60],
            "failure": [1, 1, 1, 1, 0],
        }
    )


def test_refusal_separation_measures_the_gap_and_the_band() -> None:
    separation = inference.refusal_separation(_refusal_frame(), min_score=0.30)
    assert separation.n_refused == 2
    assert separation.refused_max == pytest.approx(0.29)
    assert separation.answered_min == pytest.approx(0.40)
    assert separation.answered_at_or_below_refused_max == 0
    assert separation.correct_min == pytest.approx(0.60)
    # Both answered failures (0.40 and 0.50) sit below the lowest correct score.
    assert separation.n_band == 2
    assert separation.band_cost == 0


# ---------------------------------------------------------------------------
# Risk and coverage
# ---------------------------------------------------------------------------


def test_risk_coverage_reports_the_trade_off() -> None:
    curve = inference.risk_coverage(_refusal_frame(), min_score=0.30)
    start = curve.iloc[0]
    assert start["threshold"] == pytest.approx(0.30)
    # Everything but the two refusals is answered, and three of those answer wrongly.
    assert start["n_answered"] == 3
    assert start["risk"] == pytest.approx(2 / 3)
    # Coverage can only fall as the threshold rises, and every row is a real point.
    assert (column(curve, "coverage").diff().dropna() <= 0).all()
    assert (column(curve, "n_answered") > 0).all()


def test_risk_coverage_ends_with_the_most_confident_requests() -> None:
    curve = inference.risk_coverage(_refusal_frame(), min_score=0.30)
    last = curve.iloc[-1]
    assert last["threshold"] == pytest.approx(0.60)
    assert last["n_answered"] == 1
    assert last["risk"] == pytest.approx(0.0)


def test_operating_point_takes_the_first_threshold_at_or_above() -> None:
    curve = inference.risk_coverage(_refusal_frame(), min_score=0.30)
    point = inference.operating_point(curve, 0.55)
    assert point.threshold == pytest.approx(0.60)


# ---------------------------------------------------------------------------
# Splits and the end-to-end report
# ---------------------------------------------------------------------------


def test_split_usage_names_only_columns_the_tree_can_use() -> None:
    scored = ablation.scored_only(_frame())
    usage = inference.split_usage(scored, arm="score+type+request")
    assert usage.split_features, "a depth-four tree on this frame must split"
    # A split name is either a numeric column or a one-hot level of a categorical one,
    # so every name must map back to a column the arm was given.
    columns = list(scored.columns)
    assert all(
        name in columns or any(name.startswith(f"{column}_") for column in columns)
        for name in usage.split_features
    )
    assert set(usage.request_splits) <= set(usage.split_features)
    assert "ui_type_icon" in usage.rules or "score" in usage.rules


def test_inert_nodes_find_splits_that_change_no_prediction() -> None:
    """A split whose leaves all predict one class is inert; one that flips is not.

    The tree is built by hand so the answer is known exactly:

        node 0  split -> node 1, node 2
        node 1  split -> node 3 (class 1), node 4 (class 1)   inert
        node 2  leaf, class 0

    A fitted CART would not reliably produce an inert split on a toy problem,
    because it never splits a pure node, so a fitted tree could pass this test with
    nothing inert at all.
    """
    from types import SimpleNamespace

    leaf = -1
    structure = SimpleNamespace(
        children_left=np.array([1, 3, leaf, leaf, leaf]),
        children_right=np.array([2, 4, leaf, leaf, leaf]),
        # value[node] holds per-class weights; arg-max is the predicted class.
        value=np.array(
            [
                [[5.0, 5.0]],
                [[1.0, 4.0]],
                [[4.0, 1.0]],
                [[0.0, 3.0]],
                [[1.0, 1.5]],
            ]
        ),
    )
    assert inference.inert_nodes(SimpleNamespace(tree_=structure)) == [1]


def test_scored_inference_reports_every_contrast(monkeypatch: pytest.MonkeyPatch) -> None:
    """One call produces every number the paper reports, at a test-sized cost."""
    monkeypatch.setattr(inference, "N_BOOT", 25)
    frame = _frame()
    report = inference.scored_inference(frame, min_score=0.30)

    assert set(report.paired) == set(inference.PAIRS)
    for pair in inference.PAIRS:
        for metric in inference.METRICS:
            mean, low, high = report.paired[pair][metric]["corrected"]
            assert low <= mean <= high
    assert report.n_scored == len(ablation.scored_only(frame))
    assert report.splits.arm == "score+type+request"
    assert set(report.curves) == {"all targets", "text targets"}
    assert "Inference on the scored target" in report.to_markdown()
