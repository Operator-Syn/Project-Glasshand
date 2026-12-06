# 0013 — JSON Lines and pandas for the Analysis Layer

**Status:** Accepted
**Date:** 2026-12-06
**Supersedes:** [Architecture Decision Record (ADR) 0008](0008_duckdb_parquet.md)

## Context

[ADR 0008](0008_duckdb_parquet.md) kept JSON Lines (JSONL) as the source of truth for run records
and chose DuckDB for query and feature assembly, Parquet for derived analysis tables, Arrow
inter-process communication (IPC) as an in-memory handoff and one Tom's Obvious Minimal Language
(TOML) file per experiment. Only the JSONL part was built:

- `pyproject.toml` declares no DuckDB, Parquet or Arrow dependency, and `uv.lock` contains no
  `duckdb` or `pyarrow` package. Its `arrow` package is a date library that `isoduration` pulls in,
  not Apache Arrow.
- No file under `src/`, `scripts/`, `tests/` or `notebooks/` mentions DuckDB, Parquet or pyarrow,
  and the repository holds no `.parquet` or `.duckdb` file.
- The records are read by `isdm.dm.features.load_records`, which parses a JSONL file line by line
  into a pandas `DataFrame` (`src/isdm/dm/features.py`), and the models are fitted with
  scikit-learn on that frame.
- The pitch deck already states that DuckDB and Parquet "were planned for the analysis layer and
  are not used".

An Accepted record that describes a layer the repository does not have tells a reader to look for
code that does not exist.

## Decision

The analysis layer is the JSONL record file, read into pandas and passed to scikit-learn. DuckDB,
Parquet, Arrow IPC and per-experiment TOML files are not adopted, and ADR 0008 is superseded by this
record. Carried forward from ADR 0008: JSONL as the source of truth; the rule that images stay as
files under `data/` and records refer to them by relative path (the records hold `img_filename`;
the code does not store a SHA-256 in them, so that part of ADR 0008's image rule is not carried
forward as built); and the retention rules for raw frames, records and metadata, and model
artifacts, unchanged. Nothing else in ADR 0008 is carried forward.

## Consequences

- The paper exporter, `scripts/summarize_grounding.py` and `notebooks/01-grounding-cart.ipynb` read
  the records through one loader, `isdm.dm.features.load_records`; there is no second query path
  whose output has to match it.
- ADR 0008's open question, whether DuckDB over JSONL stays fast enough as the corpus grows, no
  longer applies.
- Adding DuckDB or Parquet later needs a new record and a declared dependency.

## Alternatives Considered

- **Keep ADR 0008 Accepted as an unbuilt plan.** Rejected: an Accepted record is binding, and this
  one describes a query engine and table format the code never used.
- **Build the DuckDB and Parquet layer now.** Not adopted: the analysis reads one JSONL file and
  fits its models in pandas and scikit-learn, and the layer would add a dependency without changing
  a result.

## Revision Notes

- 2026-12-06 — Recorded to match the repository as built; ADR 0008 marked Superseded.
