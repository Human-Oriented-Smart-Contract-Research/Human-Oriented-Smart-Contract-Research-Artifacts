# Provenance and Evidence Boundaries

This document records the origin of the two evidence components in
this reproduction package.

## A. Scalability benchmark evidence

### Benchmark source

File:

`scalability-reproduction/source/run_scalability_benchmark.py`

Original source commit:

`0596bb8c26ec4b38fd37a1af5995078315e0d478`

Commit date: 12 September 2026

SHA-256:

`ff2fe88c46fae29700f4be2e63e79261d1a7e59885c099211943a9f4520983eb`

The benchmark source has been preserved from the identified historical
revision.

### Recorded environment

File:

`scalability-reproduction/experiment_environment_round2.txt`

The environment record identifies the original benchmark environment
and records:

- Python 3.12.3
- CPython
- Linux x86_64
- 10 warm-up executions
- 100 measured executions per run
- 10 recorded runs
- 5 specification variants

The recorded environment identifies commit
`e84267aad05b0bccd67dfce8c65a6d0a6df52420` as the benchmark
execution revision.

### Raw benchmark runs

The ten files in `scalability-reproduction/raw_runs/` are the
zero-padded run files added in commit:

`91d913b719686d67522af1ecfcdea910d846fa31`

Commit date: 28 September 2026

These are the archived raw CSVs used for the reproduction in this
package. Older unpadded run files are intentionally excluded.

### Aggregation source

File:

`scalability-reproduction/source/aggregate_scalability_results.py`

Historical aggregation commit:

`d20bdd2e683d04355cc868c70196ec315ded62f9`

Commit date: 18 October 2026

SHA-256:

`da8aaca71d9ea25d00f977ddf8c8202eb725895b2343171e50868a7834fa799d`

The aggregation script was committed after the September benchmark
runs. It is therefore an aggregation/reproduction artifact, not a
script claimed to have been present at benchmark execution time.

### Aggregation method

The aggregate reports the arithmetic mean of the ten run-level
medians. The confidence intervals are two-sided 95% Student's t
intervals with 9 degrees of freedom.

The generated result is preserved at:

`scalability-reproduction/aggregated/scalability_summary.csv`

Its SHA-256 is:

`1ba0fa19b11ed6fde5513237172fac3999c7e05f5f87b0dbbaab35c6f54758ad`

The aggregate has not been manually edited to match displayed
manuscript endpoints. A few confidence-interval endpoints differ
from the displayed manuscript values by approximately 0.01
microseconds. The generated CSV is retained as the output of the
archived aggregation procedure.

### Workload and interpretation limits

The five workload sizes contain 88, 188, 338, 588, and 1,088
specification elements. They were constructed by adding fixed
extension bundles to a base specification.

The workload is synthetic and uses a fixed bundle composition.
It does not represent independently authored contracts. These
measurements should not be interpreted as an asymptotic complexity
proof or as hardware-independent performance guarantees.

The recorded environment did not isolate the machine or control
CPU frequency. Results are environment-bound.

## B. Regression-test evidence

### Source snapshot

The files under `regression-tests/prototype/` and the fixture under
`regression-tests/data/` are from commit:

`2dc126306ff4e7f3bfb419790eaacf79d83fd4a1`

Snapshot date: 2 December 2026

The required fixture is:

`data/crcf/crcf_contract_spec.json`

It is included because the Solidity generator resolves this path
relative to the regression project root.

### Verification

Environment:

- Python 3.12.3
- pytest 9.2.0
- Linux x86_64

Command, run from the `regression-tests/` directory:

    python -m pytest prototype/tests/ -v

Observed result:

    30 tests collected
    30 passed
    0 failed

The test result applies to the included December source snapshot,
tests, fixture, and recorded environment.

It does not establish that this December snapshot was used to
collect the September scalability measurements.

## C. Evidence separation

The scalability and regression components have different dates,
source revisions, and purposes:

| Component | Evidence date | Source revision | Purpose |
|---|---|---|---|
| Scalability benchmark | September 2026 | `e84267a` execution revision; benchmark source from `0596bb8` | Performance measurements |
| Scalability aggregation | October 2026 | `d20bdd2` | Reproduce aggregate statistics from archived runs |
| Regression tests | December 2026 | `2dc1263` | Verify included prototype behaviours and seeded cases |

These components are provided together for convenient access, not
to imply that they were executed as a single contemporaneous
experiment.

