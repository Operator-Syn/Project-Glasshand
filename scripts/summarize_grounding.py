"""Summarize grounding records and CART results into Markdown.

Run after ``scripts/run_grounding.py``:

    uv run python scripts/summarize_grounding.py

Writes ``runs/grounding/results_summary.md`` and prints the same text.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from isdm.dm import baseline, cart, features, summary
from isdm.eval import reachability
from isdm.workspace.paths import repo_root, runs_dir


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--records",
        type=Path,
        default=None,
        help="request records; defaults to the full-corpus runs/grounding/records_all.jsonl",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = repo_root()
    # Default to the full 1,020-request corpus. The 300-request pilot is a secondary check
    # and must be asked for explicitly; defaulting to it would let a report quote a
    # different denominator than the one the paper states.
    records_path = args.records or runs_dir("grounding", root=root) / "records_all.jsonl"
    if not records_path.is_file():
        raise FileNotFoundError(
            f"{records_path} is missing; run scripts/run_grounding.py to produce the "
            "full-corpus records, or pass --records <path> for an explicit alternative"
        )
    records = features.load_records(records_path)

    frame, categorical, numeric = features.model_frame(records)
    text_frame = features.text_only(frame)
    geo_frame, geo_categorical, geo_numeric = features.model_frame(records, include_geometry=True)

    all_result = cart.evaluate_cart(
        frame,
        categorical,
        numeric,
        max_depth=4,
        min_samples_leaf=5,
        n_splits=5,
        class_weight=None,
    )
    text_result = cart.evaluate_cart(
        text_frame, categorical, numeric, max_depth=4, min_samples_leaf=15, n_splits=5
    )
    geo_result = cart.evaluate_cart(
        geo_frame,
        geo_categorical,
        geo_numeric,
        max_depth=4,
        min_samples_leaf=20,
        n_splits=5,
    )
    # The tree's leading feature is the matcher's own score, so the one-feature alternative
    # is the comparison that decides whether the tree adds information or only re-expresses
    # that score. Same folds, same seed, same metrics.
    all_score = baseline.evaluate_score_threshold(frame)
    text_score = baseline.evaluate_score_threshold(text_frame)

    lines: list[str] = ["# Grounding + CART results", ""]
    lines += [f"- Records: `{records_path}`", f"- Requests: {len(records)}", ""]

    lines += ["## Outcome labels", "", summary.label_counts(records).to_markdown(), ""]
    lines += [
        "## Accuracy by target type",
        "",
        summary.accuracy_by(records, "ui_type").round(3).to_markdown(),
        "",
    ]
    lines += [
        "## Accuracy by application",
        "",
        summary.accuracy_by(records, "application").round(3).to_markdown(),
        "",
    ]
    lines += ["## Near-miss accuracy", ""]
    lines.append(f"- Corpus-weighted strict: {summary.corpus_weighted_accuracy(records):.1%}")
    for tolerance in (25, 50, 100):
        lines.append(f"- Within {tolerance} px: {summary.relaxed_accuracy(records, tolerance):.1%}")
        lines.append(
            f"  - Corpus-weighted: {summary.corpus_weighted_accuracy(records, tolerance):.1%}"
        )
    lines.append("")

    reachability_frame = reachability.candidate_reachability(
        records, records_path.parent / "ocr_cache"
    )
    lines += [
        "## Perception ceiling",
        "",
        "A request is reachable when some OCR candidate centre falls inside the target box;",
        "an unreachable request could not be scored correctly by this matcher.",
        "",
        reachability.reachability_table(reachability_frame).to_markdown(),
        "",
        reachability.reachability_by_outcome(reachability_frame).to_markdown(),
        "",
    ]

    lines += [
        "## CART model comparison",
        "",
        summary.model_summary(
            ("all targets", all_result),
            ("text only", text_result),
            ("geometry (post-hoc)", geo_result),
        ).to_markdown(),
        "",
    ]

    lines += [
        "## Score-only reference",
        "",
        "A single threshold on the matcher's `score`, chosen on each training fold and scored",
        "on the same application-grouped folds as the trees. `roc_auc` ranks by the raw score,",
        "so it measures how much ordering information the score carries without a cut-off;",
        "the other metrics score the thresholded decision.",
        "",
        summary.model_summary(
            ("all targets, score only", all_score),
            ("text only, score only", text_score),
        ).to_markdown(),
        "",
    ]
    for name, result in (("All targets", all_score), ("Text only", text_score)):
        lines += [f"### {name}, score only", ""]
        lines += ["Fold metrics:", "", result.fold_metrics.round(3).to_markdown(index=False), ""]

    for name, result in (
        ("All targets", all_result),
        ("Text only", text_result),
        ("Post-hoc geometry", geo_result),
    ):
        lines += [f"### {name}", ""]
        lines += ["Fold metrics:", "", result.fold_metrics.round(3).to_markdown(index=False), ""]
        lines += ["Summary:", "", result.summary.round(3).to_markdown(), ""]
        lines += [
            "Top features:",
            "",
            result.importance.head(12).round(4).to_markdown(index=False),
            "",
        ]
        lines += ["Rules:", "", "```text", result.rules.strip(), "```", ""]

    output = records_path.parent / "results_summary.md"
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("summary:", output)


if __name__ == "__main__":
    main()
