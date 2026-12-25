#!/usr/bin/env python3
"""Aggregate independent TOSEM-RQ2 V2 benchmark runs."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path
from datetime import datetime, timezone


OPERATIONS = {
    "canonical_serialization",
    "structural_validation",
    "legal_validation",
    "solidity_source_generation",
}
FAMILIES = ("A", "B", "C")
LEVELS = (0, 10, 25, 50, 100)
BOOTSTRAP_REPLICATES = 10_000
BOOTSTRAP_MASTER_SEED = 20261201


def quantile_linear(values: list[float], probability: float) -> float:
    """Linear-interpolation sample quantile (type 7)."""
    ordered = sorted(values)
    if not ordered:
        raise ValueError("Cannot calculate a quantile from an empty sample.")
    if not 0 <= probability <= 1:
        raise ValueError("Probability must be in [0, 1].")

    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)

    if lower == upper:
        return ordered[lower]

    fraction = position - lower
    return ordered[lower] + fraction * (ordered[upper] - ordered[lower])


def bootstrap_median_ci(
    values: list[float],
    seed: int,
    replicates: int = BOOTSTRAP_REPLICATES,
) -> tuple[float, float]:
    """Percentile-bootstrap CI for a median, resampling independent runs."""
    if len(values) < 10:
        raise ValueError("At least 10 independent run-level values are required.")

    rng = random.Random(seed)
    n = len(values)
    bootstrap_statistics = []

    for _ in range(replicates):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        bootstrap_statistics.append(statistics.median(sample))

    return (
        quantile_linear(bootstrap_statistics, 0.025),
        quantile_linear(bootstrap_statistics, 0.975),
    )


def stable_seed(label: str) -> int:
    material = f"{BOOTSTRAP_MASTER_SEED}:{label}".encode("utf-8")
    return int(hashlib.sha256(material).hexdigest()[:16], 16)


def expected_workload_id(family: str, level: int) -> str:
    if family == "A":
        return f"A-add-{level:03d}-seed-20261201"
    return f"{family}-add-{level:03d}"


def load_and_validate_run(run_dir: Path) -> dict:
    summary_path = run_dir / "run_summary.json"
    if not summary_path.is_file():
        raise ValueError(f"Missing run summary: {summary_path}")

    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    if summary.get("protocol") != "TOSEM-RQ2-V2":
        raise ValueError(f"{run_dir.name}: unexpected protocol identifier.")
    if summary.get("run_id") != run_dir.name:
        raise ValueError(f"{run_dir.name}: directory name and run_id differ.")
    if summary.get("protocol_conformant_iteration_counts") is not True:
        raise ValueError(f"{run_dir.name}: iteration counts are not protocol-conformant.")
    if summary.get("warmups_per_combination") != 10:
        raise ValueError(f"{run_dir.name}: fewer than 10 warm-ups.")
    if summary.get("measured_iterations_per_combination") != 100:
        raise ValueError(f"{run_dir.name}: fewer than 100 measured iterations.")
    if summary.get("workload_count") != 15:
        raise ValueError(f"{run_dir.name}: expected 15 workloads.")
    if summary.get("combination_count") != 60:
        raise ValueError(f"{run_dir.name}: expected 60 combinations.")
    if summary.get("completed_combinations") != 60:
        raise ValueError(f"{run_dir.name}: not all combinations completed.")
    if summary.get("failed_combinations") != 0 or summary.get("failure_count") != 0:
        raise ValueError(f"{run_dir.name}: benchmark failures recorded.")
    if summary.get("skipped_preflight_combinations") != 0:
        raise ValueError(f"{run_dir.name}: skipped combinations recorded.")
    if summary.get("expected_measured_observations") != 6000:
        raise ValueError(f"{run_dir.name}: expected measured observation count is not 6000.")
    if summary.get("actual_successful_measured_observations") != 6000:
        raise ValueError(f"{run_dir.name}: measured observation count mismatch.")

    process_id = summary.get("independent_process_id")
    if process_id is None:
        raise ValueError(f"{run_dir.name}: missing independent_process_id.")

    records = summary.get("combination_summaries")
    if not isinstance(records, list) or len(records) != 60:
        raise ValueError(f"{run_dir.name}: expected 60 combination summaries.")

    indexed = {}
    for record in records:
        key = (record.get("workload_id"), record.get("operation"))
        if key in indexed:
            raise ValueError(f"{run_dir.name}: duplicate summary key {key}.")
        if record.get("operation") not in OPERATIONS:
            raise ValueError(f"{run_dir.name}: unexpected operation {key}.")
        expected_family_level = {
            expected_workload_id(family, level): (family, level)
            for family in FAMILIES
            for level in LEVELS
        }
        if expected_family_level.get(record.get("workload_id")) != (
            record.get("family"), record.get("level")
        ):
            raise ValueError(f"{run_dir.name}: family/level mismatch for {key}.")
        if record.get("status") != "COMPLETED":
            raise ValueError(f"{run_dir.name}: incomplete combination {key}.")
        if record.get("n") != summary["measured_iterations_per_combination"]:
            raise ValueError(f"{run_dir.name}: incorrect measured n for {key}.")
        median = record.get("median_ns")
        if not isinstance(median, (int, float)) or not math.isfinite(median) or median <= 0:
            raise ValueError(f"{run_dir.name}: invalid median for {key}.")
        indexed[key] = record

    expected = {
        (expected_workload_id(family, level), operation)
        for family in FAMILIES
        for level in LEVELS
        for operation in OPERATIONS
    }
    if set(indexed) != expected:
        missing = sorted(expected - set(indexed))
        extra = sorted(set(indexed) - expected)
        raise ValueError(
            f"{run_dir.name}: workload-operation keys mismatch; "
            f"missing={missing}, extra={extra}"
        )

    return {
        "summary": summary,
        "indexed": indexed,
        "run_id": summary["run_id"],
        "process_id": process_id,
    }


def aggregate(run_dirs: list[Path], output_dir: Path) -> None:
    if len(run_dirs) != 10:
        raise ValueError("Exactly 10 independent runs are required by the aggregation protocol.")
    if output_dir.exists():
        raise ValueError(f"Output directory already exists: {output_dir}")

    loaded = [load_and_validate_run(path) for path in run_dirs]

    run_ids = [item["run_id"] for item in loaded]
    process_ids = [item["process_id"] for item in loaded]

    if len(set(run_ids)) != len(run_ids):
        raise ValueError("Duplicate run IDs supplied.")
    if len(set(process_ids)) != len(process_ids):
        raise ValueError("Duplicate independent process IDs; runs are not independent.")

    # Preserve the supplied run order as the explicit pairing order.
    output_dir.mkdir(parents=True, exist_ok=False)

    primary_rows = []
    paired_rows = []
    bootstrap_seed_manifest = {}

    for family in FAMILIES:
        for level in LEVELS:
            workload_id = expected_workload_id(family, level)

            for operation in sorted(OPERATIONS):
                run_values = [
                    float(item["indexed"][(workload_id, operation)]["median_ns"])
                    for item in loaded
                ]

                seed_label = f"primary:{family}:{level}:{operation}"
                seed = stable_seed(seed_label)
                low, high = bootstrap_median_ci(run_values, seed)

                primary_rows.append({
                    "family": family,
                    "level": level,
                    "workload_id": workload_id,
                    "operation": operation,
                    "independent_runs": len(run_values),
                    "median_of_run_medians_ns": statistics.median(run_values),
                    "bootstrap_95ci_low_ns": low,
                    "bootstrap_95ci_high_ns": high,
                    "min_run_median_ns": min(run_values),
                    "max_run_median_ns": max(run_values),
                    "run_level_medians_ns": json.dumps(run_values),
                })
                bootstrap_seed_manifest[seed_label] = seed

                baseline_id = expected_workload_id(family, 0)
                baseline_values = [
                    float(item["indexed"][(baseline_id, operation)]["median_ns"])
                    for item in loaded
                ]
                paired_ratios = [
                    value / baseline
                    for value, baseline in zip(run_values, baseline_values)
                ]

                ratio_label = f"paired_ratio:{family}:{level}:{operation}"
                ratio_seed = stable_seed(ratio_label)
                ratio_low, ratio_high = bootstrap_median_ci(
                    paired_ratios, ratio_seed
                )

                paired_rows.append({
                    "family": family,
                    "level": level,
                    "workload_id": workload_id,
                    "baseline_workload_id": baseline_id,
                    "operation": operation,
                    "independent_run_pairs": len(paired_ratios),
                    "median_paired_ratio": statistics.median(paired_ratios),
                    "bootstrap_95ci_low": ratio_low,
                    "bootstrap_95ci_high": ratio_high,
                    "min_paired_ratio": min(paired_ratios),
                    "max_paired_ratio": max(paired_ratios),
                    "run_level_paired_ratios": json.dumps(paired_ratios),
                })
                bootstrap_seed_manifest[ratio_label] = ratio_seed

    primary_path = output_dir / "aggregate_estimates.csv"
    with primary_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(primary_rows[0]))
        writer.writeheader()
        writer.writerows(primary_rows)

    paired_path = output_dir / "paired_growth_ratios.csv"
    with paired_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(paired_rows[0]))
        writer.writeheader()
        writer.writerows(paired_rows)

    metadata = {
        "protocol": "TOSEM-RQ2-V2",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "input_run_ids": run_ids,
        "independent_process_ids": process_ids,
        "number_of_independent_runs": len(loaded),
        "workload_count": 15,
        "operations": sorted(OPERATIONS),
        "combinations_per_run": 60,
        "primary_statistic": "median of independent run-level medians",
        "within_run_sample_size": 100,
        "bootstrap": {
            "method": "percentile bootstrap of independent run-level statistics",
            "replicates": BOOTSTRAP_REPLICATES,
            "confidence_level": 0.95,
            "interval": "two-sided 2.5th and 97.5th percentiles",
            "quantile_convention": "linear interpolation, type 7",
            "master_seed": BOOTSTRAP_MASTER_SEED,
            "per_comparison_seeds": bootstrap_seed_manifest,
        },
        "paired_comparison": {
            "definition": "workload run-level median divided by same-family baseline run-level median, paired by run",
            "resampling_unit": "complete within-run paired ratios",
        },
        "limitations": [
            "Ten independent runs provide limited bootstrap precision.",
            "Bootstrap intervals do not eliminate machine, process, or temporal effects.",
            "The 100 within-run observations are not treated as independent sessions.",
            "Python-side measurements do not establish Solidity compilation, execution, deployment, or gas scalability.",
            "Legal validation timing uses the fixed currently registered rule set; it is not a legal-rule-count scalability experiment.",
        ],
        "runs": [
            {
                "run_id": item["run_id"],
                "independent_process_id": item["process_id"],
                "started_utc": item["summary"].get("started_utc"),
                "ended_utc": item["summary"].get("ended_utc"),
                "execution_order_seed": item["summary"].get("execution_order_seed"),
                "workload_seed": item["summary"].get("workload_seed"),
                "measured_iterations_per_combination": item["summary"].get(
                    "measured_iterations_per_combination"
                ),
                "warmups_per_combination": item["summary"].get(
                    "warmups_per_combination"
                ),
            }
            for item in loaded
        ],
        "output_files": [
            "aggregate_estimates.csv",
            "paired_growth_ratios.csv",
            "aggregation_metadata.json",
        ],
    }

    (output_dir / "aggregation_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Accepted independent runs: {len(loaded)}")
    print(f"Primary workload-operation estimates: {len(primary_rows)}")
    print(f"Paired growth-ratio estimates: {len(paired_rows)}")
    print(f"Bootstrap replicates per estimate: {BOOTSTRAP_REPLICATES}")
    print(f"Output directory: {output_dir}")
    print("Files:")
    print(f"  {primary_path.name}")
    print(f"  {paired_path.name}")
    print("  aggregation_metadata.json")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aggregate independent TOSEM-RQ2 V2 benchmark runs."
    )
    parser.add_argument(
        "--results-root",
        type=Path,
        default=Path("results"),
        help="Directory containing individual run directories.",
    )
    parser.add_argument(
        "--run-ids",
        required=True,
        help="Comma-separated list of audited run directory names.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="New output directory; it must not already exist.",
    )
    args = parser.parse_args()

    run_ids = [item.strip() for item in args.run_ids.split(",") if item.strip()]
    if len(run_ids) != len(set(run_ids)):
        parser.error("Duplicate run IDs supplied.")

    run_dirs = [args.results_root / run_id for run_id in run_ids]

    try:
        aggregate(run_dirs, args.output)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
