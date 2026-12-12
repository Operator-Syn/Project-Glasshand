---
name: onboarding
description: "Recover context and route tasks in the CV research repo."
version: 1.0.0
author: Yashindo, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [onboarding, research, computer-vision, desktop-automation]
---

# Onboarding

Use this skill when entering this repository, resuming after losing context, or starting substantial implementation or review. It refreshes your understanding from the live checkout and routes you to the documents that govern the task. It is not a status report and does not replace reading task-specific source and tests.

## Scope check

This skill is scoped to the Computer Vision–Driven Desktop Automation research repository. Before applying it, confirm the root contains `docs/overview/project.md` and `docs/timeline/README.md`. If either is missing, stop and report a scope mismatch; the map does not apply.

Run commands from the repository root unless a step says otherwise.

## Workflow

1. **Inspect the live checkout.**
   Run `git status --short --branch`, `git diff --stat`, and `git ls-files`.
   Note staged, unstaged, and untracked work that could overlap the task.
   A fresh checkout may have no commits and only untracked files; do not treat that as published state.
   Treat existing changes as user-owned; do not reset, discard, stage, or commit them unless explicitly asked.
   Done when you can name the branch, the overlapping local changes, and the untracked files that matter.

2. **Read the applicable instructions.**
   No root `AGENTS.md` or `CLAUDE.md` exists today; if one appears, it outranks this skill. Until
   then read `README.md`, `docs/README.md`, and `docs/overview/project.md`.
   Before touching a tree, read its own conventions, because each carries binding rules this skill
   does not restate: `notebooks/README.md`, `scripts/README.md`, `tex/paper/README.md`, and
   `presentation/README.md`. `.agents/skills/` holds agent tooling, not project instructions.
   Done when you can state the documentation conventions, the tree you are about to work in, and the
   project's current scope.

3. **Open the map and load only the task's sources.**
   Use [the repository map](references/repository-map.md).
   Start with the row matching the task, then follow only the paths it names.
   Do not read every phase plan for a narrow task.
   Done when you have the governing decision, the relevant plan, and the verification path.

4. **Separate decisions, intent, and evidence.**
   ADRs under `docs/decisions/` are binding until superseded.
   Phase documents and architecture notes are proposals.
   Source code and tests are evidence of current behavior.
   Implemented today: `src/isdm/grounding/` (OCR and matcher), `src/isdm/eval/` (harness and
   perception ceiling), `src/isdm/dm/` (features, CART, baseline, ablation, inference), `src/isdm/eda/`,
   the notebook workspace, and the paper. Capture, action execution, closed-loop verification and
   model integration do not exist; say so rather than inferring them from a phase plan.
   Done when every statement you will act on is labeled decision, plan, implemented behavior, or unverified.

5. **Surface unresolved conflicts.**
   If authoritative documents disagree, follow the accepted ADR and the latest explicit user decision.
   If a consequential choice is still open, name both positions and ask before choosing.
   Do not infer precedence from file modification time.
   Done when the conflict is resolved by a cited decision or explicitly escalated.

6. **Hand off a short orientation.**
   Before continuing the requested work, state four things: the owner of the behavior you are about
   to touch (which file or document governs it), the contract or decision that constrains it, any
   overlapping local changes, and the first check that would prove your reading wrong.
   Keep it to a few lines.
   Done when the user can see what you will rely on and what you have not verified.

7. **Keep onboarding read-only.**
   Onboarding itself does not install dependencies, run workloads, modify files, or commit.
   Done when the orientation is delivered and the requested work begins.

## Repository boundaries

