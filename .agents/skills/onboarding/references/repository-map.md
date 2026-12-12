# Repository map

A navigation aid, not a specification or a status snapshot. Each route names the document that
governs the task, then the implementation and the check that can disprove your assumption. Verify
current code, test status, and decision status in the checkout.

## Worked traces

Four routes through this checkout, for the tasks that actually recur. Each one names the owner of
the behaviour, the consumer that moves when it changes, the check that can prove you wrong, and what
that check cannot cover.

### 1. A number the paper reports looks wrong

The paper prints nothing it computes by hand. The chain is:

`runs/grounding/records_all.jsonl` (git-ignored) → `src/isdm/dm/` → `scripts/export_paper_constants.py`
→ `tex/paper/config/constants.tex` → `make -C tex/paper`.

- The analysis settings the paper states (fold count, tree depth, minimum leaf size, fold seed,
  bootstrap draws, equivalence margin) live in `src/isdm/dm/inference.py`, not in the prose.
- `scripts/export_paper_constants.py` writes `tex/paper/config/constants.tex`, `table-arms.tex`,
  `table-scored.tex`, `table-paired.tex`, `tree-rules.tex` and `runs/grounding/figs/risk-coverage.svg`.
  Those six files are output. **Never edit them by hand** — edit the analysis module and re-run.
  `tex/paper/config/corpus-facts.tex` and `metadata.tex` are the hand-kept exceptions.
- `scripts/summarize_grounding.py` writes `runs/grounding/results_summary.md` through the same
  modules, so the paper, the notebook and the summary cannot drift apart silently.
- **Check that disproves you:** `uv run python -m pytest tests/test_inference.py tests/test_export_paper_constants.py -q`,
  then re-run the export and `make -C tex/paper`. `tools/check_paper.py` (run by `make check`)
  catches dangling labels, citations without a `.bib` entry, and rule misuse in tables;
  `tests/test_paper_acronyms.py` and `tests/test_paper_algorithms.py` catch prose and algorithm-box
  drift the build cannot see.
- **Not covered:** the build proves the document compiles and its structure resolves. It never
  proves the analysis is right — that is `tests/test_inference.py` — and a rebuild needs the
  git-ignored records, so a fresh clone cannot reproduce a number until the grounding run is redone.

### 2. OCR or matching behaviour changes

- Owner: `src/isdm/grounding/ocr.py` (Tesseract TSV parser and RapidOCR ONNX path, merged by
  `ensemble_candidates`) and `src/isdm/grounding/match.py` (deterministic bilingual scoring — not a
  learned model, every prediction inspectable).
- Consumer: `src/isdm/eval/harness.py` runs OCR once per screenshot, asks the matcher for a point,
  labels it against the ground-truth box, and writes one JSONL row per request. `runs/grounding/ocr_cache/`
  is keyed on image filename + backend + Tesseract PSM, so a backend or `--psm` change invalidates the
  cache and a matcher change reuses it.
- Downstream: `src/isdm/dm/features.py` reads those rows, so every table, tree and paper constant moves.
- **Check that disproves you:** `uv run python -m pytest tests/test_grounding.py tests/test_reachability.py -q`
  proves the schema and the scoring rule on fixtures. It does not prove accuracy on the corpus.
- **Corpus effect, a separate decision and a long run:** `uv run python scripts/run_grounding.py --n 1020
  --output runs/grounding/records_all.jsonl` is roughly 1.5–2 hours uncached; then
  `scripts/summarize_grounding.py` and `scripts/export_paper_constants.py`. Budget it, do not start
  it as a side effect of onboarding.

### 3. Resuming interrupted work

- `git status --short --branch`, `git diff --stat`, `git diff --staged --stat`,
  `git ls-files --others --exclude-standard`. Read the three sets separately: staged intent, unstaged
  edits, untracked new files. The repository's own policy is that these are the user's work.
- Reconstruct the task from what the diff is trying to complete, not from the newest document. A
  modified source file with a matching modified test is usually a finished change; a modified test
  with no code change is usually a half-written failing test.
