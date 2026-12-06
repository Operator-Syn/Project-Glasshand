"""Check that the paper introduces each acronym as "expansion (ACRONYM)" at its first use.

The abstract is read on its own, so an acronym it uses must be expanded there; the body
(sections 1 to 8) must expand it again at its own first use. The title uses GUI, so the
abstract must use and expand it (read from ``config/metadata.tex``). A second test fails on
any all-capital word, plural or not, in the content or in ``metadata.tex`` that is neither in
the table nor on a short allowlist.
``PAPER_CONTENT`` and ``PAPER_METADATA`` point the test at another copy of
``tex/paper/content`` and of ``tex/paper/config/metadata.tex`` (for example a copy with
planted text, to show the test fails there).

Run with ``uv run python -m pytest tests/test_paper_acronyms.py``.
"""

from __future__ import annotations

import os
import pathlib
import re

import pytest

# Acronym -> the expansion that must come immediately before it, in parentheses.
ACRONYMS = {
    "GUI": "graphical user interface",
    "AUC": "area under the receiver operating characteristic curve",
    "ROC": "receiver operating characteristic",
    "CART": "classification and regression tree",
    "OCR": "optical character recognition",
    "SHAP": "Shapley additive explanations",
    "CI": "confidence interval",
    "macro F1": "macro-averaged F1 score",
}
# All-capital words that are not acronyms to expand, each with the reason. CSC is the course
# code in the title block. TABLE and the roman numerals are generated, not typed.
ALLOWED = {"CSC"}

REPO = pathlib.Path(__file__).resolve().parents[1]
# The title and keywords come first, so the abstract must expand any table acronym they use.
METADATA = pathlib.Path(os.environ.get("PAPER_METADATA", REPO / "tex/paper/config/metadata.tex"))
_META = re.sub(r"(?<!\\)%.*", "", METADATA.read_text("utf-8"))
ABSTRACT_MUST_USE = {a for a in ACRONYMS if re.search(rf"\b{re.escape(a)}s?\b", _META)}
CONTENT = pathlib.Path(os.environ.get("PAPER_CONTENT", REPO / "tex/paper/content"))


def _plain(path: pathlib.Path) -> str:
    """Source text with comments, macro names and line breaks removed.

    Dropping macro names keeps their arguments (an \\emph{} word stays) and stops a call
    such as \\ciLevel from reading as the word "ci".
    """
    text = re.sub(r"(?<!\\)%.*", "", path.read_text(encoding="utf-8"))
    text = re.sub(r"\\[A-Za-z@]+\*?", " ", text)
    return re.sub(r"\s+", " ", text)


def _parts() -> dict[str, str]:
    body = sorted(CONTENT.glob("0[1-8]-*.tex"))
    assert len(body) == 8, f"expected sections 01-08 in {CONTENT}"
    return {
        "abstract": _plain(CONTENT / "abstract.tex"),
        "body": " ".join(_plain(p) for p in body),
    }


PARTS = _parts()


@pytest.mark.parametrize("part", ["abstract", "body"])
@pytest.mark.parametrize("acronym", list(ACRONYMS))
def test_first_use_is_expanded(acronym: str, part: str) -> None:
    # Algorithm: search for either the full form "expansion (ACRONYM)" or the bare acronym
    # (or its plural) as a whole word, whichever comes first. If the first hit is the bare
    # acronym, the reader meets it before its meaning. Then count the full forms: one per part.
    text = PARTS[part]
    full = rf"{re.escape(ACRONYMS[acronym])}\s*\({re.escape(acronym)}\)"
    first = re.search(rf"(?P<full>{full})|\b{re.escape(acronym)}s?\b", text, re.IGNORECASE)
    if first is None:
        assert not (part == "abstract" and acronym in ABSTRACT_MUST_USE), (
            f"{acronym} is in the title, so the abstract must expand it"
        )
        return
    context = text[max(0, first.start() - 60) : first.end() + 20]
    assert first.group("full"), f"{part}: first {acronym} is bare: ...{context}..."
    assert len(re.findall(full, text, re.IGNORECASE)) == 1, f"{part}: {acronym} expanded twice"


def _prose(path: pathlib.Path) -> str:
    """Prose only: also drops reference arguments and math, whose capitals are not words."""
    text = re.sub(r"(?<!\\)%.*", "", path.read_text(encoding="utf-8"))
    text = re.sub(r"\\(?:\w*cite\w*|\w*ref|label|input)\*?(?:\[[^\]]*\])*\{[^}]*\}", " ", text)
    text = re.sub(r"\$[^$]*\$|\\\[.*?\\\]", " ", text, flags=re.DOTALL)
    return re.sub(r"\\[A-Za-z@]+\*?", " ", text)


def test_no_acronym_outside_the_table() -> None:
    # An all-capital word of two or more letters (a trailing plural s is dropped, so GPUs is
    # GPU) that is not in ACRONYMS or ALLOWED has no expansion check, so it fails here and
    # must be added to one of them.
    known = set(ACRONYMS) | ALLOWED
    stray = [
        f"{path.name}: {word}"
        for path in [*sorted(CONTENT.glob("*.tex")), METADATA]
        for word in sorted({m[1] for m in re.finditer(r"\b([A-Z]{2,})s?\b", _prose(path))} - known)
    ]
    assert not stray, f"acronym not in ACRONYMS or ALLOWED: {stray}"
