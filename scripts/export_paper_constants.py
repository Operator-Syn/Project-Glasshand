"""Regenerate the paper's numbers and figure from the analysis code.

The paper prints three tables, one figure and a set of prose figures. Typing them by
hand is how a table cell and the sentence beside it drift apart, so this script
computes everything the paper reports and writes:

* ``config/constants.tex``    -- named macros for the figures quoted in prose;
* ``config/table-arms.tex``   -- rows of Table I (full target);
* ``config/table-scored.tex`` -- rows of Table II (scored-only target);
* ``config/table-paired.tex`` -- rows of Table III (paired differences);
* ``config/tree-rules.tex``   -- the fitted score+type+request tree, verbatim;
* ``runs/grounding/figs/risk-coverage.svg`` -- the risk--coverage figure.

Run it after any change to the analysis or the records:

    uv run python scripts/export_paper_constants.py

The arm tables come from :mod:`isdm.dm.ablation` and every interval, bootstrap,
refusal figure, split count and risk--coverage point from
:func:`isdm.dm.inference.scored_inference` -- the same calls the grounding notebook
and ``scripts/summarize_grounding.py`` make. A number in the paper therefore cannot
disagree with the executed notebook or with ``runs/grounding/results_summary.md``
unless someone edits the .tex by hand.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from isdm.dm import ablation, baseline, features, inference
from isdm.frames import column
from isdm.workspace.paths import repo_root, runs_dir

PAPER = Path("tex/paper")
ARMS_TABLE = [
    "type",
    "score",
    "score+type",
    "score+type+request",
    "score+type+matcher",
    "request",
    "score+request",
    "all",
]
METRIC_LABELS = {"balanced_accuracy": "Bal. acc.", "roc_auc": "AUC"}

#: Words for the counts prose spells out; a value outside this range raises.
NUMBER_WORDS = (
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
    "thirteen",
    "fourteen",
    "fifteen",
    "sixteen",
    "seventeen",
    "eighteen",
    "nineteen",
    "twenty",
)


def num(value: float, places: int = 3) -> str:
    """A number wrapped for siunitx."""
    return f"\\num{{{value:.{places}f}}}"


def pct(share: float) -> str:
    """A share in [0, 1] printed as a percentage to one place, wrapped for ``\\pct``."""
    return f"\\pct{{{share * 100:.1f}}}"


def macro(name: str, body: str) -> str:
    """One ``\\newcommand`` line."""
    return f"\\newcommand{{\\{name}}}{{{body}}}"


def number_word(value: int) -> str:
    """A count from zero to twenty as an English word, for prose such as "five-fold".

    Raises:
        ValueError: for any other value, a bool or a float included, rather than
            printing a guess.
    """
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value < len(NUMBER_WORDS):
        raise ValueError(f"cannot spell {value!r} as a word")
    return NUMBER_WORDS[value]


def percentile_ordinal(value: float) -> str:
    """A percentile as an English ordinal: ``2.5th``, ``97.5th``, ``1st``, ``12th``.

    A fractional percentile takes "th"; a whole one takes its English suffix, with
    11 to 13 as the exception.

    Raises:
        ValueError: for a value outside [0, 100], which is no percentile.
    """
    if not 0 <= value <= 100:
        raise ValueError(f"{value!r} is not a percentile")
    suffix = "th"
    if float(value).is_integer() and int(value) % 100 not in (11, 12, 13):
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(int(value) % 10, "th")
    return f"{value:g}{suffix}"


def grouped_count(value: int) -> str:
    """A count as plain characters, grouped as ``\\num`` prints it: ``1,020``, ``999``.

    For places ``\\num`` cannot reach, such as the title, which hyperref also writes
    into the PDF metadata. The paper's siunitx setup puts a comma between groups of
    three from four digits up, which is Python's ``,`` format.

    Raises:
        ValueError: for anything but a non-negative integer (a bool included), since
            a PDF string has no math minus and the grouping rule covers integers only.
    """
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"cannot print {value!r} as a grouped count")
    return f"{value:,}"


def interval_macros(prefix: str, interval: inference.Interval, mean: bool = True) -> list[str]:
    """Macros ``<prefix>``, ``<prefix>Lo`` and ``<prefix>Hi`` for one interval."""
    centre, low, high = interval
    lines = [macro(prefix, num(centre))] if mean else []
    return lines + [macro(f"{prefix}Lo", num(low)), macro(f"{prefix}Hi", num(high))]


def margin_macros(
    prefix: str, interval: inference.Interval, margin: float = inference.EQUIVALENCE_MARGIN
) -> list[str]:
    """Macros ``<prefix>OverLo`` and ``<prefix>OverHi``: how far each end lies past ``±margin``.

    Positive means outside the margin, negative inside. Four places, because an end a
    few ten-thousandths inside the margin would print as -0.000 at three.
    """
    below, above = inference.margin_excess(interval, margin)
    return [macro(f"{prefix}OverLo", num(below, 4)), macro(f"{prefix}OverHi", num(above, 4))]


def wider_macros(
    prefix: str,
    first: inference.Interval,
    second: inference.Interval,
    ends: tuple[str, ...],
    margin: float = inference.EQUIVALENCE_MARGIN,
) -> list[str]:
    """Macros for the interval a claim is bounded by: the wider of two designs.

    Only the ends the prose prints are written. ``Lo`` and ``Hi`` are the bounds;
    ``OverLo`` and ``OverHi`` are how far each lies past ``±margin``, as in
    :func:`margin_macros`.
    """
    interval = inference.wider_interval(first, second)
    below, above = inference.margin_excess(interval, margin)
    bodies = {
        "Lo": num(interval[1]),
        "Hi": num(interval[2]),
        "OverLo": num(below, 4),
        "OverHi": num(above, 4),
    }
    return [macro(f"{prefix}{end}", bodies[end]) for end in ends]


def count_range(counts: list[int]) -> str:
    """The values a set of counts takes, for prose: ``3``, ``3 or 4``, or ``2 to 4``."""
    low, high = min(counts), max(counts)
    if low == high:
        return num(low, 0)
    joiner = "or" if high == low + 1 else "to"
    return f"{num(low, 0)} {joiner} {num(high, 0)}"


def table_rows(table: pd.DataFrame, arms: list[str]) -> str:
    """LaTeX rows for an arm table, mean $\\pm$ sd in every metric column."""
    lines = []
    for arm in arms:
        row = table[table["arm"] == arm].iloc[0]
        cells = [
            f"{num(row[f'{metric}_mean'])} $\\pm$ {num(row[f'{metric}_std'])}"
            for metric in ablation.METRIC_COLUMNS
        ]
        lines.append(f"    {arm} & " + " & ".join(cells) + " \\\\")
    return "\n".join(lines)


def interval_cell(interval: inference.Interval) -> str:
    """``[low, high]`` for a table cell."""
    return f"[{num(interval[1])}, {num(interval[2])}]"


def paired_rows(report: inference.ScoredInference) -> str:
    """LaTeX rows for the paired table: one row per contrast and metric.

    Each row carries the naive interval and the Nadeau--Bengio corrected one, and the
    threshold-anchor rows follow the arm contrasts after a rule.
    """
    lines = []
    for index, pair in enumerate(report.paired):
        for metric in inference.METRICS:
            cell = report.paired[pair][metric]
            lines.append(
                f"    {pair[0]} $-$ {pair[1]} & {METRIC_LABELS[metric]} & "
                f"{num(cell['naive'][0])} & {interval_cell(cell['naive'])} & "
                f"{interval_cell(cell['corrected'])} \\\\"
            )
        if index < len(report.paired) - 1:
            lines.append("    \\midrule")
    return "\n".join(lines)


def anchor_rows(report: inference.ScoredInference) -> str:
    """LaTeX rows comparing the score+type tree with the threshold rule."""
    lines = []
    for metric in inference.METRICS:
        cell = report.anchor[metric]
        lines.append(
            f"    score+type $-$ threshold & {METRIC_LABELS[metric]} & "
            f"{num(cell['naive'][0])} & {interval_cell(cell['naive'])} & "
            f"{interval_cell(cell['corrected'])} \\\\"
        )
    return "\n".join(lines)


def table_macro_file(name: str, body: str) -> str:
    """A file defining one row macro.

    TeX's alignment scanner cannot ``\\input`` a row file inside a tabular -- the
    primitive starts a new line mid-alignment and LaTeX reports "Missing \\cr
    inserted" -- so the generated file defines a macro the table expands instead.
    """
    return (
        "% GENERATED by scripts/export_paper_constants.py -- do not edit.\n"
        f"\\newcommand{{\\{name}}}{{%\n{body}\n}}\n"
    )


def settings_macros() -> list[str]:
    """The minimum leaf size and fold seed every arm, the threshold rule and every
    reported interval share, taken from :mod:`isdm.dm.inference` rather than typed."""
    return [
        macro("leafAll", num(inference.MIN_SAMPLES_LEAF, 0)),
        macro("foldSeed", num(inference.FOLD_SEED, 0)),
    ]


def wording_macros() -> list[str]:
    """Design settings the prose spells out rather than prints as digits.

    The fold count ("five-fold"), the tree depth ("depth-four"), the number of feature
    arms and of reported metrics, the interval level, and the percentiles that bound
    the bootstrap interval, all read from :mod:`isdm.dm.inference` and
    :mod:`isdm.dm.ablation`. A ``Cap`` variant opens a sentence.
    """
    folds = number_word(inference.N_SPLITS)
    arms = number_word(len(ablation.FEATURE_ARMS))
    low, high = ablation.CI_PERCENTILES
    return [
        macro("nFoldsWord", folds),
        macro("nFoldsWordCap", folds.capitalize()),
        macro("treeDepthWord", number_word(inference.MAX_DEPTH)),
        macro("nArmsWord", arms),
        macro("nArmsWordCap", arms.capitalize()),
        macro("nMetricsWord", number_word(len(inference.METRICS))),
        macro("ciLevel", f"\\SI{{{ablation.CI_LEVEL_PERCENT}}}{{\\percent}}"),
        macro("ciLowPercentile", percentile_ordinal(low)),
        macro("ciHighPercentile", percentile_ordinal(high)),
    ]


def main(out_root: Path | None = None) -> None:
    """Write the generated paper files and the risk--coverage figure.

    Args:
        out_root: directory that stands in for the repository root on output, so the
            files land in ``<out_root>/tex/paper/config`` and
            ``<out_root>/runs/grounding/figs``. Defaults to the repository itself. The
            records are always read from the repository's ``runs/grounding``.
    """
    root = repo_root()
    target = root if out_root is None else out_root
    out = target / PAPER
    (out / "config").mkdir(parents=True, exist_ok=True)
    records = features.load_records(runs_dir("grounding", root=root) / "records_all.jsonl")
    frame, _categorical, _numeric = features.model_frame(records)
    scored = ablation.scored_only(frame)

    # --- everything the paper reports ------------------------------------
    # The arm tables and threshold rows use the settings the inference module holds,
    # the same ones the prose prints, not the functions' own defaults.
    def arm_table(target: pd.DataFrame) -> pd.DataFrame:
        return ablation.evaluate_feature_arms(
            target,
            max_depth=inference.MAX_DEPTH,
            min_samples_leaf=inference.MIN_SAMPLES_LEAF,
            n_splits=inference.N_SPLITS,
        )

    full = arm_table(frame)
    scored_table = arm_table(scored)
    threshold_all = baseline.evaluate_score_threshold(frame, n_splits=inference.N_SPLITS)
    threshold_scored = baseline.evaluate_score_threshold(scored, n_splits=inference.N_SPLITS)
    report = inference.scored_inference(frame, inference.acceptance_threshold(records))

    def arm(name: str, metric: str, table: pd.DataFrame = full) -> float:
        return float(table[table["arm"] == name].iloc[0][f"{metric}_mean"])

    def threshold_macros(prefix: str, result) -> list[str]:
        lines = []
        for metric, suffix in (
            ("accuracy", "Acc"),
            ("balanced_accuracy", "Bal"),
            ("f1_macro", "F"),
            ("roc_auc", "Auc"),
        ):
            lines.append(macro(f"{prefix}{suffix}", num(result.summary.loc[metric, "mean"])))
            lines.append(macro(f"{prefix}{suffix}Sd", num(result.fold_metrics[metric].std())))
        return lines

    type_pair, request_pair, _matcher_pair, deploy_pair = inference.PAIRS
    refusal = report.refusal
    curve_all = report.curves["all targets"]
    curve_text = report.curves["text targets"]

    def curve_macros(prefix: str, curve: pd.DataFrame, edge_coverage: bool = True) -> list[str]:
        start = inference.operating_point(curve, refusal.min_score)
        edge = inference.operating_point(curve, refusal.correct_min)
        lines = [
            macro(f"{prefix}CovStart", pct(start.coverage)),
            macro(f"{prefix}RiskStart", pct(start.risk)),
        ]
        if edge_coverage:
            lines.append(macro(f"{prefix}CovEdge", pct(edge.coverage)))
        return lines + [macro(f"{prefix}RiskEdge", pct(edge.risk))]

    icon = frame.loc[frame["ui_type"] == "icon", "label"]
    type_corrected = {m: report.paired[type_pair][m]["corrected"] for m in inference.METRICS}
    type_loao = {m: report.loao[type_pair][m] for m in inference.METRICS}
    request_corrected = {m: report.paired[request_pair][m]["corrected"] for m in inference.METRICS}
    request_loao = {m: report.loao[request_pair][m] for m in inference.METRICS}
    deploy_auc = (
        report.paired[deploy_pair]["roc_auc"]["corrected"],
        report.loao[deploy_pair]["roc_auc"],
    )
    fold_apps = inference.fold_applications(scored)

    lines = [
        "% GENERATED by scripts/export_paper_constants.py -- do not edit by hand.",
        "% Source: runs/grounding/records_all.jsonl through src/isdm/dm/.",
        "",
        "% --- corpus and labels ----------------------------------------------",
        macro("nRequests", num(len(frame), 0)),
        macro("nRequestsText", grouped_count(len(frame))),
        macro("nText", num(int((column(frame, "ui_type") == "text").sum()), 0)),
        macro("nIcon", num(int((column(frame, "ui_type") == "icon").sum()), 0)),
        macro("nApplications", num(column(frame, "application").nunique(), 0)),
        macro("nCorrect", num(int((column(frame, "label") == "correct").sum()), 0)),
        macro("nFailures", num(int(column(frame, "failure").sum()), 0)),
        macro("nRejected", num(refusal.n_refused, 0)),
        macro("nMislocalized", num(int((column(frame, "label") == "mislocalized").sum()), 0)),
        macro("nScored", num(report.n_scored, 0)),
        macro("nIconCorrect", num((icon == "correct").sum(), 0)),
        macro("nIconRefused", num((icon == "not_found").sum(), 0)),
        macro("baseAll", f"{frame['failure'].mean():.3f}"),
        macro("baseAllPct", pct(float(column(frame, "failure").mean()))),
        macro("rejAllPct", pct(refusal.n_refused / len(frame))),
        macro("rejFailPct", pct(refusal.n_refused / int(column(frame, "failure").sum()))),
        macro("nFolds", str(inference.N_SPLITS)),
        macro("nMetrics", num(len(inference.METRICS), 0)),
        # Applications per side of the grouped folds, and of a leave-one-out fit.
        macro("foldTestApps", count_range([test for _, test in fold_apps])),
        macro("foldTrainApps", count_range([train for train, _ in fold_apps])),
        macro("nLoaoTrainApps", num(len(set(scored["application"])) - 1, 0)),
        # Fold sizes and the variance inflation the correction applies. With k equal
        # folds the test/train ratio is 1/(k-1), so the inflation of the standard
        # error is sqrt((1/k + 1/(k-1)) / (1/k)).
        macro("nFoldTest", num(round(report.n_scored / inference.N_SPLITS), 0)),
        macro("nFoldTrain", num(report.n_scored - round(report.n_scored / inference.N_SPLITS), 0)),
        macro("foldRatio", num(inference.fold_size_ratio(), 2)),
        macro(
            "corrFactor",
            num(
                ((1 / inference.N_SPLITS + 1 / (inference.N_SPLITS - 1)) / (1 / inference.N_SPLITS))
                ** 0.5,
                2,
            ),
        ),
        macro("nBoot", num(inference.N_BOOT, 0)),
        macro("treeDepth", str(inference.MAX_DEPTH)),
        *settings_macros(),
        *wording_macros(),
        macro("nNumericFeatures", num(len(_numeric), 0)),
        macro("nCategoricalFeatures", num(len(_categorical), 0)),
        macro("baseTextPct", pct(frame.loc[frame["ui_type"] == "text", "failure"].mean())),
        macro("baseScoredPct", pct(float(column(scored, "failure").mean()))),
        "",
        "% --- refusal mechanism ---------------------------------------------",
        macro("minScore", num(refusal.min_score, 2)),
        macro("rejMaxScore", num(refusal.refused_max)),
        macro("refAnsMin", num(refusal.answered_min)),
        macro("refAnsBelow", num(refusal.answered_at_or_below_refused_max, 0)),
        macro("okMinScore", num(refusal.correct_min)),
        macro("bandCount", num(refusal.n_band, 0)),
        macro("nBand", num(report.band.n_dropped, 0)),
        "",
        "% --- threshold reference -------------------------------------------",
        *threshold_macros("thrAll", threshold_all),
        *threshold_macros("thrScored", threshold_scored),
        "",
        "% --- full-target arms ----------------------------------------------",
        macro("armTypeBal", num(arm("type", "balanced_accuracy"))),
        macro("armScoreBal", num(arm("score", "balanced_accuracy"))),
        macro("armScoreAuc", num(arm("score", "roc_auc"))),
        macro("armTypeAuc", num(arm("score+type", "roc_auc"))),
        macro("armAllAcc", num(arm("all", "accuracy"))),
        macro("armScoreReqAuc", num(arm("score+request", "roc_auc"))),
        "",
        "% --- scored-target arms --------------------------------------------",
        macro("sArmTypeOnlyBal", num(arm("type", "balanced_accuracy", scored_table))),
        macro("sArmScoreAuc", num(arm("score", "roc_auc", scored_table))),
        macro("sArmTypeAuc", num(arm("score+type", "roc_auc", scored_table))),
        macro("sArmReqAuc", num(arm("score+type+request", "roc_auc", scored_table))),
        "",
        "% --- paired contrasts: fold means ----------------------------------",
        macro("dTypeAuc", num(report.paired[type_pair]["roc_auc"]["naive"][0])),
        macro("dReqBal", num(report.paired[request_pair]["balanced_accuracy"]["naive"][0])),
        macro("dReqAuc", num(report.paired[request_pair]["roc_auc"]["naive"][0])),
        "",
        "% --- corrected five-fold intervals ----------------------------------",
        *interval_macros(
            "corrTypeBal", report.paired[type_pair]["balanced_accuracy"]["corrected"], mean=False
        ),
        *interval_macros(
            "corrTypeAuc", report.paired[type_pair]["roc_auc"]["corrected"], mean=False
        ),
        *interval_macros("corrReqBal", request_corrected["balanced_accuracy"], mean=False),
        *interval_macros("corrReqAuc", request_corrected["roc_auc"], mean=False),
        *interval_macros(
            "corrDepAuc", report.paired[deploy_pair]["roc_auc"]["corrected"], mean=False
        ),
        "",
        "% --- cluster bootstrap over applications, LOAO predictions ---------",
        *interval_macros("bootTypeBal", report.loao[type_pair]["balanced_accuracy"]),
        *interval_macros("bootTypeAuc", report.loao[type_pair]["roc_auc"]),
        *interval_macros("bootReqBal", report.loao[request_pair]["balanced_accuracy"]),
        *interval_macros("bootReqAuc", report.loao[request_pair]["roc_auc"], mean=False),
        *interval_macros("bootDepAuc", report.loao[deploy_pair]["roc_auc"], mean=False),
        "",
        "% --- the same bootstrap on five-fold predictions -------------------",
        *interval_macros("oofReqBal", report.oof[request_pair]["balanced_accuracy"]),
        macro("oofTypeBal", num(report.oof[type_pair]["balanced_accuracy"][0])),
        macro("oofTypeAuc", num(report.oof[type_pair]["roc_auc"][0])),
        "",
        "% --- type gain against the threshold rule, corrected ---------------",
        *interval_macros("gainThrBal", report.anchor["balanced_accuracy"]["corrected"]),
        *interval_macros("gainThrAuc", report.anchor["roc_auc"]["corrected"]),
        "",
        "% --- the type and request steps against the equivalence margin ------",
        macro("eqMargin", num(inference.EQUIVALENCE_MARGIN, 2)),
        macro("nTypeMarginMet", num(inference.n_wider_above_margin(type_corrected, type_loao), 0)),
        *margin_macros("corrReqAuc", request_corrected["roc_auc"]),
        *margin_macros("bootReqAuc", request_loao["roc_auc"]),
        *margin_macros("corrReqBal", request_corrected["balanced_accuracy"]),
        *margin_macros("bootReqBal", request_loao["balanced_accuracy"]),
        *wider_macros(
            "wideReqAuc", request_corrected["roc_auc"], request_loao["roc_auc"], ("Hi", "OverHi")
        ),
        *wider_macros(
            "wideReqBal",
            request_corrected["balanced_accuracy"],
            request_loao["balanced_accuracy"],
            ("Lo",),
        ),
        *wider_macros("wideDepAuc", *deploy_auc, ("Lo",)),
        macro(
            "nReqMarginMet",
            num(inference.n_wider_inside_margin(request_corrected, request_loao), 0),
        ),
        "",
        "% --- request contrast without the deterministic band, corrected ----",
        macro("bandBal", num(report.band.intervals["balanced_accuracy"]["corrected"][0])),
        *interval_macros("bandAuc", report.band.intervals["roc_auc"]["corrected"]),
        macro(
            "bandAucHalf", num(inference.half_width(report.band.intervals["roc_auc"]["corrected"]))
        ),
        "",
        "% --- splits of the score+type+request tree --------------------------",
        macro("nSplits", num(len(report.splits.split_features), 0)),
        macro("nRequestSplits", num(len(report.splits.request_splits), 0)),
        macro("nInertRequestSplits", num(len(report.splits.inert_request_splits), 0)),
        macro(
            "nDecisiveRequestSplits",
            num(len(report.splits.request_splits) - len(report.splits.inert_request_splits), 0),
        ),
        "",
        "% --- risk and coverage of the acceptance threshold ------------------",
        *curve_macros("rcAll", curve_all, edge_coverage=False),
        *curve_macros("rcText", curve_text),
        "",
    ]
    (out / "config" / "constants.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    (out / "config" / "table-arms.tex").write_text(
        table_macro_file("rowsTableArms", table_rows(full, ARMS_TABLE)), encoding="utf-8"
    )
    (out / "config" / "table-scored.tex").write_text(
        table_macro_file("rowsTableScored", table_rows(scored_table, ARMS_TABLE)), encoding="utf-8"
    )
    (out / "config" / "table-paired.tex").write_text(
        table_macro_file("rowsTablePaired", paired_rows(report))
        + table_macro_file("rowsTablePairedAnchor", anchor_rows(report)),
        encoding="utf-8",
    )

    # The fitted tree, exactly as sklearn's export_text prints it: the paper shows the
    # rules rather than paraphrasing them. A verbatim block cannot live inside a macro,
    # so this file holds the environment and the paper \input's it inside a figure.
    (out / "config" / "tree-rules.tex").write_text(
        "% GENERATED by scripts/export_paper_constants.py -- do not edit.\n"
        "\\begin{verbatim}\n" + report.splits.rules.rstrip() + "\n\\end{verbatim}\n",
        encoding="utf-8",
    )

    # The figure is a run artifact, so it lives with the run, not in the paper tree.
    # SVG is what \paperfig expects; the summary script writes the same stem as PNG
    # for the HTML export.
    figure_dir = runs_dir("grounding", root=target) / "figs"
    figure_dir.mkdir(parents=True, exist_ok=True)
    figure = inference.plot_risk_coverage(
        report.curves,
        {"matcher threshold": refusal.min_score, "lowest correct score": refusal.correct_min},
    )
    inference.save_figure(figure, figure_dir / "risk-coverage.svg")


if __name__ == "__main__":
    main()
