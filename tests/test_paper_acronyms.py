"""Check that the paper introduces each acronym as "expansion (ACRONYM)" at its first use.

The abstract is read on its own, so an acronym it uses must be expanded there; the body
(sections 1 to 8) must expand it again at its own first use. The title uses GUI, so the
abstract must use and expand it (read from ``config/metadata.tex``). The expansion alone
does not say what the quantity is, so the sentence holding each first expansion, or the very
next sentence, must also hold a keyword for what the name means and one for what the quantity
does in this paper (``GLOSS``). A further test fails on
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
# Acronym -> (keywords for what the name means, keywords for what it does here). One of each
# must appear after the first expansion, in its sentence or the next. GUI has none: its expansion
# already says what it is. Keywords are words a bare expansion would not bring with it.
GLOSS = {
    "AUC": (("score",), ("chance",)),
    "ROC": (("plots",), ("wrongly",)),
    "CART": (("decision tree",), ("splitting",)),
    "OCR": (("reads",), ("screenshot",)),
    "SHAP": (("game",), ("credit",)),
    "CI": (("range",), ("difference",)),
    "macro F1": (("averages",), ("equally",)),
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


# A sentence ends at . ! or ? followed by white space and a capital. A number such as 0.5 has no
# white space after its stop, and "al.\ " (a control space) has a backslash, so neither splits.
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


@pytest.mark.parametrize("part", ["abstract", "body"])
@pytest.mark.parametrize("acronym", list(GLOSS))
def test_first_expansion_is_glossed(acronym: str, part: str) -> None:
    """The plain meaning sits in the sentence with the first expansion or the next one."""
    # Algorithm: find the first full expansion "expansion (ACRONYM)" in the part. If there is
    # none the acronym is not used there. Otherwise take the prose from the expansion to the end
    # of the next sentence and require a keyword for the name's meaning and one for its use.
    text = PARTS[part]
    full = rf"{re.escape(ACRONYMS[acronym])}\s*\({re.escape(acronym)}\)"
    found = re.search(full, text, re.IGNORECASE)
    if found is None:
        return
    ends = [m.start() for m in SENTENCE_END.finditer(text) if m.start() > found.end()]
    window = text[found.end() : ends[1] if len(ends) > 1 else len(text)]
    meaning, use = GLOSS[acronym]
    for label, words in (("what the name means", meaning), ("what it does here", use)):
        assert any(re.search(rf"\b{re.escape(w)}", window, re.IGNORECASE) for w in words), (
            f"{part}: {acronym} is expanded but not glossed in its sentence or the next "
            f"({label}: none of {words}): ...{window[:200]}..."
        )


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