- **Never** `git checkout -- .`, `git clean`, `git restore`, or `git stash` to "tidy up" a resume.
  Untracked notebooks, generated `.tex`, and skill files have no history behind them.
- **Check that disproves you:** `uv run python -m pytest -q` (the whole suite is the honest baseline;
  a single failing test is where the interrupted work stopped). `git diff --check` covers tracked
  whitespace only — untracked files need a separate read.

### 4. A presentation deck changes

- Owner: `presentation/README.md`. Decks are static HTML with no build step; `tokens.css` and
  `favicon.svg` are shared and referenced as `../`.
- Consumer: `.github/workflows/pages.yml` validates both decks, then stages a throwaway `_site/` tree.
  `PRODUCT.md`, `DESIGN.md`, `.impeccable/`, `scripts/` and `check.py` are deliberately not published.
- **Check that disproves you:** `python3 presentation/pitch/check.py` and
  `python3 presentation/eda/check.py`, the same two commands CI runs. Neither checks content
  accuracy — `presentation/README.md` requires alignment with `docs/`, and no script enforces that.

## Task routes

| Need | Start here | Follow with |
|---|---|---|
| Repository rules and documentation conventions | `README.md` | `docs/README.md`. No root `AGENTS.md` or `CLAUDE.md` exists; `.agents/skills/` holds agent tooling, not instructions. If a root instruction file appears, read it before this map. |
| Project intent, scope, and terminology | `docs/overview/project.md` | `docs/overview/glossary.md`; remaining boundary cases are in `docs/timeline/phases/00_project_definition.md`. |
| What is decided, proposed, or superseded | `docs/decisions/README.md` | The decision-record list below. Status lives there, not here. |
| Change scope or a subject boundary | `docs/overview/project.md` | `docs/timeline/phases/00_project_definition.md`, `docs/research/intelligent_systems.md`, `docs/research/data_mining.md`; record the decision through `docs/decisions/README.md`. |
| Roadmap, phase order, or dependencies | `docs/timeline/README.md` | `docs/timeline/phases/`; keep numbering stable and append a revision note. |
| Add or revise a phase plan | `docs/timeline/README.md` | `docs/timeline/phases/00_project_definition.md` for the ten-section template; then run the map checker. |
| Architecture boundaries or component flow | `docs/architecture/components.md` | Proposed, not approved. `docs/timeline/phases/03_architecture_planning.md` plans it; `src/isdm/grounding/` and `src/isdm/eval/` are the only implemented parts. |
| GUI element detection or classification | `docs/timeline/phases/05_perception_pipeline.md` | A proposal: no detector exists in the checkout. `docs/research/intelligent_systems.md`, `docs/timeline/phases/04_windows_capture.md`. |
| OCR or visual grounding | `src/isdm/grounding/ocr.py` | `src/isdm/grounding/match.py`, `src/isdm/eval/harness.py`, `tests/test_grounding.py`; intent and boundaries in `docs/timeline/phases/06_text_and_grounding.md`. Trace 2 above. |
| Perception ceiling or failure attribution | `src/isdm/eval/reachability.py` | `tests/test_reachability.py`, `docs/research/data_mining.md`; the band and refusal account are in `src/isdm/dm/inference.py`. |
| Data Mining analysis or failure patterns | `src/isdm/dm/cart.py` | `src/isdm/dm/features.py`, `src/isdm/dm/ablation.py`, `tests/test_cart.py`, `tests/test_ablation.py`; intent in `docs/timeline/phases/10_failure_pattern_mining.md`, analysis unit in `docs/decisions/0005_analysis_unit.md`. |
| Score-only reference model | `src/isdm/dm/baseline.py` | `tests/test_baseline.py`; the claim it exists to test is in `docs/decisions/0012_feature_group_ablation.md`. |
| Inference, intervals, or paper statistics | `src/isdm/dm/inference.py` | `tests/test_inference.py`, `tex/paper/config/constants.tex`; `docs/experiments/evaluation_questions.md`. |
| A number in the paper looks wrong | `scripts/export_paper_constants.py` | Trace 1 above; `tex/paper/README.md`, "Two rules this tree enforces". |
| Paper structure, prose, or writing | `tex/paper/README.md` | `main.tex` (composition only), `content/`, `refs/refs.bib`, `tools/check_paper.py`; scope in `docs/decisions/0011_data_mining_paper_scope.md`. |
| Study narrative or paper outline | `docs/research/combined_paper_outline.md` | `docs/research/data_mining.md`, `docs/research/intelligent_systems.md`, `docs/decisions/0011_data_mining_paper_scope.md`, `docs/decisions/0012_feature_group_ablation.md`. |
| Paper build or a failing structural check | `tex/paper/README.md` | `tex/paper/Makefile` (`make` builds then checks, `make check`, `make clean`), `tex/paper/tools/check_paper.py`; generated inputs come from `scripts/export_paper_constants.py`. |
| Experiments, metrics, or evaluation | `docs/experiments/reproducibility.md` | `docs/experiments/evaluation_questions.md`, `src/isdm/eval/harness.py`, `scripts/run_grounding.py`; run outputs belong under `runs/` (git-ignored). |
| Record format, storage, or retention | `docs/decisions/0013_jsonl_pandas_analysis_layer.md` | `docs/experiments/reproducibility.md`, `docs/decisions/0005_analysis_unit.md`. JSON Lines read into pandas; no database layer. |
| Dataset sourcing or annotation | `docs/timeline/phases/02_research_design.md` | `src/isdm/data/fetch.py` (`uv run python -m isdm.data.fetch`, 841 MB, resumable), `notebooks/EDA_Beira_John-Ronan.ipynb` for what the corpus actually contains; `data/` is git-ignored. |
| Literature corpus, manifest, or bibliography | `docs/literature/README.md` | `docs/literature/manifest.tsv`, `docs/literature/INDEX.md`, `scripts/fetch_literature.py`, `docs/references/README.md`, `docs/references/dm_reference_set.md`; `tests/test_literature_manifest.py` keeps the three in agreement. `refs.bib` may hold only papers listed there. |
| Notebook environment, execution, export, or the Git filter | `notebooks/README.md` | `scripts/README.md` for the filter and hook, `pyproject.toml` for dependencies; committed notebooks stay output-free and artifacts land in `runs/`. |
| Environment, interpreter, or dependency trouble | `pyproject.toml` | `.python-version` (`>=3.12,<3.13`), `notebooks/README.md`, "First run"; `src/isdm/runtime/environment.py` reports what is actually loaded. |
| Presentation deck or Pages deploy | `presentation/README.md` | `presentation/pitch/check.py`, `presentation/eda/check.py`, `.github/workflows/pages.yml`; trace 4 above. |
| Accessibility tree or browser DOM boundary | `docs/decisions/0006_accessibility_boundary.md` | `docs/research/intelligent_systems.md`, `docs/timeline/phases/06_text_and_grounding.md`, `docs/timeline/phases/08_interaction_and_verification.md`. |
| Windows screen capture, action execution, or verification | `docs/timeline/phases/04_windows_capture.md` | Proposals only: no capture, action or verification code exists. `docs/architecture/components.md`, `docs/timeline/phases/08_interaction_and_verification.md`. |
| Model adapter or model swapping | `docs/overview/completion_criteria.md` | Out of scope; `docs/timeline/phases/07_model_integration.md` is a proposal and ADR 0002 is deprecated. |
| Workspace layout | `README.md` | The workspaces table below; verify contents before assuming an implementation. |

