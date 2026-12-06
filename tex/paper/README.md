# Paper source

**Status:** Drafted. Every file in `content/` holds prose (about 5,900 words of source by
`wc -w content/*.tex`); the build produces a 9-page PDF and `tools/check_paper.py` reports no
errors and no warnings.

## Build

```bash
make            # latexmk build, then tools/check_paper.py
make build      # build only
make check      # build, then the structural checks
make clean      # remove every build product
```

`latexmk` runs biber, so a bibliography change needs no second command. `make` exits non-zero when
`check_paper.py` reports an error; its warnings (an uncited `.bib` entry, a label with an unknown
prefix, a percent-typed delta, a hand-managed bibliography) do not fail the build.

The build reads generated files, so run `uv run python scripts/export_paper_constants.py` from the
repository root first (see below). The figure in particular comes from
`../../runs/grounding/figs/risk-coverage.svg`, and `runs/` is git-ignored: a fresh clone has no
figure until that script has run. `.latexmkrc` enables `-shell-escape` so the `svg` package can
convert it; the converted files land in `svg-inkscape/`, a build product.

## Layout

| Path | Holds |
|---|---|
| `main.tex` | Composition only: class, style, config, content order. No prose. |
| `Makefile`, `.latexmkrc` | The build: `latexmk` options, then the structural checks. |
| `style/paper-setup.tex` | The venue recipe: package set, IEEEtran fixups, biblatex configuration. |
| `paper-api.sty` | The authoring API content files call: `\papermeta`, `\paperfig`, `\pct`, `\pp`, `\reftab`. |
| `config/metadata.tex` | Course, title, author block, keywords. Hand-kept. |
| `config/constants.tex` | Named macros for the numbers quoted in prose. Generated. |
| `config/table-arms.tex`, `table-scored.tex`, `table-paired.tex` | Row macros for Tables I–III. Generated. |
| `config/tree-rules.tex` | The fitted score+type+request tree, verbatim; `content/05-results.tex` inputs it. Generated. |
| `artifacts/algorithms/` | Hand-written pseudocode for the feature-arm evaluation and paired interval procedures; included from `content/04-method.tex`. |
| `config/corpus-facts.tex` | The two corpus counts taken from the EDA notebook, not the grounding records. Hand-kept. |
| `content/` | One file per section, in reading order, plus `abstract.tex`. |
| `refs/refs.bib` | The bibliography: one entry per cited paper, each a PDF held in `../../docs/literature/`. |
| `tools/check_paper.py` | Structural checks a successful build does not catch. |

## Two rules this tree enforces

1. **One number, one generator.** `uv run python scripts/export_paper_constants.py` computes every
   figure from `runs/grounding/records_all.jsonl` through `src/isdm/dm/`, takes the analysis
   settings the paper prints (fold count, tree depth, minimum leaf size, fold seed, bootstrap
   draws, equivalence margin) from `isdm.dm.inference`, and writes `config/constants.tex`, the
   three `config/table-*.tex` macro files, `config/tree-rules.tex` and
   `runs/grounding/figs/risk-coverage.svg`. It calls
   `isdm.dm.inference.scored_inference`, as `scripts/summarize_grounding.py` and the grounding
   notebook do, so a number in the text, a notebook cell and a line in `results_summary.md` come
   from one computation. Run it after any change to the analysis; never edit those files by hand.
   The two corpus counts that come from the EDA notebook instead (duplicate pairs, distinct
   contents) live in `config/corpus-facts.tex`, which is hand-maintained and says so at the top.
   `config/metadata.tex` is hand-kept too.
2. **The bibliography is the corpus.** `refs/refs.bib` may only contain papers held in
   `../../docs/literature/` and listed in `../../docs/references/dm_reference_set.md`. Two entries were
   removed from that set because no legal copy could be obtained; they are not in the `.bib` either.

## Scope

This is the Data Mining submission and nothing else ([ADR 0011](../../docs/decisions/0011_data_mining_paper_scope.md)).
Grounding accuracy, near-miss distances and the perception ceiling are computer-vision findings and
belong to the companion paper; the only CV material here is the corpus description in
`content/03-data.tex`.

## Not yet decided

- The course code in `config/metadata.tex` is unconfirmed. The EDA deck footer carries CSC 173.
- Page limit and whether the venue wants `conference` or `journal` mode. `main.tex` currently
  selects `conference`.
- The model-family comparison (CART vs one-rule vs logistic) is planned but not run, so Results
  reports two families, not three.
