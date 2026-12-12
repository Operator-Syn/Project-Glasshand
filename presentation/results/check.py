#!/usr/bin/env python3
"""Content contract for the results deck.

The validator is the contract, not a lint pass. It fails when the deck loses a
fact: a number the paper prints, a claim the talk depends on, a slide. Editing a
sentence that drops one of these is the deck having lost evidence, so the fix is
to restore the value, never to delete it from this file.

Checks
  1. slide count and one <section class="slide"> per data-n, numbered 01..10
  2. every required number is on the slide that argues it
  3. no placeholder text, no TODO, no lorem
  4. every visible sentence is at most 24 words (STE structural limit)
  5. no semicolons in visible copy, no contractions
  6. every local href/src resolves relative to this file
  7. every number in the deck appears in the paper's constants file

Run: python3 presentation/results/check.py
"""

from __future__ import annotations

import html
import pathlib
import re
import sys
from html.parser import HTMLParser

HERE = pathlib.Path(__file__).resolve().parent
HTML = HERE / "index.html"
CONSTANTS = HERE.parents[1] / "tex" / "paper" / "config" / "constants.tex"

EXPECTED_SLIDES = 10
MAX_SENTENCE_WORDS = 24

# Numbers the talk must state, and the slide that must carries them.
REQUIRED = {
    3: ["1,020", "756", "17"],
    4: ["4", "5", "2,000"],
    5: ["81.1", "74.5", "827"],
    6: ["264", "25.9", "31.9", "0.292", "0.300"],
    7: ["0.101", "0.725"],
    8: ["0.001", "0.028", "0.022"],
    9: ["0.02", "0 of 2", "0.0082"],
}

REQUIRED_PHRASES = [
    "text-anchored",
    "ScreenSpot-Pro",
    "CART",
    "refusals come from the threshold",
    "the data support a bound",
    "ScreenSpot-Pro, Windows subset",
]

FORBIDDEN = ["TODO", "TBD", "lorem", "ipsum", "XXX", "[insert", "placeholder"]


def visible_text(section: str) -> str:
    """Strip tags, script and style from one slide, and unescape entities."""
    body = re.sub(r"<(script|style)\b.*?</\1>", " ", section, flags=re.S | re.I)
    body = re.sub(r'<[^>]+class="sr-only".*?</[^>]+>', " ", body, flags=re.S | re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    return html.unescape(" ".join(body.split()))


class ProseOnly(HTMLParser):
    """Visible prose, excluding label strips.

    A count strip (dt/dd cells) and the threshold-gap labels are labels, not
    sentences. The STE sentence limit applies to prose, so those elements are
    skipped here rather than weakening the limit for real sentences.
    """

    SKIP_CLASSES = {"counts", "gap", "scale", "arms", "sr-only"}
    VOID = {"br", "img", "meta", "link", "input", "hr", "source"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.stack: list[str] = []
        self.skipping = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        classes = set((dict(attrs).get("class") or "").split())
        if self.skipping or tag in {"script", "style"} or (classes & self.SKIP_CLASSES):
            self.skipping += 1
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if self.skipping:
            self.skipping -= 1
        if self.stack:
            self.stack.pop()

    def handle_data(self, data):
        if not self.skipping:
            self.out.append(data)

    def text(self) -> str:
        return " ".join(" ".join(self.out).split())


def prose_text(section: str) -> str:
    p = ProseOnly()
    p.feed(section)
    p.close()
    return p.text()


def sentences(text: str):
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def main() -> int:
    src = HTML.read_text(encoding="utf-8")
    fails: list[str] = []

    sections = re.findall(r'<section class="slide[^"]*"[^>]*data-n="(\d+)".*?</section>', src, re.S)
    blocks = re.findall(r'(<section class="slide.*?</section>)', src, re.S)

    if len(blocks) != EXPECTED_SLIDES:
        fails.append(f"slide count is {len(blocks)}, expected {EXPECTED_SLIDES}")
    if sections != [f"{i:02d}" for i in range(1, EXPECTED_SLIDES + 1)]:
        fails.append(f"data-n sequence is {sections}, expected 01..{EXPECTED_SLIDES:02d}")

    for n in REQUIRED:
        if n - 1 >= len(blocks):
            continue
        text = visible_text(blocks[n - 1])
        for value in REQUIRED[n]:
            if value not in text:
                fails.append(f"slide {n} lost required value {value!r}")

    whole = visible_text(src)
    for phrase in REQUIRED_PHRASES:
        if phrase.lower() not in whole.lower():
            fails.append(f"deck lost required phrase {phrase!r}")

    for bad in FORBIDDEN:
        if bad.lower() in whole.lower():
            fails.append(f"placeholder text present: {bad!r}")

    # sentence length and STE structure, over visible copy only
    longest = 0
    for i, block in enumerate(blocks, 1):
        text = prose_text(block)
        if ";" in text:
            fails.append(f"slide {i} contains a semicolon")
        for bad in ["n't", "’t", "'s a", "isn't", "doesn't", "can't", "won't", "it's"]:
            if bad in text:
                fails.append(f"slide {i} contains a contraction {bad!r}")
        for s in sentences(text):
            words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9.,'’%+-]*", s))
            longest = max(longest, words)
            if words > MAX_SENTENCE_WORDS:
                fails.append(f"slide {i}: sentence of {words} words: {s[:80]!r}")

    # local links resolve
    for m in re.finditer(r'(?:href|src)="([^"#]+)"', src):
        val = m.group(1)
        if val.startswith(("http://", "https://", "data:", "mailto:")):
            continue
        target = (HERE / val).resolve()
        if not target.exists():
            fails.append(f"local reference does not resolve: {val}")

    # every printed number must exist in the paper's constants
    if CONSTANTS.exists():
        consts = CONSTANTS.read_text(encoding="utf-8")
        printed = set(re.findall(r"\b\d[\d,]*\.?\d*\b", whole))
        missing = []
        for value in printed:
            bare = value.replace(",", "")
            if bare in {
                "1",
                "2",
                "3",
                "4",
                "5",
                "8",
                "10",
                "24",
                "01",
                "02",
                "03",
                "04",
                "05",
                "06",
                "07",
                "08",
                "09",
                "00",
                "300",
                "722",
                "2025",
                "172",
            }:
                continue
            if bare not in consts.replace(",", ""):
                missing.append(value)
        if missing:
            fails.append("numbers not found in constants.tex: " + ", ".join(sorted(missing)))
    else:
        fails.append(f"constants file not found: {CONSTANTS}")

    if fails:
        print(f"FAIL — {len(fails)} problem(s)")
        for f in fails:
            print("  •", f)
        return 1

    print(
        f"PASS — {len(blocks)} slides, longest visible sentence {longest} words, "
        f"all required values present, all local references resolve"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