## Tests

`uv run python -m pytest -q` from the repository root. Each file is the check for one claim.

| Test | What it actually proves |
|---|---|
| `tests/test_notebook_sync.py` | The EDA notebook's `%%writefile` modules match `src/isdm/eda/` byte for byte. |
| `tests/test_grounding.py` | Candidate schema, bilingual matcher scoring, point-in-box arithmetic — on fixtures. |
| `tests/test_reachability.py` | The perception-ceiling measurement. |
| `tests/test_cart.py` | CART pipeline smoke; grouped folds do not leak an application. |
| `tests/test_ablation.py` | The feature-group ablation's arm construction. |
| `tests/test_baseline.py` | The score-only reference the trees are compared against. |
| `tests/test_inference.py` | Every inference number the paper reports. |
| `tests/test_summary.py` | The summary tables shared by notebook and report. |
| `tests/test_export_paper_constants.py` | Macro formatting and what the export writes. |
| `tests/test_paper_acronyms.py` | First-use expansion of each acronym in abstract and body. |
| `tests/test_paper_algorithms.py` | Algorithm boxes stay linked to their code and generated settings. |
| `tests/test_plots.py` | Figures carry alternative text on their PNG output. |
| `tests/test_eda_quality.py` | Source-record reconciliation and screenshot decoding. |
| `tests/test_literature_manifest.py` | `manifest.tsv`, `INDEX.md` and the fetched PDFs agree. |

