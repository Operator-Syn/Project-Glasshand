# Data-mining reference set

**Status:** Triaged 2026-12-04. Nineteen core references plus six additions, twenty-five in total,
mapped to the sections of the data-mining paper defined by
[ADR 0011](../decisions/0011_data_mining_paper_scope.md). No reference here has been read in full
yet; this file records selection and what each one is expected to support, not summaries.

The corpus lives in [`../literature/`](../literature/INDEX.md): 69 PDFs across five clusters, six of
them added by this triage. Every reference in this set is backed by a PDF held in the repository.

## The core set

These twenty carry the paper. The section column means "this is where the claim needs a citation".

| # | Reference | Section | What it supports |
|---|---|---|---|
| 1 | Li et al. (2025), ScreenSpot-Pro | Data | Provenance of the 1,020-request Windows subset. Cite the dataset, not the benchmark's 18.9% best-model figure. |
| 2 | Jandial et al. (2026), Do GUI Grounders Truly Understand UI Elements? | Introduction | Benchmarks skew to web and mobile and under-cover Windows desktop applications. |
| 3 | Ettifouri et al. (2025), Visual Grounding for Desktop GUIs | Introduction | The OCR-anchored desktop baseline family whose failures this paper models. |
| 4 | Zheng et al. (2024), SeeAct | Introduction | Grounding is isolable from task success, which is the premise for treating the grounding outcome as the dependent variable. |
| 5 | Nushi, Kamar & Horvitz (2018), Pandora | Related work: interpretable failure analysis | The closest precedent: shallow, deliberately interpretable trees that describe the conditions of system failure. |
| 6 | Singla et al. (2021), Failures via Robust Feature Extraction | Related work: interpretable failure analysis | Depth-limited trees for failure prediction, and a criterion for whether a tree explains rather than classifies. |
| 7 | Rudin (2019), Stop Explaining Black Box Models | Related work: interpretable failure analysis | Why an inherently interpretable model, not post-hoc attribution of an opaque one. |
| 8 | Ribeiro et al. (2020), CheckList | Related work: interpretable failure analysis | Failures characterised by the conditions that trigger them rather than by one error rate. |
| 9 | Perlich, Provost & Simonoff (2003), Tree Induction vs Logistic Regression | Related work: tree vs linear | Learning-curve evidence for when trees beat logistic regression and when they do not. |
| 10 | Holte (1993), Very Simple Classification Rules | Related work: tree vs linear | The published template for benchmarking a one-rule learner against a fuller model. |
| 11 | Grinsztajn et al. (2022), Why do tree-based models still outperform deep learning on tabular data? | Related work: tree vs linear | Tree-based learners on small heterogeneous tabular inputs. |
| 12 | Saito & Rehmsmeier (2015), Precision-Recall on Imbalanced Data | Related work: evaluation and imbalance | Accuracy and ROC-AUC mislead under class imbalance. |
| 13 | Brodersen et al. (2010), Balanced Accuracy | Related work: evaluation and imbalance | Defines balanced accuracy and its constant-majority failure mode. |
| 14 | Loh (2011), Classification and Regression Trees | Method | Induction, depth and leaf-size control. |
| 15 | Kapoor & Narayanan (2023), Leakage and Reproducibility | Method | Random splits leak across related records; justifies application-grouped folds. |
| 16 | Roberts et al. (2017), Cross-validation Strategies | Method | Grouping folds by the hierarchical unit when observations within it are dependent. |
| 17 | Geifman & El-Yaniv (2017), Selective Classification | Results | The formal name for a single-threshold accept/reject rule: the score-only baseline. |
| 18 | Niculescu-Mizil & Caruana (2005), Predicting Good Probabilities | Limitations | Single decision trees are weak probability estimators; the warrant for refusing "calibrated". |
| 19 | Liao et al. (2020), Questioning the AI | Discussion | Who reads the rules and at what granularity, rather than assuming any explanation helps. |

Supporting but not load-bearing: Gebru et al. (2021) for documenting the release-derived corpus,
Artstein & Poesio (2008) for the agreement test this study cannot run, Northcutt et al. (2021) for the
label-error caveat. Recent sources added alongside the foundational works are Hancock et al. (2023)
and Gaudreault & Branco (2024) for evaluation under class imbalance; Richardson et al. (2024) for the
counterpoint on ROC-AUC; Costa & Pedreira (2023) and Grinsztajn et al. (2022) for tree-based models;
Ribeiro & Lundberg (2022) for behavioural testing; Alangari et al. (2023) for interpretability
evaluation; and Traub et al. (2024) for selective-classifier evaluation. Chamma et al. (2023) supports
the conditional-permutation alternative named in the limitations.

## Added by this triage

Six PDFs fetched and title-verified. All were checked against publisher records, Crossref, PubMed,
ACM DL or JMLR.

