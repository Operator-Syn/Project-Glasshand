"""Tests for scripts/export_paper_constants.py: its macro formatting and what main() writes.

The paper prints whatever these helpers write, so a share printed on the wrong scale
or a margin comparison taken from rounded bounds would reach the PDF unnoticed. The
script is an entry point rather than a package module, so it is loaded by path.
"""

from __future__ import annotations

import importlib.util
import pathlib

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
RECORDS = REPO / "runs" / "grounding" / "records_all.jsonl"


def _load_exporter():
    """Import scripts/export_paper_constants.py by path, as the paper build runs it."""
    spec = importlib.util.spec_from_file_location(
        "export_paper_constants", REPO / "scripts" / "export_paper_constants.py"
    )
    assert spec is not None and spec.loader is not None, "cannot load the exporter"
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


exporter = _load_exporter()


def test_pct_prints_a_share_as_a_percentage_to_one_place() -> None:
    assert exporter.pct(264 / 1020) == "\\pct{25.9}"
    assert exporter.pct(264 / 827) == "\\pct{31.9}"


def test_margin_macros_name_how_far_each_end_lies_beyond_the_margin() -> None:
    """The upper end 0.0215 lies 0.0015 outside ±0.02; the lower end -0.0114 lies inside,
    so its excess is negative rather than its distance from zero. Four places, because an
    end a few ten-thousandths inside the margin would otherwise print as -0.000."""
    lines = exporter.margin_macros("bootReqAuc", (0.005, -0.0114, 0.0215), margin=0.02)
    assert lines == [
        "\\newcommand{\\bootReqAucOverLo}{\\num{-0.0086}}",
        "\\newcommand{\\bootReqAucOverHi}{\\num{0.0015}}",
    ]


def test_wider_macros_print_the_interval_a_claim_is_bounded_by() -> None:
    """The corrected interval is narrower here, so every end printed is the bootstrap's,
    in whichever order the two designs are passed, and only the ends asked for. The lower
    end lies past -0.02 and the upper end inside +0.02, so the two excesses differ in
    sign and a swapped bound or a flipped excess prints a different macro."""
    corrected = (-0.003, -0.0197, 0.0131)
    bootstrap = (-0.033, -0.067, -0.004)
    expected = [
        "\\newcommand{\\wideReqBalLo}{\\num{-0.067}}",
        "\\newcommand{\\wideReqBalOverHi}{\\num{-0.0240}}",
    ]
    assert (
        exporter.wider_macros("wideReqBal", corrected, bootstrap, ("Lo", "OverHi"), margin=0.02)
        == expected
    )
    assert (
        exporter.wider_macros("wideReqBal", bootstrap, corrected, ("Lo", "OverHi"), margin=0.02)
        == expected
    )
    assert exporter.wider_macros(
        "wideReqBal", corrected, bootstrap, ("Lo", "Hi", "OverLo", "OverHi"), margin=0.02
    ) == [
        "\\newcommand{\\wideReqBalLo}{\\num{-0.067}}",
        "\\newcommand{\\wideReqBalHi}{\\num{-0.004}}",
        "\\newcommand{\\wideReqBalOverLo}{\\num{0.0470}}",
        "\\newcommand{\\wideReqBalOverHi}{\\num{-0.0240}}",
    ]


def test_count_range_names_the_counts_a_set_of_folds_takes() -> None:
    """Seventeen applications over five folds give test folds of three or four."""
    assert exporter.count_range([4, 3, 3, 3, 4]) == "\\num{3} or \\num{4}"
    assert exporter.count_range([2, 4, 3]) == "\\num{2} to \\num{4}"
    assert exporter.count_range([3, 3, 3]) == "\\num{3}"


