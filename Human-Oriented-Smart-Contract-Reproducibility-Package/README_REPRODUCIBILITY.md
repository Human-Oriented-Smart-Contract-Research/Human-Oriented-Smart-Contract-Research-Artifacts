# Human-Oriented Smart-Contract Research — Reproducibility Package

Package date: 2026-12-02; packaging-layout correction: 2026-12-19.

## Contents

- `raw_runs/tosem-v2-20261201-r01` through `raw_runs/tosem-v2-20261201-r10`: complete original run archives. Directory names match each run's `run_summary.json` `run_id`.
- `aggregation/`: archived aggregate estimates, paired growth ratios, and original aggregation metadata.
- `source_snapshot/experiments/scalability_v2/`: benchmark scripts, workload generator, aggregator, tests, protocol, workload design, and experimental report.
- `source_snapshot/prototype/`: prototype source and tests.
- `GIT_PROVENANCE.json`: branch, base revision, and captured working-tree status.
- `SHA256SUMS.txt`: SHA-256 checksums for package files (excluding the checksum file itself).

## Reproduction

From the extracted package root, using Python 3.12 or a compatible Python environment:

```bash
python source_snapshot/experiments/scalability_v2/aggregate_benchmarks.py \
  --results-root raw_runs \
  --run-ids tosem-v2-20261201-r01,tosem-v2-20261201-r02,tosem-v2-20261201-r03,tosem-v2-20261201-r04,tosem-v2-20261201-r05,tosem-v2-20261201-r06,tosem-v2-20261201-r07,tosem-v2-20261201-r08,tosem-v2-20261201-r09,tosem-v2-20261201-r10 \
  --output ./reproduced_aggregation
```

The output directory must not already exist. The command operates on the archived raw runs and the archived aggregator; it does not rerun benchmark measurements.

## Run protocol

Each independent run contains 15 workloads and 4 operations, giving 60 workload-operation combinations. Each combination has 10 warmups and 100 measured iterations, for 6,000 measured observations per run. Ten separate process executions constitute the independent replication units.

For each workload-operation combination, the primary estimate is the median of the ten independent run-level medians. Its 95% confidence interval is calculated using a percentile bootstrap with 10,000 replicates, resampling the ten run-level medians. The 2.5th and 97.5th percentiles are calculated using linear interpolation (Type 7 quantiles).

Paired growth ratios are calculated within corresponding runs before aggregation. Their median and 95% bootstrap confidence intervals preserve the pairing between runs.

## Scope boundaries

The measured operations are canonical serialization, structural validation, legal validation, and Python-side Solidity source generation.

This package does not establish Solidity compilation, contract execution, deployment, gas consumption, statutory validity, or asymptotic complexity. Legal validation uses a fixed set of five predicates; this is not a legal-rule-count scalability experiment.

## Provenance

Historical source branch (provenance only): `tosem-rq2-v2-processing-scalability`
Captured V2 HEAD: d20bdd2e683d04355cc868c70196ec315ded62f9

The original repository, raw run directories, and aggregation directory were copied, not moved. No paper source files were modified by packaging.
