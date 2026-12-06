#!/usr/bin/env python3
"""Lint a modular IEEEtran paper tree for defects a successful build will not catch.

A build proves the document compiles. It does not prove that every
cross-reference resolves to the label you meant, that every citation has an
entry, or that the tables follow the venue's rule style. This script checks
those structural invariants and exits non-zero when one breaks.

Labels come from two places, and both are scanned:
  * a literal \\label{...} in a source file;
  * a `label=<key>` option in a paperfig / papertab / paperalg call, which the
    API turns into fig:/tab:/alg: at compile time and which therefore never
    appears in the source as a \\label.

Checks (E = error, fails the run; W = warning, reported only):
  E1  duplicate label keys
  E2  a reference whose target label does not exist
  E3  a \\cite key with no .bib entry
  E4  a vertical rule in a tabular spec, or \\hline in a table artifact
  E5  \\includesvg outside the API (a hardcoded figure path)
  E6  a \\section with no sec: label on it or the next two lines
  E7  an \\input target with no file behind it
  E8  'cite' and 'biblatex' loaded together (mutually exclusive)
  W1  a .bib entry that is never cited
  W2  a label whose prefix is not one of sec/fig/tab/alg/eq
  W3  a percent-typed delta claim that probably means percentage points
  W4  a hand-managed bibliography (\\def\\bib / \\bibitem)

Usage: python3 tools/check_paper.py [paper-dir]
"""

from __future__ import annotations

import bisect
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "build", "svg-inkscape", "__pycache__", ".ipynb_checkpoints"}
LABEL_PREFIXES = {"sec", "fig", "tab", "alg", "eq"}

# A delta on a percent-valued metric is percentage points, not percent. The
# heuristic is deliberately narrow: a delta verb and a percent number in the
# same sentence fragment.
DELTA_WORDS = (
    r"(?:gain|delta|improv\w*|increas\w*|decreas\w*|reduc\w*|higher|lower|greater|smaller)"
)

# API command -> label prefix the package will emit.
API_LABELS = {
    "paperfig": "fig",
    "papertab": "tab",
    "paperalg": "alg",
}


def strip_comment(line: str) -> str:
    """Drop an unescaped LaTeX comment, preserving escaped percent signs."""
    out = []
    for i, ch in enumerate(line):
        if ch == "%" and (i == 0 or line[i - 1] != "\\"):
            break
        out.append(ch)
    return "".join(out)