| Reference | Venue | File | What it supports |
|---|---|---|---|
| Dietterich (1998) | Neural Computation 10(7):1895-1923 | `05-evaluation-methods/dietterich1998_approximate-statistical-tests.pdf` | Any sentence of the form "model A beats model B on these folds". 5x2 CV and McNemar are the tests with acceptable type I error. |
| Esposito, Malerba & Semeraro (1997) | IEEE TPAMI 19(5):476-491 | `04-interpretable-failure/esposito1997_pruning-decision-trees.pdf` | Depth and leaf-size control versus post-pruning; pruning does not generally hurt accuracy. |
| Lakkaraju, Bach & Leskovec (2016) | KDD 2016:1675-1684 | `04-interpretable-failure/lakkaraju2016_interpretable-decision-sets.pdf` | Rule sets as the interpretable family beside a tree, if a reviewer asks why CART. |
| Fisher, Rudin & Dominici (2019) | JMLR 20(177):1-81 | `04-interpretable-failure/fisher2019_model-class-reliance.pdf` | Permutation importance as the alternative to impurity importance. |
| Strobl et al. (2007) | BMC Bioinformatics 8:25 | `04-interpretable-failure/strobl2007_variable-importance-bias.pdf` | Gini importance favours high-cardinality features — directly relevant to the 17-level `application` column. |
| Lundberg & Lee (2017) | NeurIPS 30:4765-4774 | `05-evaluation-methods/lundberg2017_shap.pdf` | The post-hoc attribution route the paper rejects in favour of an interpretable model. |

### Corrections found while verifying

- **Esposito et al.** — Crossref and Semantic Scholar list a fourth author, "J. Kay". The paper has
  three authors; "J. Kay" is a separate comment on the paper printed in the same issue. Do not credit
  him.
- **Lundberg & Lee** — pages are 4765-4774, not 4768-4777.
- **Fisher et al.** — the published title continues past "Many are Useful" with the subtitle
  "Learning a Variable's Importance by Studying an Entire Class of Prediction Models Simultaneously".
- **He & Garcia** — the second author's full name is Edwardo A. Garcia; "E. A. Garcia" is the
  initials-only form Crossref returns.

### Removed for lack of a copy

Two candidates were dropped from the set rather than carried as DOI-only entries, so that every
reference here is one the repository can show.

- **He & Garcia (2009), IEEE TKDE 21(9):1263-1284.** No legal copy exists to fetch. Unpaywall
  returns `is_oa: false` and `oa_status: closed`; OpenAlex agrees and lists only the IEEE landing
  page and two CiteSeerX records it also marks as not open access. He's URI faculty page lists the
  paper without a file and DigitalCommons@URI holds other He papers but not this one. The imbalance
  argument is carried instead by Saito & Rehmsmeier (12) and Brodersen et al. (13), which the paper
  actually reads.
- **Varma & Simon (2006), BMC Bioinformatics 7:91.** CC BY, so a legal copy should exist, but PMC,
  BMC's counter endpoint, Europe PMC, the Springer mirror and the NCBI/pmc path all returned HTML
  from this machine. Not held, so not cited. Nested-fold tuning is covered by Roberts et al. (16)
  and Kapoor & Narayanan (15) instead.

## Deliberately excluded

Forty-four of the original 63 references are now out of scope, in four groups.

- **Grounding models and architectures** — SeeClick, OS-ATLAS, UGround, ShowUI, Ferret-UI, GUI-Actor,
  OmniParser, Scaling Computer-Use Grounding, Screen Parsing, Rico, VINS, Screen2Vec. These support
  CV claims (architectures, representations, dataset lineage) that the DM paper does not make.
- **OCR and detection internals** — EAST, CRAFT, PP-OCR, the scene-text survey, MixNet, Screen
  Recognition, Tesseract, the OCR-resolution study, TextZoom, SAHI, the sliced-inference paper, the
  cascaded zoom-in detector. These explain why the baseline fails; they do not support a claim about
  predicting failure. Two of them (PP-OCR, Tesseract) may return as a one-line method footnote
  naming the baseline's engines.
- **Agent benchmarks and surveys** — OSWorld, Windows Agent Arena, CogAgent, UI-TARS, and the two GUI
  agent surveys. End-to-end task success is outside this paper's scope, and the framing claim is
  carried by SeeAct.
- **Grounding metrics and error taxonomies** — metric pitfalls, logit sharpness, GUI-Primitives,
  ConClick, Kumar's uncertainty benchmark, Right Click Wrong Box, the CoNLL label-error study, the
  Brier score, and the calibration survey. These are CV or metric-audit references; the DM paper's
  validity argument runs through its own base-rate and score-only comparisons.

Two exclusions are judgement calls rather than scope calls. **Chen et al. (2004)**, failure diagnosis
with decision trees, is genuine lineage but redundant beside Nushi et al. and Singla et al.
**Hutchinson et al. (2022)** is relevant in spirit to construct validity, but the paper's concrete
argument does not need a general citation for it.

## Still open

1. **No reference yet for the model-family comparison.** The planned CART / one-rule / logistic
   comparison needs Holte for the one-rule family and Perlich for tree-versus-linear, but nothing
   yet on how to compare three model families fairly on one small dataset beyond Dietterich's tests.
2. **No reference on rule extraction from a fitted tree.** If the paper prints `export_text` rules and
   calls them an explanation, that deserves a citation beyond Rudin.
3. **Reading status.** Nothing in this set has been read in full. The paper's related-work section
   cannot be drafted until at least the twenty core references have been read, which
   [`../references/README.md`](README.md) requires before any of them is cited.