## Decision records

Status lives in `docs/decisions/README.md`; read it rather than copying a status here.

- `docs/decisions/0001_two_subjects_shared_foundation.md` — two subjects share one experimental foundation.
- `docs/decisions/0002_model_agnostic_decision_boundary.md` — model-agnostic decision boundary; deprecated.
- `docs/decisions/0003_two_papers.md` — two separate papers; superseded, retained as history.
- `docs/decisions/0004_one_combined_paper.md` — one combined paper; superseded by 0010.
- `docs/decisions/0005_analysis_unit.md` — grounding request as the unit of analysis.
- `docs/decisions/0006_accessibility_boundary.md` — accessibility and browser DOM boundary.
- `docs/decisions/0007_record_format.md` — record format; superseded, retained as history.
- `docs/decisions/0008_duckdb_parquet.md` — DuckDB and Parquet analysis layer; superseded by 0013, retained as history.
- `docs/decisions/0009_december_baseline_scope.md` — December static-baseline scope: one adapter, CART mandatory, no framework claim; superseded in part by 0012.
- `docs/decisions/0010_integrated_study_narrative.md` — one integrated study and narrative; superseded by 0011, retained as history.
- `docs/decisions/0011_data_mining_paper_scope.md` — this repository is the Data Mining submission; superseded in part by 0012.
- `docs/decisions/0012_feature_group_ablation.md` — the Data Mining analysis is a feature-group ablation.
- `docs/decisions/0013_jsonl_pandas_analysis_layer.md` — JSON Lines and pandas analysis layer.

## Phase index

Phase status lives in `docs/timeline/README.md` and in each phase document. This index is for
navigation only; every phase from 03 onward is a proposal and no phase is approved.

| Phase | Document | Focus |
|---|---|---|
| 00 | `docs/timeline/phases/00_project_definition.md` | Project definition and scope refinement |
| 01 | `docs/timeline/phases/01_research_foundations.md` | Literature review and research foundations |
| 02 | `docs/timeline/phases/02_research_design.md` | Research questions, datasets, and experimental design |
| 03 | `docs/timeline/phases/03_architecture_planning.md` | Architecture and interface planning |
| 04 | `docs/timeline/phases/04_windows_capture.md` | Windows desktop capture |
| 05 | `docs/timeline/phases/05_perception_pipeline.md` | GUI element detection and classification |
| 06 | `docs/timeline/phases/06_text_and_grounding.md` | OCR and visual grounding |
| 07 | `docs/timeline/phases/07_model_integration.md` | External decision-model integration (proposed) |
| 08 | `docs/timeline/phases/08_interaction_and_verification.md` | Interaction execution and visual verification |
| 09 | `docs/timeline/phases/09_experimental_evaluation.md` | Controlled experiments and CV evaluation |
| 10 | `docs/timeline/phases/10_failure_pattern_mining.md` | Data Mining and failure pattern analysis |
| 11 | `docs/timeline/phases/11_paper_and_presentation.md` | Paper preparation, refinement, and presentation |