def balanced(text: str, start: int, opener: str, closer: str) -> str:
    """Return the content between the opener at `start` and its matching closer."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == opener:
            depth += 1
        elif text[i] == closer:
            depth -= 1
            if depth == 0:
                return text[start + 1 : i]
    return ""


def api_labels(text: str) -> list[tuple[str, str]]:
    """Extract (label key, prefix) pairs from API calls that generate labels."""
    found: list[tuple[str, str]] = []

    # \begin{papertab}{<keys>} and \begin{paperalg}{<keys>}: the key list is a
    # mandatory brace group, so brace-match it rather than assuming it ends at
    # the first closing brace (values such as cols={...} nest).
    for env in ("papertab", "paperalg"):
        for m in re.finditer(rf"\\begin\{{{env}\}}", text):
            i = m.end()
            while i < len(text) and text[i] in " \t\n":
                i += 1
            if i < len(text) and text[i] == "{":
                keys = balanced(text, i, "{", "}")
                label = re.search(r"\blabel\s*=\s*\{?\s*([^,}\]\s]+)", keys)
                if label:
                    found.append((API_LABELS[env] + ":" + label.group(1), API_LABELS[env]))

    # \paperfig[<keys>]{stem}: the key list is the optional argument.
    for m in re.finditer(r"\\paperfig", text):
        i = m.end()
        while i < len(text) and text[i] in " \t\n":
            i += 1
        if i < len(text) and text[i] == "[":
            keys = balanced(text, i, "[", "]")
            label = re.search(r"\blabel\s*=\s*\{?\s*([^,}\]\s]+)", keys)
            if label:
                found.append(("fig:" + label.group(1), "fig"))

    return found


def tex_files(root: Path) -> list[Path]:
    """Every .tex source in the tree, excluding build product directories."""
    return sorted(p for p in root.rglob("*.tex") if not (set(p.parts) & SKIP_DIRS))


def bib_entries(root: Path) -> dict[str, Path]:
    """Map entry key -> the .bib file that declares it."""
    found: dict[str, Path] = {}
    for bib in root.rglob("*.bib"):
        if set(bib.parts) & SKIP_DIRS:
            continue
        text = bib.read_text(encoding="utf-8")
        for key in re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", text):
            found.setdefault(key, bib)
    return found


def rel(root: Path, path: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def main(argv: list[str]) -> int:
    root = Path(argv[1] if len(argv) > 1 else ".").resolve()
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 2

    errors: list[str] = []
    warnings: list[str] = []

    labels: dict[str, list[str]] = {}
    refs: list[tuple[str, str, str]] = []
    cites: dict[str, list[str]] = {}

    for path in tex_files(root):
        here = rel(root, path)
        raw = path.read_text(encoding="utf-8")
        lines = [strip_comment(raw_line) for raw_line in raw.splitlines()]
        body = "\n".join(lines)

        for i, line in enumerate(lines, 1):
            where = f"{here}:{i}"

            for key in re.findall(r"\\label\{([^}]*)\}", line):
                labels.setdefault(key, []).append(where)

            for key in re.findall(r"\\ref\{([^}]*)\}", line):
                refs.append((where, f"\\ref{{{key}}}", key))

            # Semantic wrappers add the prefix themselves; content files write
            # only the bare key.
            for cmd, prefix in (
                ("reffig", "fig"),
                ("reftab", "tab"),
                ("refalg", "alg"),
                ("refsec", "sec"),
            ):
                for key in re.findall(r"\\" + cmd + r"\{([^}]*)\}", line):
                    refs.append((where, f"\\{cmd}{{{key}}}", f"{prefix}:{key}"))

            for group in re.findall(r"\\cite[a-zA-Z]*\{([^}]*)\}", line):
                for one in (k.strip() for k in group.split(",")):
                    if one:
                        cites.setdefault(one, []).append(where)

            if re.search(r"\\begin\{tabular\}\{[^}]*\|", line):
                errors.append(f"E4 {where} vertical rule in a tabular column spec")

            if "\\hline" in line and "artifacts/tables" in here.replace("\\", "/"):
                errors.append(
                    f"E4 {where} \\hline in a table artifact; papertab emits booktabs rules"
                )

            if "\\includesvg" in line and not here.endswith("paper-api.sty"):
                errors.append(f"E5 {where} hardcoded \\includesvg; use \\paperfig")

            if re.search(r"\\(def\\bib\w+|bibitem)\b", line):
                warnings.append(f"W4 {where} hand-managed bibliography; biblatex owns numbering")

        # W3 needs whole-file context, not line context: prose wraps across
        # source lines, so a delta verb and its number routinely sit on
        # different lines and a per-line scan never sees them together.
        #
        # Both spellings count — a raw "60.79\%" and an API "\pct{60.79}" — and
        # a template exists to hide the percent sign, so a check that only reads
        # "\%" finds nothing on a paper that adopted it.
        #
        # Clause edges: ".", ";", or "," followed by whitespace. Comma-level
        # scope matters — a sentence can introduce a gain and then quote two
        # accuracy levels, and only the clause carrying the verb is a delta.
        # A decimal (62.72) has no whitespace after its point, so it is safe.
        starts, cursor = [], 0
        for cline in lines:
            starts.append(cursor)
            cursor += len(cline) + 1
        joined = " ".join(lines)
        edges = [0] + [m.end() for m in re.finditer(r"[.;,](?=\s)", joined)] + [len(joined)]

        # Consecutive edge pairs: edges[1:] is one shorter by construction, so
        # the lengths differ and strict=True would raise.
        for start, end in zip(edges, edges[1:], strict=False):
            sentence = joined[start:end]
            if not re.search(r"\b" + DELTA_WORDS + r"\b", sentence, re.I):
                continue
            hits = [
                (m.start(), m.group(1)) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*\\?%", sentence)
            ]
            hits += [(m.start(), m.group(1)) for m in re.finditer(r"\\pct\{([^}]*)\}", sentence)]
            for pos, value in sorted(hits):
                # "from"/"to" introduces a level, not a change — unless the
                # clause itself names a gain or a delta, in which case the
                # number IS the delta and the preposition is just phrasing
                # ("the gain is small enough to round to 0.00%").
                introduced = re.search(r"\b(?:from|to)\s+$", sentence[:pos])
                names_delta = re.search(r"\b(?:gain|delta)\b", sentence, re.I)
                if introduced and not names_delta:
                    continue
                ln = bisect.bisect_right(starts, start + pos)
                warnings.append(
                    f"W3 {here}:{ln} '{value}%' in a delta sentence; a change in a "
                    f"percent-valued metric is percentage points (\\pp), not percent"
                )

        # Labels the API generates at compile time.
        for key, _prefix in api_labels(body):
            labels.setdefault(key, []).append(here)

        # E6: a section needs an identity the prose can point at.
        for i, line in enumerate(lines):
            if re.match(r"\s*\\section\{", line):
                window = "\n".join(lines[i : i + 3])
                if "\\label{sec:" not in window:
                    errors.append(f"{here}:{i + 1} E6 \\section has no sec: label")

    for key, places in labels.items():
        if len(places) > 1:
            errors.append(f"E1 duplicate label '{key}' at {', '.join(places)}")
        prefix = key.split(":", 1)[0] if ":" in key else ""
        if prefix and prefix not in LABEL_PREFIXES:
            warnings.append(f"W2 label '{key}' uses prefix '{prefix}'")

    for where, written, target in refs:
        if target not in labels:
            errors.append(f"E2 {where} {written} -> no label '{target}'")

    # E7: an \input target resolves from the build root, not from the file that
    # contains the call. Checking it here turns a missing module into a lint
    # failure instead of a build error 6 pages in.
    for path in tex_files(root):
        here = rel(root, path)
        for line in path.read_text(encoding="utf-8").splitlines():
            for target in re.findall(r"\\input\{([^}]*)\}", line):
                candidate = root / target
                exists = candidate.is_file() or candidate.with_suffix(".tex").is_file()
                if not exists:
                    errors.append(f"E7 {here} \\input{{{target}}} has no file behind it")

    # E8: cite and biblatex cannot coexist, and the build error names neither.
    sources = [p.read_text(encoding="utf-8") for p in tex_files(root)]
    sources += [
        p.read_text(encoding="utf-8") for p in root.rglob("*.sty") if not (set(p.parts) & SKIP_DIRS)
    ]
    joined = "\n".join(sources)
    if re.search(r"\\usepackage(?:\[[^\]]*\])?\{cite\}", joined) and "biblatex" in joined:
        errors.append("E8 'cite' and 'biblatex' are both loaded; they are mutually exclusive")

    entries = bib_entries(root)
    for key, places in cites.items():
        if key not in entries:
            errors.append(f"E3 {places[0]} \\cite{{{key}}} has no .bib entry")
    for key, bib in entries.items():
        if key not in cites:
            warnings.append(f"W1 {rel(root, bib)} entry '{key}' is never cited")

    for line in errors:
        print(line)
    for line in warnings:
        print(line)

    print(
        f"\n{len(labels)} labels, {len(refs)} references, "
        f"{len(cites)} cited keys, {len(entries)} bib entries "
        f"-> {len(errors)} error(s), {len(warnings)} warning(s)"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
