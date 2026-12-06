# Reproducibility Requirements

**Status:** Partially implemented. The static OCR grounding run and the CART failure analysis store
request-level records as JSONL under `runs/`, and every number in the integrated study traces back to
them. The capture, execution, and verification record groups below have no records yet, and the
DuckDB/Parquet layer of [ADR 0008](../decisions/0008_duckdb_parquet.md) was not adopted: records are JSONL read into pandas ([ADR 0013](../decisions/0013_jsonl_pandas_analysis_layer.md)).

## Principle

Any number reported from an experiment must be reconstructable from stored records. If a claim cannot be traced to a run record and its inputs, it does not go in a report.

## Minimum Record Contents

| Group | Fields | Why it is needed |
|---|---|---|
| Identity | Run id, episode id, timestamp, operator. | Distinguishes records and supports audit. |
| Code state | Repository revision or content hash of the executing code. | Identifies what produced the result. |
| Configuration | Full experiment configuration, not a diff against defaults. | Defaults change; records must not. |
| Environment | OS build, display configuration, DPI scale, monitor layout, relevant runtime versions. | Capture geometry depends on it. |
| Model | Adapter identity, model id and version, parameters, prompt serialization. | Decision behavior depends on it. |
| Inputs | Frame references or hashes, task instructions, dataset version. | Defines what was perceived. |
| Outputs | Candidate elements, recognized text, grounded targets, action proposals, raw model responses. | Allows re-scoring without re-running. |
| Execution | Injected actions, timings, target coordinates, window focus. | Explains what actually happened. |
| Verification | Expected change, observed change, verdict. | Defines success. |
| Metrics | Metric names, values, and computation version. | Makes aggregates traceable. |
| Failures | Typed error, message, and stage. | Prevents silent drops. |

## Storage Boundaries

| Location | Holds | Does not hold |
|---|---|---|
| `data/` | Source images, annotations, dataset versions. | Run outputs. |
| `runs/` | Every generated artifact: executed notebooks, JSONL request records, result tables, figures, OCR cache. Git-ignored. | Source inputs. |

`runs/` is the evidence store as much as the artifact store. The reported grounding numbers and CART
metrics are computed from `runs/grounding/records_all.jsonl`, so the directory is cited by results
rather than treated as disposable scratch — and because it is git-ignored, a fresh clone carries no
evidence and must regenerate it by re-running the runner.

No directory is kept alive by a placeholder file; each is created when something first writes into
it. `results/` and `models/` are not used: derived tables and figures live under `runs/`.

## Record Format and Retention

**Status:** [ADR 0013](../decisions/0013_jsonl_pandas_analysis_layer.md) governs, and it supersedes [ADR 0008](../decisions/0008_duckdb_parquet.md). The table states what the repository does.

| Concern | As built | Reason |
|---|---|---|
| Run records | JSONL, one object per request, under `runs/`, read into pandas by `isdm.dm.features.load_records`. | Human-inspectable, streamable, avoids schema migration, and stays diff-friendly. |
| Image storage | Files under `data/`, referenced by relative path (`img_filename`). Records store no SHA-256; the exploratory data analysis hashes images only to find duplicates. | Records stay small. |
| Raw frames | Keep for runs cited by published results; prune exploratory frames after derived metrics are verified, recording the deletion. | Evidence is preserved where it matters without unbounded growth. |
| Records and metadata | Keep indefinitely. | They are small and form the audit trail. |
| Model artifacts | Keep only versions referenced by a result. | Weights are large and reproducible from their identifier. |

DuckDB, Parquet, Arrow IPC, per-experiment TOML files and a SQLite lookup index were not built; see [ADR 0013](../decisions/0013_jsonl_pandas_analysis_layer.md). Schema changes must be additive or recorded as a new decision.

## Immutability

- Records are append-only. A correction is a new record that references the one it corrects.
- Re-running an experiment never overwrites an existing record.
- Deletion requires an explicit, recorded reason.

## Known Limits

- Non-deterministic models cannot be replayed exactly. Records must state the determinism status rather than claim exact reproduction.
- Hosted models can change without notice; version identifiers and timestamps are part of the evidence.
- Screenshots can contain personal information. Redaction policy is undefined.

## Open Questions

1. How are large image sets referenced without duplicating them per run?
2. Does pruning exploratory raw frames conflict with later re-analysis?
3. How is personal information redacted, and does redaction destroy evidence?
4. What tolerance counts as a successful reproduction?

## Related

- [Components](../architecture/components.md)
- [Evaluation questions](evaluation_questions.md)
- [ADR 0013 — JSON Lines and pandas for the analysis layer](../decisions/0013_jsonl_pandas_analysis_layer.md), which supersedes [ADR 0008 — DuckDB and Parquet for the analysis layer](../decisions/0008_duckdb_parquet.md)
- [Phase 02 — Research design](../timeline/phases/02_research_design.md)
- [Phase 09 — Experimental evaluation](../timeline/phases/09_experimental_evaluation.md)
