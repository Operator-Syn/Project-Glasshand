"""Keep the paper's algorithm boxes linked to their code and generated settings."""

from __future__ import annotations

import pathlib
import re

REPO = pathlib.Path(__file__).resolve().parents[1]
PAPER = REPO / "tex/paper"
ALGORITHMS = PAPER / "artifacts/algorithms"
CONTENT = PAPER / "content"
CONSTANTS = PAPER / "config/constants.tex"


def test_paper_algorithms_are_referenced_and_use_generated_settings() -> None:
    """Require both code-backed algorithms and ensure their settings have one source."""
    sources = {path.name: path.read_text(encoding="utf-8") for path in ALGORITHMS.glob("*.tex")}
    assert set(sources) == {"alg-feature-arms.tex", "alg-paired-intervals.tex"}

    method = (CONTENT / "04-method.tex").read_text(encoding="utf-8")
    assert r"\refalg{feature-arms}" in method
    assert r"\refalg{paired-intervals}" in method

    constants = CONSTANTS.read_text(encoding="utf-8")
    defined = set(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", constants))
    used = set(re.findall(r"\\([A-Za-z]+)\{?\}?", "\n".join(sources.values())))
    used.discard("begin")
    used.discard("end")
    used.discard("State")
    used.discard("For")
    used.discard("EndFor")
    used.discard("If")
    used.discard("EndIf")
    used.discard("Return")
    used.discard("Require")
    used.discard("Ensure")
    used.discard("small")
    assert used <= defined, (
        f"algorithm macros missing from generated constants: {sorted(used - defined)}"
    )

    for _name, source in sources.items():
        body = re.sub(r"(?m)^%.*$", "", source)
        body = re.sub(r"\\(?:begin|end)\{[^}]+\}", "", body)
        assert "\\treeDepthWord" in body
        assert "\\leafAll" in body
        assert "\\nFoldsWord" in body
        assert "\\foldSeed" in body

    assert "\\nBoot" in sources["alg-paired-intervals.tex"]
    assert "\\ciLevel" in sources["alg-paired-intervals.tex"]


def test_generated_algorithm_settings_match_analysis_defaults() -> None:
    """Catch drift between paper macros and the analysis settings they describe."""
    import ast

    constants = CONSTANTS.read_text(encoding="utf-8")
    ablation = (REPO / "src/isdm/dm/ablation.py").read_text(encoding="utf-8")
    inference = (REPO / "src/isdm/dm/inference.py").read_text(encoding="utf-8")

    def macro_body(name: str) -> str:
        line = next(
            (
                line
                for line in constants.splitlines()
                if line.startswith(rf"\newcommand{{\{name}}}")
            ),
            None,
        )
        assert line is not None, f"generated macro \\{name} is missing"
        prefix = rf"\newcommand{{\{name}}}{{"
        return line.removeprefix(prefix).removesuffix("}")

    def assignment(source: str, name: str) -> int:
        module = ast.parse(source)
        for node in module.body:
            if (
                isinstance(node, ast.Assign)
                and any(
                    isinstance(target, ast.Name) and target.id == name for target in node.targets
                )
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, int)
            ):
                return node.value.value
        raise AssertionError(f"could not find integer assignment {name}")

    assert macro_body("treeDepthWord") == "four"
    assert macro_body("treeDepth") == "4"
    assert macro_body("leafAll") == r"\num{5}"
    assert macro_body("nFolds") == "5"
    assert macro_body("foldSeed") == r"\num{42}"
    assert macro_body("nBoot") == r"\num{2000}"
    assert r"\SI{95}{\percent}" in macro_body("ciLevel")

    assert assignment(ablation, "CI_LEVEL_PERCENT") == 95
    assert assignment(inference, "N_SPLITS") == int(macro_body("nFolds"))
    assert assignment(inference, "MAX_DEPTH") == int(macro_body("treeDepth"))
    assert assignment(inference, "MIN_SAMPLES_LEAF") == 5
    assert assignment(inference, "N_BOOT") == 2000
