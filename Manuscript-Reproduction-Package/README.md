# Manuscript Reproduction Package

This package contains two separate reproducibility components supporting
the evaluation reported in the ACM TOSEM manuscript:

* Human-Oriented, Constraint-Grounded Canonical Contract Specifications
  for Smart-Contract Generation.

The components preserve distinct source snapshots and evidence histories.
They must not be interpreted as one experiment or one software snapshot.

## Contents

### 1. Scalability reproduction

`scalability-reproduction/` contains:

- The original scalability benchmark source.
- The historical aggregation script.
- Ten archived raw benchmark-run CSV files.
- The reproduced aggregate CSV.
- The recorded benchmark environment.

The benchmark measurements were collected in September 2026.
The aggregation script was committed later, in October 2026, and was
used to reproduce the aggregate statistics from the archived raw runs.

### 2. Regression tests

`regression-tests/` contains:

- The prototype source files.
- The corresponding test suite.
- The CRCF contract-specification fixture required by the tests.
- The test environment record.

The source and test snapshot is commit
`2dc126306ff4e7f3bfb419790eaacf79d83fd4a1` (2 December 2026).

Verification in Python 3.12.3 with pytest 9.2.0:

    30 tests collected
    30 passed
    0 failed

Run the regression suite from the `regression-tests/` directory:

    python -m pytest prototype/tests/ -v

## Important scope distinctions

The September scalability measurements and December regression-test
snapshot are separate evidence components.

The December regression-test snapshot is not the source snapshot used
to collect the September benchmark measurements.

The scalability workload uses synthetic specification variants
constructed from fixed extension bundles. It is not a collection of
independently authored contracts and does not establish asymptotic
complexity or hardware-independent performance.

The recorded benchmark environment did not isolate the machine or
control CPU frequency. The reported timings should therefore be
interpreted as environment-bound measurements.

The regression tests establish the behaviour covered by the included
tests and fixtures. They do not, by themselves, establish unrestricted
legal compliance or correctness for arbitrary contracts.

## Reproduction and interpretation

Consult the README in each component directory for its specific
contents, provenance, and reproduction procedure. Consult
`PROVENANCE.md` for the source commits, chronology, and evidence
limitations.

The aggregate CSV is preserved as generated from the archived raw
runs. Small differences of approximately 0.01 microseconds between
some displayed confidence-interval endpoints and the manuscript table
can arise from display-level rounding or transcription. The archived
aggregate has not been edited to force agreement with the manuscript.

