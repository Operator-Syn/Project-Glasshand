# Scope and Completion Criteria

**Status:** Current — the definition of finished for this project. It states what the finished
deliverable must contain and the conditions under which the research can be called done. It does not
plan future work; anything absent here is out of scope, not pending. The analysis it defines is the
one [Architecture Decision Record (ADR) 0012](../decisions/0012_feature_group_ablation.md) records.

## What "finished" means

One submitted Data Mining paper ([ADR 0011](../decisions/0011_data_mining_paper_scope.md)) reporting
a failure analysis of a static-screenshot grounding baseline, supported by evidence that is already
produced and reproducible from the repository. The classification and regression tree (CART) is the
method and is mandatory ([ADR 0009](../decisions/0009_december_baseline_scope.md)). The project is finished when that paper
can be read and audited by someone with the code, the corpus and no access to the author — not when
every capability ever imagined has been built.

## Deliverables

| Artifact | Where | Complete when |
|---|---|---|
| Paper | `tex/paper/` | Abstract and Sections 1-8 in `content/`, built by `make` with `make check` passing; every number a macro in `config/` (evidence rule 1), not typed in the text; references cited |
| Exploratory data analysis (EDA) record | `runs/eda/` | Executed notebook plus HTML and PDF exports; kernel restarted and run all clean |
| Grounding record | `runs/grounding/` | `records_all.jsonl` for all 1,020 requests — the labels every model is fitted on — its executed notebook, and `results_summary.md` |
| Ablation record | `notebooks/01-grounding-cart.ipynb`, `tex/paper/config/` | The ablation that `tex/paper/content/04-method.tex` defines and `05-results.tex` reports, computed by `isdm.dm.ablation` and `isdm.dm.inference.scored_inference` and written into `config/` by `scripts/export_paper_constants.py` |
| Decks | `presentation/pitch/`, `presentation/eda/` | Both pass `check.py`; the EDA deck's numbers agree with the paper |
| Reproducible package | `src/`, `tests/`, `pyproject.toml`, `uv.lock` | `uv run pytest` green; a fresh clone can regenerate the headline numbers |

Grounding outcome tables — strict point-in-box accuracy overall, per target type and per
application, and near-miss rates — are Computer Vision artifacts. They stay in `runs/grounding/` and
are not a deliverable of this paper ([ADR 0011](../decisions/0011_data_mining_paper_scope.md)).

## Evidence rules

A reported number is finished evidence only when all four hold:

1. It is written by a committed script or notebook, not typed by hand: in the paper, a macro that
   `scripts/export_paper_constants.py` generates into `tex/paper/config/` from
   `runs/grounding/records_all.jsonl` and the analysis settings in `src/isdm/dm/inference.py`. The
   one exception is `tex/paper/config/corpus-facts.tex`, which holds two corpus counts from the EDA,
   `\nDuplicatePairs` and `\nDistinctContents`: the executed EDA notebook computes them, and they
   are copied into that file by hand when its result changes (`tex/paper/README.md`).
2. The computation that produces it is the one the executed notebook runs: the notebook, the paper
   exporter and `scripts/summarize_grounding.py` call the same `isdm.dm.inference.scored_inference`.
3. Its denominator is stated with it, and is the full 1,020-request corpus or a subset of it that
   the paper defines. The 300-request pilot may appear only as a stated secondary check.
4. Every feature predates knowledge of the target box. No ground-truth geometry enters a reported
   model, and no feature is described as available before the baseline runs: the matcher outputs
   exist only after it has.

## Claims in scope

- Refusal as a deterministic function of the matcher's score, separated as definitional rather than
  predicted, and what raising the acceptance threshold buys in risk and coverage.
- What each of the three feature groups that `03-data.tex` defines adds to one fixed CART learner,
  under the comparison `04-method.tex` designs and stop conditions 5 and 6 bound.
- The target type's gain against both the score tree and the score threshold.
- The fitted `score+type+request` tree, printed as the learner exports it.
- Corpus description: the label distribution, the base failure rate, the request counts per target
  type, the byte-identical screenshot pairs and the resolution/application confound.

## Claims refused

Stating any of these makes the paper wrong, not merely ambitious:

