#!/usr/bin/env python3
"""Aggregate ten independent scalability runs without rerunning benchmarks."""

import csv
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = ROOT / "results" / "scalability"
OUTPUT_DIR = INPUT_DIR / "aggregated"

RUN_COUNT = 10
T_CRITICAL_DF9 = 2.2621571627409915

MEASURES = {
    "canonical_median_us": "Canonical serialization",
    "structural_median_us": "Structural validation",
    "legal_median_us": "Constraint validation",
    "generation_median_us": "Solidity generation",
}

VARIANTS = ("S1", "S2", "S3", "S4", "S5")


def load_runs():
    runs = []

    for run_number in range(1, RUN_COUNT + 1):
        path = INPUT_DIR / f"scalability_results_run{run_number:02d}.csv"

        if not path.is_file():
            raise FileNotFoundError(f"Required run file is missing: {path}")

        with path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)

            if not reader.fieldnames:
                raise ValueError(f"Missing CSV header in {path}")

            if len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise ValueError(f"Duplicate column names in {path}")

            required = {"variant", *MEASURES}
            missing = required - set(reader.fieldnames)
            if missing:
                raise ValueError(
                    f"Missing columns in {path}: {sorted(missing)}"
                )

            rows = list(reader)

        if any(None in row for row in rows):
            raise ValueError(f"Unexpected extra fields in {path}")

        by_variant = {}
        for row in rows:
            variant = row.get("variant")
            if not variant or variant in by_variant:
                raise ValueError(
                    f"Missing or duplicate variant {variant!r} in {path}"
                )

            for column in MEASURES:
                raw_value = row.get(column)
                try:
                    value = float(raw_value)
                except (TypeError, ValueError) as exc:
                    raise ValueError(
                        f"Invalid numeric value for {variant}, "
                        f"{column} in {path}: {raw_value!r}"
                    ) from exc

                if not math.isfinite(value):
                    raise ValueError(
                        f"Non-finite value for {variant}, "
                        f"{column} in {path}: {raw_value!r}"
                    )

            by_variant[variant] = row

        if set(by_variant) != set(VARIANTS):
            raise ValueError(
                f"Unexpected variants in {path}: {sorted(by_variant)}"
            )

        runs.append(by_variant)

    return runs


def main():
    runs = load_runs()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    summary_rows = []

    for variant in VARIANTS:
        for column, label in MEASURES.items():
            values = [
                float(run[variant][column])
                for run in runs
            ]

            if not all(math.isfinite(value) for value in values):
                raise ValueError(
                    f"Non-finite measurements for {variant}, {column}"
                )

            mean = statistics.mean(values)
            sd = statistics.stdev(values)
            half_width = T_CRITICAL_DF9 * sd / math.sqrt(RUN_COUNT)

            summary_rows.append({
                "variant": variant,
                "measure": column,
                "measure_label": label,
                "independent_runs": RUN_COUNT,
                "mean_us": f"{mean:.6f}",
                "sample_sd_us": f"{sd:.6f}",
                "ci95_lower_us": f"{mean - half_width:.6f}",
                "ci95_upper_us": f"{mean + half_width:.6f}",
                "degrees_of_freedom": RUN_COUNT - 1,
                "t_critical": f"{T_CRITICAL_DF9:.10f}",
            })

    output_path = OUTPUT_DIR / "scalability_summary.csv"

    with output_path.open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=list(summary_rows[0].keys()),
        )
        writer.writeheader()
        writer.writerows(summary_rows)

    # Normalize the generated CSV to Unix LF line endings.
    output_path.write_bytes(
        output_path.read_bytes().replace(bytes([13, 10]), bytes([10]))
    )

    print("Scalability aggregation completed.")
    print(f"Independent runs: {RUN_COUNT}")
    print("Statistic: arithmetic mean of run-level medians")
    print("Confidence interval: two-sided 95% Student's t, df=9")
    print(f"Output: {output_path}")
    print("\nMeans and confidence intervals (microseconds):")

    for row in summary_rows:
        print(
            f"{row['variant']} | {row['measure_label']}: "
            f"{float(row['mean_us']):.2f} "
            f"[{float(row['ci95_lower_us']):.2f}, "
            f"{float(row['ci95_upper_us']):.2f}]"
        )


if __name__ == "__main__":
    main()
