#!/usr/bin/env python3
"""
One-process V2 specification-processing benchmark run.

Run from the repository root, for example:
    python3 experiments/scalability_v2/benchmark_runner.py --run-id run01 --seed 20261201

Each invocation is one independent Python process / experimental run.
The default protocol uses 10 warm-ups and 100 measured observations for each
of 15 workloads and 4 operations. Results are written to a new directory;
existing run directories are never overwritten.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import random
import re
import statistics
import subprocess
import sys
import time
import traceback
from typing import Callable, Any


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from experiments.scalability_v2.workload_generator import (  # noqa: E402
    WORKLOAD_LEVELS,
    build_manifest,
    build_workload,
    check_workload_integrity,
)
from prototype.src.crcf_case import build_crcf_spec  # noqa: E402
from prototype.src.legal_validator import validate_legal  # noqa: E402
from prototype.src.solidity_generator import generate  # noqa: E402
from prototype.src.validator import validate_structure  # noqa: E402


OPERATIONS = (
    "canonical_serialization",
    "structural_validation",
    "legal_validation",
    "solidity_source_generation",
)

SOURCE_FILES = (
    "experiments/scalability_v2/benchmark_runner.py",
    "experiments/scalability_v2/workload_generator.py",
    "prototype/src/specification.py",
    "prototype/src/validator.py",
    "prototype/src/legal_validator.py",
    "prototype/src/legal_rules.py",
    "prototype/src/solidity_generator.py",
    "prototype/src/crcf_case.py",
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_output(*args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=REPO_ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def environment_record() -> dict[str, Any]:
    source_hashes = {}
    for relative in SOURCE_FILES:
        path = REPO_ROOT / relative
        source_hashes[relative] = (
            sha256_file(path) if path.is_file() else None
        )

    try:
        import importlib.metadata as metadata
        dependencies = {}
        for package in ("pytest", "numpy", "scipy", "solc", "py-solc-x"):
            try:
                dependencies[package] = metadata.version(package)
            except metadata.PackageNotFoundError:
                dependencies[package] = None
    except Exception:
        dependencies = {}

    return {
        "timestamp_utc": utc_now(),
        "python_version": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "system": platform.system(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
        "hostname": platform.node(),
        "repository_revision": git_output("rev-parse", "HEAD"),
        "repository_branch": git_output("branch", "--show-current"),
        "repository_status_porcelain": git_output("status", "--porcelain"),
        "source_sha256": source_hashes,
        "package_versions": dependencies,
    }


def percentile_nearest_rank(values: list[int], percentile: float) -> int:
    """Nearest-rank percentile: sorted_values[ceil(p*n)-1], p in (0,1]."""
    if not values:
        raise ValueError("Cannot calculate a percentile of an empty sample.")
    ordered = sorted(values)
    rank = max(1, math.ceil(percentile * len(ordered)))
    return ordered[rank - 1]


def summarize(values: list[int]) -> dict[str, float | int | None]:
    if not values:
        return {
            "n": 0,
            "median_ns": None,
            "mean_ns": None,
            "stdev_sample_ns": None,
            "p95_nearest_rank_ns": None,
            "min_ns": None,
            "max_ns": None,
        }
    return {
        "n": len(values),
        "median_ns": statistics.median(values),
        "mean_ns": statistics.mean(values),
        "stdev_sample_ns": statistics.stdev(values) if len(values) > 1 else 0.0,
        "p95_nearest_rank_ns": percentile_nearest_rank(values, 0.95),
        "min_ns": min(values),
        "max_ns": max(values),
    }


def prepare_workloads(seed: int, workload_dir: Path) -> list[dict[str, Any]]:
    baseline = build_crcf_spec()
    prepared = []

    for family in ("A", "B", "C"):
        for level in WORKLOAD_LEVELS:
            spec = build_workload(family, level, seed=seed)
            manifest = build_manifest(
                spec, family, seed=seed, baseline=baseline
            )
            workload_id = manifest["workload_id"]

            structural = validate_structure(spec)
            legal = validate_legal(spec)
            integrity_issues = check_workload_integrity(
                spec, family, baseline=baseline
            )
            canonical_one = spec.canonical_json()
            canonical_two = spec.canonical_json()
            canonical_deterministic = canonical_one == canonical_two
            state_support = manifest["solidity_state_name_support"]

            checks = {
                "structural_validation": structural.valid,
                "workload_integrity": not integrity_issues,
                "legal_rule_precondition": legal.valid,
                "canonical_serialization_deterministic": canonical_deterministic,
                "solidity_state_name_source_coverage": state_support["complete"],
            }
            preflight_passed = all(checks.values())

            # Preserve exact canonical input and manifest before any timing.
            (workload_dir / f"{workload_id}.json").write_text(
                canonical_one + "\n", encoding="utf-8"
            )
            (workload_dir / f"{workload_id}.manifest.json").write_text(
                json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )

            prepared.append({
                "workload_id": workload_id,
                "family": family,
                "level": level,
                "seed": seed if family == "A" else None,
                "spec": spec,
                "canonical_dict": spec.canonical_dict(),
                "preflight": {
                    "passed": preflight_passed,
                    "checks": checks,
                    "structural_valid": structural.valid,
                    "structural_issues": [
                        issue.message for issue in structural.issues
                    ],
                    "legal_valid": legal.valid,
                    "legal_issues": [
                        {
                            "rule_id": issue.rule_id,
                            "message": issue.message,
                            "provenance": issue.provenance,
                        }
                        for issue in legal.issues
                    ],
                    "integrity_issues": integrity_issues,
                    "canonical_serialization_deterministic": canonical_deterministic,
                },
            })

    return prepared


def operation_functions(workload: dict[str, Any]) -> dict[str, Callable[[], Any]]:
    spec = workload["spec"]
    canonical_dict = workload["canonical_dict"]
    return {
        "canonical_serialization": spec.canonical_json,
        "structural_validation": lambda: validate_structure(spec),
        "legal_validation": lambda: validate_legal(spec),
        # canonical_dict is prepared before timing, isolating source generation.
        "solidity_source_generation": lambda: generate(canonical_dict),
    }


def write_json(path: Path, value: Any) -> None:
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )


def run_benchmark(args: argparse.Namespace) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", args.run_id):
        raise ValueError("run-id must be 1-64 safe filename characters.")

    output_root = (REPO_ROOT / args.output_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    run_dir = output_root / args.run_id
    # exist_ok=False is intentional: never overwrite previous experimental data.
    run_dir.mkdir(exist_ok=False)

    workloads_dir = run_dir / "workloads"
    workloads_dir.mkdir()

    started_utc = utc_now()
    process_start_ns = time.perf_counter_ns()

    order_seed_material = f"{args.seed}:{args.run_id}".encode("utf-8")
    order_seed = int(hashlib.sha256(order_seed_material).hexdigest()[:8], 16)

    environment = environment_record()
    environment.update({
        "run_id": args.run_id,
        "workload_seed": args.seed,
        "execution_order_seed": order_seed,
        "warmups_per_combination": args.warmups,
        "measured_iterations_per_combination": args.iterations,
        "protocol_defaults_used": args.warmups == 10 and args.iterations == 100,
        "independent_process": True,
        "process_id": os.getpid(),
    })
    write_json(run_dir / "environment.json", environment)

    prepared = prepare_workloads(args.seed, workloads_dir)
    preflight = {
        "run_id": args.run_id,
        "created_utc": utc_now(),
        "workloads": [
            {
                "workload_id": item["workload_id"],
                "family": item["family"],
                "level": item["level"],
                "seed": item["seed"],
                **item["preflight"],
            }
            for item in prepared
        ],
    }
    write_json(run_dir / "preflight.json", preflight)

    # A single combination is one workload-operation pair.
    combinations = []
    for workload in prepared:
        for operation in OPERATIONS:
            combinations.append((workload, operation))

    # Keep workload inputs identical across independent runs when --seed is
    # held constant, but vary the predetermined execution order by run ID.
    random.Random(order_seed).shuffle(combinations)
    execution_order = [
        {
            "position": index,
            "workload_id": workload["workload_id"],
            "operation": operation,
        }
        for index, (workload, operation) in enumerate(combinations, start=1)
    ]

    raw_fields = [
        "run_id", "workload_seed", "workload_id", "family", "level",
        "operation", "phase", "iteration", "elapsed_ns", "status",
        "error_type", "error_message",
    ]
    failure_fields = [
        "workload_id", "operation", "phase", "iteration",
        "error_type", "error_message", "traceback",
    ]

    summaries = []
    failure_count = 0
    with (run_dir / "raw_observations.csv").open(
        "w", newline="", encoding="utf-8"
    ) as raw_stream, (run_dir / "failures.csv").open(
        "w", newline="", encoding="utf-8"
    ) as failure_stream:
        raw_writer = csv.DictWriter(raw_stream, fieldnames=raw_fields)
        failure_writer = csv.DictWriter(
            failure_stream, fieldnames=failure_fields
        )
        raw_writer.writeheader()
        failure_writer.writeheader()

        for workload, operation in combinations:
            workload_id = workload["workload_id"]
            function = operation_functions(workload)
            values: list[int] = []
            combo_status = "COMPLETED"

            if not workload["preflight"]["passed"]:
                combo_status = "SKIPPED_PREFLIGHT_FAILURE"
                summaries.append({
                    "workload_id": workload_id,
                    "family": workload["family"],
                    "level": workload["level"],
                    "operation": operation,
                    "status": combo_status,
                    **summarize([]),
                })
                continue

            for phase, count in (
                ("warmup", args.warmups),
                ("measured", args.iterations),
            ):
                for iteration in range(1, count + 1):
                    start_ns = time.perf_counter_ns()
                    try:
                        result = function[operation]()
                        elapsed_ns = time.perf_counter_ns() - start_ns
                        # Retain a reference until after timing; no result
                        # validation or output processing is inside the timer.
                        _ = result
                        status = "OK"
                        error_type = ""
                        error_message = ""
                        if phase == "measured":
                            values.append(elapsed_ns)
                    except Exception as exc:  # record; do not silently discard
                        elapsed_ns = time.perf_counter_ns() - start_ns
                        status = "ERROR"
                        error_type = type(exc).__name__
                        error_message = str(exc)
                        combo_status = "FAILED"
                        failure_count += 1
                        failure_writer.writerow({
                            "workload_id": workload_id,
                            "operation": operation,
                            "phase": phase,
                            "iteration": iteration,
                            "error_type": error_type,
                            "error_message": error_message,
                            "traceback": traceback.format_exc(),
                        })

                    raw_writer.writerow({
                        "run_id": args.run_id,
                        "workload_seed": args.seed,
                        "workload_id": workload_id,
                        "family": workload["family"],
                        "level": workload["level"],
                        "operation": operation,
                        "phase": phase,
                        "iteration": iteration,
                        "elapsed_ns": elapsed_ns,
                        "status": status,
                        "error_type": error_type,
                        "error_message": error_message,
                    })
                    if status == "ERROR":
                        break
                if combo_status == "FAILED":
                    break

            summaries.append({
                "workload_id": workload_id,
                "family": workload["family"],
                "level": workload["level"],
                "operation": operation,
                "status": combo_status,
                **summarize(values),
            })
            raw_stream.flush()
            failure_stream.flush()

    ended_utc = utc_now()
    completed_combinations = sum(
        item["status"] == "COMPLETED" for item in summaries
    )
    skipped_combinations = sum(
        item["status"] == "SKIPPED_PREFLIGHT_FAILURE" for item in summaries
    )
    failed_combinations = sum(
        item["status"] == "FAILED" for item in summaries
    )

    summary = {
        "protocol": "TOSEM-RQ2-V2",
        "run_id": args.run_id,
        "workload_seed": args.seed,
        "execution_order_seed": order_seed,
        "execution_order": execution_order,
        "started_utc": started_utc,
        "ended_utc": ended_utc,
        "elapsed_process_ns": time.perf_counter_ns() - process_start_ns,
        "independent_process_id": os.getpid(),
        "workload_count": len(prepared),
        "operation_count": len(OPERATIONS),
        "combination_count": len(combinations),
        "warmups_per_combination": args.warmups,
        "measured_iterations_per_combination": args.iterations,
        "expected_measured_observations": (
            len(combinations) * args.iterations
        ),
        "actual_successful_measured_observations": sum(
            item["n"] for item in summaries
        ),
        "completed_combinations": completed_combinations,
        "failed_combinations": failed_combinations,
        "skipped_preflight_combinations": skipped_combinations,
        "failure_count": failure_count,
        "protocol_conformant_iteration_counts": (
            args.warmups >= 10 and args.iterations >= 100
        ),
        "percentile_convention": (
            "Nearest rank: sorted_values[ceil(p*n)-1]; p95 uses p=0.95."
        ),
        "within_run_standard_deviation": (
            "Sample standard deviation (n-1 denominator)."
        ),
        "combination_summaries": summaries,
        "independent_run_note": (
            "This invocation is one process/run. Independent-run variation "
            "and confidence intervals require aggregation across distinct "
            "run directories; do not treat iterations within this run as "
            "independent experimental sessions."
        ),
    }
    write_json(run_dir / "run_summary.json", summary)

    print(f"Run directory: {run_dir}")
    print(f"Workloads: {len(prepared)}")
    print(f"Workload-operation combinations: {len(combinations)}")
    print(f"Completed combinations: {completed_combinations}")
    print(f"Failed combinations: {failed_combinations}")
    print(f"Skipped preflight combinations: {skipped_combinations}")
    print(f"Successful measured observations: "
          f"{summary['actual_successful_measured_observations']}")
    print(f"Recorded failures: {failure_count}")
    print(f"Run summary: {run_dir / 'run_summary.json'}")
    return run_dir


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run one independent TOSEM RQ2 V2 benchmark session."
    )
    parser.add_argument("--run-id", required=True,
                        help="Unique run identifier, e.g. run01.")
    parser.add_argument("--seed", type=int, default=20261201,
                        help="Seed for Family A allocation and execution order.")
    parser.add_argument("--warmups", type=int, default=10,
                        help="Warm-up iterations per workload-operation pair.")
    parser.add_argument("--iterations", type=int, default=100,
                        help="Measured iterations per workload-operation pair.")
    parser.add_argument(
        "--output-root",
        default="experiments/scalability_v2/results",
        help="Results root relative to the repository root.",
    )
    args = parser.parse_args()
    if args.warmups < 0 or args.iterations < 1:
        parser.error("warmups must be >= 0 and iterations must be >= 1.")
    return args


if __name__ == "__main__":
    try:
        run_benchmark(parse_args())
    except FileExistsError as exc:
        print(f"ERROR: refusing to overwrite existing output: {exc}",
              file=sys.stderr)
        raise SystemExit(2)
    except Exception as exc:
        print(f"ERROR: benchmark run aborted: {exc}", file=sys.stderr)
        raise