- A framework, a model-agnostic boundary, or interchangeable decision models.
- Live capture, action execution, visual verification, or a closed loop.
- A resolution effect: 15 of 17 applications were captured at one resolution.
- Comparison with a published state of the art, including the numeric coincidence with 18.9%.
- A CART finding that attributes failure to a cause beyond the matcher's own confidence, unless the
  score-threshold comparison in stop condition 6 supports it.
- Describing any model as calibrated. No reliability curve or Brier score has been computed.
- Any capability, dataset count, or result that is not in `docs/` or `runs/`.

## Stop conditions

The research can be called finished when every item holds:

1. Every claim in the results section traces to a generated macro or table in `tex/paper/config/`
   and to the notebook cell that runs the same computation.
2. Every arm is reported against the base rate it has to beat, with accuracy, balanced accuracy,
   macro F1 and the area under the receiver operating characteristic curve (ROC-AUC) together as
   fold mean and standard deviation, and the accuracy cost of balanced class weights is stated. A
   bare accuracy figure above a lopsided base rate is not a
   result.
3. Grouped cross-validation by application is stated wherever a CART metric appears, including the
   fallback used when `StratifiedGroupKFold` could not be applied.
4. The reported tree matches the fitted tree: the paper prints the learner's own export, split
   counts come from that tree, and no rule is described in prose the model cannot produce. Neither
   split counts nor importances are read as what a feature is worth.
5. Refusals are separated before any feature claim: the full target is reported and read against
   fold spread, but claims about feature groups are tested on the scored target. The target type is
   labelled annotation metadata wherever it carries a gain, and no model is presented as a
   calibrated deployment model.
6. Every contrast a claim rests on is a paired difference on the same folds with its Nadeau–Bengio
   corrected interval; where the paper also gives the application-level bootstrap for it, the claim
   is bounded by the wider of the two. If the paper claims that the tree identifies conditions
   beyond the matcher's own confidence, it also reports a score-only threshold fitted on the same
   application-grouped folds. Equivalence is claimed only where the wider interval lies inside the
   pre-stated equivalence margin; elsewhere the paper reports the bound that interval supports. The
   design is the paper's (`04-method.tex`, Metrics and paired differences). Literature justifies the
   method class; only a comparison justifies an added-signal claim.
7. The limitations section covers: labels from one baseline on one benchmark and one operating
   system; `score` as the matcher's self-assessment rather than independent evidence; the target
   type as annotation metadata that is not predicted; that text anchoring cannot reach a target
   carrying no text, stated as the label counts for icon targets and not as a perception-ceiling
   measurement ([ADR 0011](../decisions/0011_data_mining_paper_scope.md)); balanced class weights
   placing accuracy below the base rate; the fold count, one seed and the equivalence margin; one
   learner at one capacity; screen area as a partial proxy for application under the resolution
   confound; no precision-recall curve and no calibration; split selection bias and the single
   annotator set; and strict point-in-box.
8. Related work cites interpretable failure analysis, tree induction versus linear models, and
   evaluation under imbalance, and the grounding benchmark is cited where the corpus is introduced —
   each read, not merely listed.
9. The paper meets the submission's format and length, and an adviser has read a full draft.
10. The decks and the paper agree on every number they share.
11. A fresh clone reproduces the headline result by following `notebooks/README.md`.

Items 1-10 are about the document. Item 11 is about the repository. Passing one without the other is
not completion.

## What does not block completion

Live capture, perception beyond optical character recognition (OCR), model integration, execution and verification are out of scope
([ADR 0009](../decisions/0009_december_baseline_scope.md)). Their absence is a boundary the paper
states, not a gap the paper apologizes for. No phase needs to be marked complete for the paper to
ship.

## Related

- [Project definition](project.md)
- [Integrated study outline](../research/combined_paper_outline.md) — a source, not the paper's
  structure ([ADR 0011](../decisions/0011_data_mining_paper_scope.md))
- [ADR 0009 — December baseline scope](../decisions/0009_december_baseline_scope.md)
- [ADR 0010 — One integrated study](../decisions/0010_integrated_study_narrative.md), superseded by ADR 0011
- [ADR 0011 — This paper is the data-mining study](../decisions/0011_data_mining_paper_scope.md)
- [ADR 0012 — The data-mining analysis is a feature-group ablation](../decisions/0012_feature_group_ablation.md)
- [Reproducibility requirements](../experiments/reproducibility.md)