def test_settings_macros_print_the_leaf_size_and_fold_seed_the_analysis_uses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The paper's minimum leaf and fold seed are the inference module's, not cart.py's
    defaults or a hand-typed copy: changing the constants changes what is printed."""
    monkeypatch.setattr(exporter.inference, "MIN_SAMPLES_LEAF", 7)
    monkeypatch.setattr(exporter.inference, "FOLD_SEED", 13)
    assert exporter.settings_macros() == [
        "\\newcommand{\\leafAll}{\\num{7}}",
        "\\newcommand{\\foldSeed}{\\num{13}}",
    ]


def test_number_word_spells_the_small_counts_the_prose_prints() -> None:
    assert [exporter.number_word(n) for n in (0, 2, 4, 5, 8, 13, 20)] == [
        "zero",
        "two",
        "four",
        "five",
        "eight",
        "thirteen",
        "twenty",
    ]


@pytest.mark.parametrize("value", [-1, 21, 100, 2.5, 5.0, True, "5"])
def test_number_word_refuses_a_value_it_cannot_spell(value: object) -> None:
    """Outside zero to twenty, or not a plain integer, it raises rather than print a
    guess: a bool is an int to Python, but a fold count of True is a bug upstream."""
    with pytest.raises(ValueError):
        exporter.number_word(value)  # pyright: ignore[reportArgumentType]


def test_percentile_ordinal_reads_as_english() -> None:
    """A fractional percentile takes "th"; a whole one takes the suffix English gives it,
    with the teens as the exception."""
    cases = {
        2.5: "2.5th",
        97.5: "97.5th",
        1: "1st",
        2.0: "2nd",
        3: "3rd",
        5: "5th",
        11: "11th",
        12: "12th",
        13: "13th",
        21: "21st",
        22: "22nd",
        0: "0th",
        100: "100th",
    }
    assert {value: exporter.percentile_ordinal(value) for value in cases} == cases


@pytest.mark.parametrize("value", [-0.5, 100.5])
def test_percentile_ordinal_refuses_a_value_outside_zero_to_one_hundred(value: float) -> None:
    with pytest.raises(ValueError):
        exporter.percentile_ordinal(value)


def test_grouped_count_prints_the_digits_and_commas_siunitx_prints() -> None:
    """The paper sets ``group-minimum-digits = 4`` and a comma separator, so 1000 and
    up take commas and anything shorter stays bare, as ``\\num`` prints it."""
    cases = {
        0: "0",
        999: "999",
        1000: "1,000",
        1020: "1,020",
        12345: "12,345",
        1234567: "1,234,567",
    }
    assert {value: exporter.grouped_count(value) for value in cases} == cases


@pytest.mark.parametrize("value", [-1, 2.5, 1020.0, True, "1020"])
def test_grouped_count_refuses_anything_but_a_count(value: object) -> None:
    """A PDF string has no math minus and no decimal grouping rule, so only a
    non-negative integer is printed."""
    with pytest.raises(ValueError):
        exporter.grouped_count(value)  # pyright: ignore[reportArgumentType]


def test_wording_macros_print_the_design_the_code_runs() -> None:
    """The fold count, depth, arm count, metric count and interval level the prose spells
    out, as the paper prints them today."""
    assert exporter.wording_macros() == [
        "\\newcommand{\\nFoldsWord}{five}",
        "\\newcommand{\\nFoldsWordCap}{Five}",
        "\\newcommand{\\treeDepthWord}{four}",
        "\\newcommand{\\nArmsWord}{eight}",
        "\\newcommand{\\nArmsWordCap}{Eight}",
        "\\newcommand{\\nMetricsWord}{two}",
        "\\newcommand{\\ciLevel}{\\SI{95}{\\percent}}",
        "\\newcommand{\\ciLowPercentile}{2.5th}",
        "\\newcommand{\\ciHighPercentile}{97.5th}",
    ]


def test_wording_macros_follow_the_constants_when_they_change(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Changing a setting in the analysis changes the word the paper prints."""
    monkeypatch.setattr(exporter.inference, "N_SPLITS", 10)
    monkeypatch.setattr(exporter.inference, "MAX_DEPTH", 3)
    monkeypatch.setattr(exporter.inference, "METRICS", ("a", "b", "c"))
    monkeypatch.setattr(exporter.ablation, "FEATURE_ARMS", {"x": ([], []), "y": ([], [])})
    monkeypatch.setattr(exporter.ablation, "CI_LEVEL_PERCENT", 90)
    monkeypatch.setattr(exporter.ablation, "CI_PERCENTILES", (5.0, 95.0))
    assert exporter.wording_macros() == [
        "\\newcommand{\\nFoldsWord}{ten}",
        "\\newcommand{\\nFoldsWordCap}{Ten}",
        "\\newcommand{\\treeDepthWord}{three}",
        "\\newcommand{\\nArmsWord}{two}",
        "\\newcommand{\\nArmsWordCap}{Two}",
        "\\newcommand{\\nMetricsWord}{three}",
        "\\newcommand{\\ciLevel}{\\SI{90}{\\percent}}",
        "\\newcommand{\\ciLowPercentile}{5th}",
        "\\newcommand{\\ciHighPercentile}{95th}",
    ]


def _snapshot(paths: list[pathlib.Path]) -> dict[pathlib.Path, tuple[bytes, int]]:
    """Contents and modification time of each existing file, to show a run left them alone."""
    return {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in paths if path.is_file()}


@pytest.mark.skipif(not RECORDS.is_file(), reason="needs runs/grounding/records_all.jsonl")
def test_main_writes_the_inference_settings_under_the_output_root(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> None:
    """main() prints the leaf size and fold seed the inference module holds when it runs,
    not copies typed into main(), and writes every file under the root it is given: the
    repository's generated files and figure are untouched. Reads the real records, so it
    takes one to two minutes."""
    repo_outputs = [
        *sorted((REPO / exporter.PAPER / "config").iterdir()),
        REPO / "runs" / "grounding" / "figs" / "risk-coverage.svg",
    ]
    before = _snapshot(repo_outputs)
    monkeypatch.setattr(exporter.inference, "MIN_SAMPLES_LEAF", 7)
    monkeypatch.setattr(exporter.inference, "FOLD_SEED", 13)

    exporter.main(tmp_path)

    constants = (tmp_path / exporter.PAPER / "config" / "constants.tex").read_text(encoding="utf-8")
    assert "\\newcommand{\\leafAll}{\\num{7}}" in constants.splitlines()
    assert "\\newcommand{\\foldSeed}{\\num{13}}" in constants.splitlines()
    for name in ("table-arms.tex", "table-scored.tex", "table-paired.tex", "tree-rules.tex"):
        assert (tmp_path / exporter.PAPER / "config" / name).is_file(), name
    assert (tmp_path / "runs" / "grounding" / "figs" / "risk-coverage.svg").is_file()
    assert _snapshot(repo_outputs) == before
