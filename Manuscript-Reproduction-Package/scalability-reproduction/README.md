# Scalability Reproduction

This directory preserves the benchmark source, ten archived raw
benchmark runs, the historical aggregation script, the generated
aggregate CSV, and the recorded benchmark environment.

## Files

- `source/run_scalability_benchmark.py` — benchmark implementation.
- `source/aggregate_scalability_results.py` — historical aggregation
  implementation.
- `raw_runs/` — ten archived raw CSV files, run01 through run10.
- `aggregated/scalability_summary.csv` — reproduced aggregate output.
- `experiment_environment_round2.txt` — recorded benchmark environment.

## Provenance chronology

The benchmark source is from September 2026. The raw run files were
archived in the repository in September 2026. The aggregation script
was committed in October 2026.

The aggregation script is therefore a later reproduction artifact;
it is not represented as having been available when the measurements
were collected.

See the top-level `PROVENANCE.md` for commit identifiers and hashes.

## Aggregate statistics

For each workload size and operation, the aggregate uses the
arithmetic mean of the ten run-level medians. The confidence interval
is a two-sided 95% Student's t interval with 9 degrees of freedom.

The generated CSV is retained without manually adjusting its values
to match manuscript display rounding.

## Re-running the aggregation

The historical aggregation script expects the repository-relative
input/output layout used by the original project. The following
commands create that layout in a temporary directory and run the
packaged historical script without modifying this package:

    PACKAGE="$(pwd)"
    WORK="$(mktemp -d)"

    mkdir -p "$WORK/experiments" "$WORK/results/scalability"

    cp "$PACKAGE/source/aggregate_scalability_results.py" \
       "$WORK/experiments/aggregate_scalability_results.py"

    cp "$PACKAGE/raw_runs/"*.csv "$WORK/results/scalability/"

    (
      cd "$WORK" || exit 1
      python experiments/aggregate_scalability_results.py
    )

    find "$WORK/results/scalability" -maxdepth 2 -type f -print

Compare the generated aggregate with the preserved file
`aggregated/scalability_summary.csv`. Do not overwrite the preserved
aggregate as part of verification.

The benchmark source is included for inspection. The archived raw
runs are the evidence used for the reported aggregate; rerunning the
benchmark would create new measurements, not reproduce the original
September execution.

## Workload limitations

The workload sizes are 88, 188, 338, 588, and 1,088 specification
elements. The variants use fixed synthetic extension bundles.
They are not independently authored contracts.

The recorded environment was not machine-isolated and did not
control CPU frequency. Interpret the measurements as environment-
bound observations, not hardware-independent guarantees or
asymptotic complexity results.