## Workspaces

| Path | Responsibility |
|---|---|
| `src/isdm/` | Importable package, src-layout, installed editable by `uv sync`. `workspace/` (paths), `runtime/` (interpreter report), `data/` (fetch and synthetic), `eda/` (analysis, features, quality, viz), `grounding/` (OCR, matcher), `eval/` (harness, reachability), `dm/` (features, CART, baseline, ablation, inference, summary, plots), `viz/` (figures, tables). |
| `notebooks/` | uv-backed Jupyter workspace; cells configure and call `src/isdm/`. `01-grounding-cart.ipynb` is the analysis; `EDA_Beira_John-Ronan.ipynb` is the graded, self-contained EDA. |
| `tex/paper/` | The paper. `make` builds and checks; `config/` mixes generated and hand-kept files, and `tex/paper/README.md` says which is which. |
| `presentation/` | Two static HTML decks published through `.github/workflows/pages.yml`. |
| `tests/` | The check for each claim; see the tests table above. |
| `scripts/` | Setup, the grounding runner and summariser, the paper-constant export, literature fetch. Binding rules in `scripts/README.md`. |
| `data/` | Downloaded corpus and annotations: 841 MB, git-ignored, reproducible with `uv run python -m isdm.data.fetch`. Created on first write. |
| `runs/` | Every generated artifact: executed notebooks, JSONL records, OCR cache, result tables, figures. Created on first write and git-ignored. |
| `docs/` | Knowledge base: decisions, plans, research, literature record. |
| `.agents/` | Agent tooling, including this skill. Not project instruction. |
| `.github/` | The Pages workflow. No test workflow exists. |

## Boundaries and pitfalls

- **Planning documents are intent, not evidence.** A phase document does not prove an implementation.
  Only `src/isdm/grounding/`, `src/isdm/eval/`, `src/isdm/dm/`, `src/isdm/eda/` and the notebook
  workspace are implemented. Capture, execution, closed-loop verification and model integration
  are not.
- **Decisions are binding; plans are not.** Read status in `docs/decisions/README.md`; a superseded
  record is history.
- **File-first data layer, and only that.** JSON Lines is the source of truth and is read into
  pandas; DuckDB, Parquet and Arrow were considered and never adopted (ADR 0013 supersedes 0008).
  Do not introduce a database for the research loop.
- **Generated paper files are output.** `constants.tex`, the three `table-*.tex`, `tree-rules.tex`
  and the risk-coverage figure come from `scripts/export_paper_constants.py`. Hand-editing one makes
  the prose and the table disagree, and the next export overwrites it.
- **The bibliography is the corpus.** `tex/paper/refs/refs.bib` may only contain papers held under
  `docs/literature/` and listed in `docs/references/dm_reference_set.md`.
- **Browser is a target, not a DOM input.** The vision pipeline never receives DOM data; the DOM is
  a baseline and an offline label source.
- **No decision-model integration, and no model-agnostic claim.** ADR 0009 scopes the work to one
  adapter and an evaluation harness; ADR 0002 is deprecated.
- **One study, the Data Mining submission.** ADR 0011 sets the paper's scope and ADR 0012 defines
  its analysis as a feature-group ablation; the computer-vision study is separate.
- **Workspaces appear on first write.** `data/` and `runs/` carry no placeholder files, so a fresh
  clone legitimately lacks them. The checker reports them as deferred, not missing, but any path
  under them is absent until a run produces it.
- **Git hygiene is clone-local.** `.gitattributes` is committed; the filter command and
  `core.hooksPath` live in `.git/config` and must be installed with
  `scripts/setup_notebook_filters.py` and `scripts/setup_git_hooks.py`. Without them a commit lands
  with full notebook outputs and no ruff gate.
- **Roadmap phase 00 is project definition**, not the repository-initialization task.
