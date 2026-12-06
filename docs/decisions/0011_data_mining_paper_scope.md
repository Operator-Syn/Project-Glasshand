# 0011 — This Paper Is the Data-Mining Study

**Status:** Accepted
**Date:** 2026-12-04
**Supersedes:** [ADR 0010](0010_integrated_study_narrative.md) for the paper's scope and narrative;
[ADR 0004](0004_one_combined_paper.md) is already superseded. [ADR 0009](0009_december_baseline_scope.md)
still governs the method scope.

## Context

The work in this repository serves two course submissions. ADR 0010 merged them into one
integrated narrative and told project-facing materials not to divide questions, contributions or
results by course. The owner has since decided that the two are separate submissions after all,
and that the computer-vision study is being handled separately from this one.

The evidence is already built around a single corpus and a single request-level record set: an
OCR-grounded baseline was evaluated on all 1,020 ScreenSpot-Pro Windows requests, and the same
records carry the outcomes the failure analysis models. That shared evidence does not disappear
because the papers separate, but the two papers cannot claim the same numbers as their own
results.

## Decision

This repository, its notebooks and its paper are the **Data Mining** submission. The computer
vision study is separate and is not produced here for now; no paper directory, branch or writing
obligation for it is created.

The DM paper does not report grounding performance as a result. The CV material it carries is
dataset description only: the label distribution, the base failure rate, and the request counts
per target type. Accuracy, near-miss distances, per-application accuracy and the perception
ceiling are CV findings and are not claimed in the DM paper. They remain in the repository as
code and generated artifacts, available to the CV paper and cited by neither.

The DM contribution is the failure analysis: an interpretable CART over pre-grounding request
features, validated with application-grouped folds, reported against the base rate it must beat
and against a score-only threshold fitted on the same folds.

The documentation rewrite is held until the DM paper's section structure is agreed. Until then
`docs/research/combined_paper_outline.md`, `docs/overview/completion_criteria.md` and the README
keep their current wording.

## Consequences

- **The labels are the baseline's own outcomes.** The DM task is "predict whether this baseline
  fails on this request", not "predict whether a request is intrinsically hard". The paper has to
  say so in the data section, because `score`, the strongest feature, is the baseline grading
  itself.
- **The score-only comparison moves into Results.** It is the measurement that decides what the
  tree contributes, not an appendix check.
- **The perception ceiling is out of scope for the DM claims.** It explains why icons fail; it
  does not support a claim about the predictability of failure.
- **The combined outline becomes a source, not a target.** Its CV sections supply the dataset
  description and the CV paper's starting point; its DM sections are the DM paper's draft.
- **The 18.9% figure leaves the results narrative.** It survives as the corpus's outcome
  distribution, which is what the base failure rate already states.
- **ADR 0009's CART mandate stands** and is now the paper's central method rather than one half
  of a combined contribution.

## Alternatives Considered

- **Keep the integrated narrative ([ADR 0010](0010_integrated_study_narrative.md)).** Rejected by
  the owner: the two submissions are separate, and one paper spanning both courses would defend
  neither contribution on its own terms.
- **Keep the accuracy and near-miss tables as background results in the DM paper.** Rejected by
  the owner: a background result invites a reviewer to grade the vision work, which blurs the
  contribution boundary the split exists to draw.
- **Move the CV paper into this repository now, in its own directory.** Deferred: no CV writing is
  starting yet, and a second paper directory would change the repository's layout before the DM
  structure is settled.
- **Delete the CV analysis from the repository.** Rejected: the ceiling measurement is what
  explains the icon failures, and deleting it would discard evidence the CV paper needs.

## Revision Notes

- 2026-12-04 — Accepted by the project owner: DM-only paper here, CV separate, CV material limited
  to dataset description, documentation rewrite deferred until the DM structure is agreed.
- 2026-12-06 — Documentation hold released by [ADR 0012](0012_feature_group_ablation.md): the DM
  paper's eight sections exist in `tex/paper/content/`. The feature definition "pre-grounding
  request features" is superseded in part by ADR 0012: every feature predates knowledge of the
  target box, and matcher outputs are features. The rest of the decision above is unchanged.
