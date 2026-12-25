from __future__ import annotations

import csv
import statistics
import sys
import time
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from prototype.src.crcf_case import build_crcf_spec
from prototype.src.legal_validator import validate_legal
from prototype.src.solidity_generator import generate
from prototype.src.validator import validate_structure
from prototype.src.specification import (
    Action,
    Evidence,
    Guard,
    Obligation,
    Permission,
    Party,
    Role,
    State,
    Transition,
)


WARMUP_RUNS = 10
MEASURED_RUNS = 100

EXTENSIONS = {
    "S1": 0,
    "S2": 10,
    "S3": 25,
    "S4": 50,
    "S5": 100,
}


def add_extensions(spec, count: int) -> None:
    """
    Add well-formed synthetic contractual extension bundles.

    The extensions are deliberately isolated from the CRCF legal rules.
    They increase canonical specification size while preserving the
    validity of the baseline CRCF lifecycle and its selected legal rules.
    """

    for i in range(1, count + 1):
        suffix = f"{i:03d}"

        party_id = f"ZP_{suffix}"
        role_id = f"ZR_{suffix}"
        action_id = f"ZA_{suffix}"
        obligation_id = f"ZO_{suffix}"
        guard_id = f"ZG_{suffix}"
        evidence_id = f"ZE_{suffix}"
        state_id = f"ZQ_{suffix}"
        next_state_id = f"ZQX_{suffix}"
        transition_id = f"ZT_{suffix}"

        spec.parties[party_id] = Party(
            party_id,
            f"Extension Party {i}",
        )

        spec.roles[role_id] = Role(
            role_id,
            f"Extension Role {i}",
        )

        spec.actions[action_id] = Action(
            action_id,
            f"Extension Action {i}",
        )

        spec.obligations[obligation_id] = Obligation(
            obligation_id,
            party_id,
            action_id,
            f"Extension obligation {i}.",
        )

        spec.guards[guard_id] = Guard(
            guard_id,
            f"extension_{i}_enabled = TRUE",
        )

        spec.evidence[evidence_id] = Evidence(
            evidence_id,
            f"Extension evidence {i}",
            (action_id,),
        )

        spec.states[state_id] = State(
            state_id,
            f"Extension State {i}",
        )

        spec.states[next_state_id] = State(
            next_state_id,
            f"Extension State {i} Complete",
        )

        spec.transitions[transition_id] = Transition(
            transition_id,
            state_id,
            action_id,
            next_state_id,
            guard_id,
            (evidence_id,),
        )

        spec.permissions.append(
            Permission(
                role_id,
                action_id,
                (state_id,),
            )
        )


def measure(function, warmups=WARMUP_RUNS, runs=MEASURED_RUNS):
    for _ in range(warmups):
        function()

    samples = []

    for _ in range(runs):
        start = time.perf_counter_ns()
        result = function()
        elapsed = time.perf_counter_ns() - start
        samples.append(elapsed / 1_000.0)

    return result, {
        "median_us": statistics.median(samples),
        "p95_us": statistics.quantiles(samples, n=20)[18],
        "min_us": min(samples),
        "max_us": max(samples),
    }


def count_elements(spec):
    return {
        "parties": len(spec.parties),
        "roles": len(spec.roles),
        "actions": len(spec.actions),
        "obligations": len(spec.obligations),
        "guards": len(spec.guards),
        "evidence": len(spec.evidence),
        "states": len(spec.states),
        "transitions": len(spec.transitions),
        "permissions": len(spec.permissions),
    }


def main():
    output_dir = ROOT / "results" / "scalability"
    output_dir.mkdir(parents=True, exist_ok=True)

    csv_path = output_dir / "scalability_results.csv"

    baseline = build_crcf_spec()

    rows = []

    for variant, extension_count in EXTENSIONS.items():
        spec = deepcopy(baseline)
        add_extensions(spec, extension_count)

        structural = validate_structure(spec)
        legal = validate_legal(spec)

        if not structural.valid:
            raise RuntimeError(
                f"{variant}: structural validation failed: "
                f"{structural.issues}"
            )

        if not legal.valid:
            raise RuntimeError(
                f"{variant}: legal validation failed: "
                f"{legal.issues}"
            )

        canonical_result, canonical_stats = measure(
            spec.canonical_json
        )

        _, structural_stats = measure(
            lambda: validate_structure(spec)
        )

        _, legal_stats = measure(
            lambda: validate_legal(spec)
        )

        generated, generation_stats = measure(
            lambda: generate(spec.canonical_dict())
        )

        counts = count_elements(spec)

        rows.append({
            "variant": variant,
            "extensions": extension_count,
            **counts,
            "canonical_bytes": len(canonical_result.encode("utf-8")),
            "solidity_bytes": len(generated.encode("utf-8")),
            "canonical_median_us": canonical_stats["median_us"],
            "canonical_p95_us": canonical_stats["p95_us"],
            "structural_median_us": structural_stats["median_us"],
            "structural_p95_us": structural_stats["p95_us"],
            "legal_median_us": legal_stats["median_us"],
            "legal_p95_us": legal_stats["p95_us"],
            "generation_median_us": generation_stats["median_us"],
            "generation_p95_us": generation_stats["p95_us"],
        })

        print(
            f"{variant}: "
            f"elements={sum(counts.values())}, "
            f"canonical={canonical_stats['median_us']:.2f} us, "
            f"structural={structural_stats['median_us']:.2f} us, "
            f"legal={legal_stats['median_us']:.2f} us, "
            f"generation={generation_stats['median_us']:.2f} us"
        )

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=list(rows[0].keys()),
        )
        writer.writeheader()
        writer.writerows(rows)

    print()
    print("Scalability benchmark completed.")
    print(f"Warm-up runs: {WARMUP_RUNS}")
    print(f"Measured runs: {MEASURED_RUNS}")
    print(f"Results: {csv_path}")


if __name__ == "__main__":
    main()