- **Decisions are binding; plans are not.** Check status in `docs/decisions/README.md`. A superseded record is history, not current guidance.
- **The data layer is file-first.** JSON Lines (JSONL) is the source of truth and is read into pandas; DuckDB, Parquet and Arrow inter-process communication were never adopted ([ADR 0013](../../../docs/decisions/0013_jsonl_pandas_analysis_layer.md)). Postgres is not adopted for the research loop; adding any database layer needs a new decision record, as ADR 0013 says for DuckDB and Parquet.
- **Generated paper files are output.** `tex/paper/config/constants.tex`, the three `table-*.tex`, `tree-rules.tex` and the risk-coverage figure are written by `scripts/export_paper_constants.py`. Edit the analysis module and re-run; never hand-edit them, and never type a number into the prose.
- **The bibliography is the corpus.** `tex/paper/refs/refs.bib` may only cite papers held under `docs/literature/` and listed in `docs/references/dm_reference_set.md`.
- **Browser is a first-class target, not a DOM pipeline.** The vision pipeline never receives DOM data; the DOM is a baseline and an offline label source.
- **No decision-model integration, and no model-agnostic claim.** ADR 0009 scopes the work to one baseline adapter and an evaluation harness; [ADR 0002](../../../docs/decisions/0002_model_agnostic_decision_boundary.md) is deprecated.
- **One study, the Data Mining submission.** [ADR 0011](../../../docs/decisions/0011_data_mining_paper_scope.md) sets the paper's scope, and [ADR 0012](../../../docs/decisions/0012_feature_group_ablation.md) defines its analysis as a feature-group ablation; the computer-vision study is separate.
- **Roadmap phase 00 is project definition**, not the repository-initialization task.
- **Workspaces are created on first write.** `data/` and `runs/` carry no placeholder files, so a clone legitimately lacks them and the checker reports them as deferred rather than missing. There is no separate results or models directory; result tables and figures live under `runs/`. `notebooks/README.md` governs the notebook tree: cells configure and call `src/isdm/`, committed notebooks stay output-free, and generated artifacts go to `runs/`.

## When to update this skill

- Update `SKILL.md` when the scope check, onboarding sequence, or repository-wide guidance changes.
- Update `references/repository-map.md` when a directory, authoritative document, phase number, or task route changes.
- Do not update either for ordinary implementation changes; verify those from the live checkout.
- After moving or adding an entry-point document, run the map checker and `git diff --check`.

## Pitfalls

- A phase document existing is not evidence that the phase is complete. Plans describe intent.
- A fresh checkout may have no commits; `git diff --check` then covers nothing because every file is untracked. Inspect untracked content separately.
- `docs/decisions/0003_two_papers.md` and `docs/decisions/0007_record_format.md` are superseded. Follow the chain in `docs/decisions/README.md` to the current records: 0003 ends at 0011 (and 0012 in part), 0007 at 0013.
- The map indexes entry points, claims, and their owning checks, not every source file. Once inside a module, use `search_files` to trace a symbol.
- Do not run dependency installation, model calls, dataset downloads, the grounding pass, or a paper build to onboard. Those are explicit workloads; name them as prerequisites instead.
- The paper's numbers are generated, not typed. A discrepancy between prose and a table is almost always an export that was not re-run or a hand-edited `config/*.tex`, not a typo in the prose.
- `tests/` crosses trees: `tests/test_paper_acronyms.py` and `tests/test_paper_algorithms.py` read `tex/paper/`, and `tests/test_notebook_sync.py` reads the EDA notebook. A green suite therefore constrains documents as well as code.
- An absent `runs/` or `data/` is normal on a fresh clone. Do not treat it as broken, and do not create it to satisfy a check.

## Verification

From the repository root, cheapest first. Only the first command belongs to onboarding; the rest are
recommendations and their prerequisites are named.

- `python .agents/skills/onboarding/scripts/check_repository_map.py` — validates every literal path
  indexed in the map and every required project document. Tracked files are the coverage baseline;
  an indexed path under `data/` or `runs/` is reported as deferred, not missing. Read-only, runnable
  from any working directory, exits nonzero on a real failure.
- `uv run python -m pytest -q` — what the project actually asserts. One file is the fast answer for
  one claim; the tests table in the map says which file proves what.
- `uv run ruff check .` — the same gate the committed pre-commit hook runs.
- `make -C tex/paper` — builds the paper, then `tools/check_paper.py` checks labels, citations and
  table rules. It needs the generated `config/*.tex` and the risk-coverage figure, which come from
  `scripts/export_paper_constants.py`.
- `python3 presentation/pitch/check.py` and `python3 presentation/eda/check.py` — the validators CI runs.
- `git diff --check` — tracked diffs only. Untracked files need
  `git ls-files --others --exclude-standard` and a read.

The map checker proves paths and coverage, never prose accuracy. The suite proves what is asserted,
not that a number reproduces on a clean clone: records and build products are git-ignored, so a fresh
checkout must regenerate them first. No dependency installation, corpus download, grounding run or
paper build is required to onboard.
