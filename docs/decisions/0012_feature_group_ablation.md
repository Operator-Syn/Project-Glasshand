# 0012 — The Data-Mining Analysis Is a Feature-Group Ablation

**Status:** Accepted
**Date:** 2026-12-06
**Supersedes:** [Architecture Decision Record (ADR) 0011](0011_data_mining_paper_scope.md) in part
(the feature definition, "pre-grounding request features"); [ADR 0009](0009_december_baseline_scope.md)
in part (its Consequences on the model roles, on a Data Mining claim "predictive only for features
available before grounding", and on a separately labelled post-hoc geometry model). The rest of both
records stands: ADR 0009 governs the method scope, including the classification and regression tree
(CART) mandate, and ADR 0011 the paper's scope. This record also releases ADR 0011's documentation
hold.

## Context

Before this record, `docs/overview/completion_criteria.md` defined finished work by three CART
models: one on all targets, one on text targets only, and a post-hoc model that adds ground-truth
target geometry. It also listed grounding outcome tables — overall, per-target-type and
per-application accuracy with near-miss rates — as a deliverable. ADR 0009 assigned the model roles:
the all-target CART is a benchmark analysis, the text-only CART the closer deployable predictor, and
geometry a separately labelled post-hoc explanation. It also limited the Data Mining claim to
"features available before grounding", and ADR 0011's Decision restated that as "an interpretable
CART over pre-grounding request features".

ADR 0011 then removed grounding performance from the Data Mining paper and held the documentation
rewrite until the paper's section structure was agreed. That structure now exists:
`tex/paper/main.tex` assembles an abstract and eight sections from `tex/paper/content/`. The
analysis those sections report is not the three-model design but a feature-group ablation, which
`04-method.tex` defines and `05-results.tex` reports.

The ablation's features include the matcher's own outputs, which exist only after the baseline has
run; ADR 0011's own Consequences call `score` "the strongest feature". Neither "pre-grounding
request features" nor "features available before grounding" describes what the paper fits.

The three models have not disappeared from the repository. `notebooks/01-grounding-cart.ipynb`
still fits the all-target, text-only and geometry models, and `scripts/summarize_grounding.py`
still writes them to `runs/grounding/results_summary.md`. The paper reports none of them: its
analysis numbers are macros that `scripts/export_paper_constants.py` generates from
`isdm.dm.ablation` and `isdm.dm.inference.scored_inference`.

## Decision

The Data Mining analysis is the feature-group ablation that `tex/paper/content/04-method.tex`
defines and `05-results.tex` reports; its design lives there and is not restated here. Its features
are the three groups that `03-data.tex` defines, under the condition that section states: "every
feature predates knowledge of the target box". No feature is claimed to exist before the baseline
runs, and no ground-truth geometry enters any arm. This
definition replaces ADR 0011's "pre-grounding request features" and ADR 0009's "features available
before grounding". `docs/overview/completion_criteria.md` is rewritten to define finished work by
the ablation, and ADR 0011's documentation hold is released. The three-model design is retired as a
paper design: the all-target, text-only and post-hoc geometry models have no role in the paper or in
its completion criteria. While the notebook and `scripts/summarize_grounding.py` still fit them,
their output is supplementary and no paper claim cites it. The icon-target label counts that
`docs/overview/completion_criteria.md` requires are part of the label distribution that ADR 0011's
Decision allows the paper to report ("the label distribution, the base failure rate, and the
request counts per target type"); they are reported as a property of the labels, not as grounding
accuracy or a perception ceiling.

## Consequences

- **Completion is judged against the ablation** as `04-method.tex` defines it and `05-results.tex`
  reports it.
- **The deployable / benchmark / explanatory split is gone.** The paper labels the target type as
  annotation metadata instead, and reports the contrast without it (`score+request` against
  `score`) as the deployable case.
- **The geometry rule becomes absolute.** No reported model uses ground-truth geometry; there is no
  labelled post-hoc exception to carve out.
- **Grounding outcome tables stay where ADR 0011 put them**: Computer Vision artifacts in
  `runs/grounding/`, not a deliverable of this paper.
- **The notebook carries cells the paper does not use.** A reader must not take the three models'
  metrics in the notebook or in `results_summary.md` for paper results. Removing or relabelling
  those cells is a notebook change, not part of this record.
- **The hold on `docs/research/combined_paper_outline.md` and the README is lifted.** Rewriting them
  is not part of this record.

## Alternatives Considered

- **Keep the three-model design as the completion criteria.** Rejected: the paper as built does not
  report those models, so the criteria would fail a finished paper. The all-target and text-only
  models are fitted on targets that include refusals, which the score recovers by definition, and
  the geometry model uses the target box the paper excludes throughout.
- **Report both the three models and the ablation.** The notebook carries both today. Not adopted:
  the three-model metrics would need the same refusal separation the ablation already makes, and the
  paper would carry two analyses of one question.
- **Keep ADR 0011's feature definition.** Not adopted: six of the paper's eight arms contain the
  score, a matcher output, so that definition would exclude the analysis the paper reports.
- **Keep ADR 0011's documentation hold.** Not adopted: its condition, an agreed section structure,
  is met by the eight sections in `tex/paper/content/`.

## Revision Notes

- 2026-12-06 — Accepted by the project owner: the Data Mining analysis is the feature-group ablation, the
  completion criteria are rewritten to it, ADR 0011's documentation hold is released, and the
  three-model design has no role in the paper.
- 2026-12-06 — Supersession stated: the feature definition moved into the Decision, which now
  replaces ADR 0011's and ADR 0009's wording in part; the ablation's design is left to the paper
  instead of restated here.
