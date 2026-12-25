# Packaging correction note

The original 2026-12-02 archive stored the ten run directories under shorthand names `raw_runs/r01` through `raw_runs/r10`. Each corresponding `run_summary.json`, and the archived aggregation metadata, identify the runs using full IDs `tosem-v2-20261201-r01` through `tosem-v2-20261201-r10`. The archived aggregator requires the directory basename to equal the recorded `run_id`; consequently, it rejected the original archive layout when invoked directly.

This corrected archive changes only the ten run-directory names so that each directory basename matches its recorded `run_id`. The files within each raw run are preserved byte-for-byte. The archived source snapshot and archived aggregation outputs are also preserved. The README now provides a direct aggregation command using the corrected directory names.

Before preparing this corrected archive, aggregation was independently rerun from a temporary extraction after reconciling the original shorthand directory names to the full run IDs. The archived aggregator accepted all ten runs and regenerated 60 primary estimates and 60 paired growth-ratio estimates. Both regenerated CSV files matched the archived CSV files byte-for-byte:
- `aggregate_estimates.csv`: SHA-256 `72d781fbfb955134977a638eaa195153018d1755e17a182992bee4c31bca98d2`
- `paired_growth_ratios.csv`: SHA-256 `847743911394be1e3aac63688f1c51e8e35b91386336a2622a02eb5730d35db0`

The regenerated aggregation metadata had a different `created_utc` timestamp because it records the time of the rerun. The original archived `aggregation_metadata.json` is therefore retained unchanged in this package; the timestamp difference does not affect the reproduced CSV outputs.

This correction establishes that the archived aggregation can be rerun from the packaged raw observations with matching CSV outputs. It does not constitute a fresh independent execution of the benchmark measurements on another machine, validate the experimental design, or extend the scope of the benchmark claims.
