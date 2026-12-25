"""
Deterministic workload construction for the V2 scalability experiments.

Families:
    A: independent collection growth;
    B: dependency-aware growth using valid baseline references;
    C: connected lifecycle growth in five-record units.

This module does not run benchmarks, write generated Solidity, or mutate
the CRCF baseline returned by build_crcf_spec().
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
from hashlib import sha256
import json
import random
import re
from typing import Any

from prototype.src.crcf_case import build_crcf_spec
from prototype.src.solidity_generator import solidity_identifier
from prototype.src.specification import (
    Action,
    ContractSpec,
    Evidence,
    Guard,
    Obligation,
    Party,
    Permission,
    Role,
    State,
    Transition,
)
from prototype.src.validator import validate_structure


WORKLOAD_LEVELS = (0, 10, 25, 50, 100)

FAMILY_A_COLLECTIONS = (
    "parties",
    "roles",
    "actions",
    "guards",
    "evidence",
    "states",
)

FAMILY_B_KINDS = (
    "obligation",
    "evidence",
    "transition",
    "permission",
)

FAMILY_C_UNIT_SIZE = 5


def count_semantic_elements(spec: ContractSpec) -> int:
    """Return N(S), the total number of semantic records."""
    return sum(
        len(getattr(spec, name))
        for name in (
            "parties",
            "roles",
            "actions",
            "obligations",
            "guards",
            "evidence",
            "states",
            "transitions",
            "permissions",
        )
    )


def component_counts(spec: ContractSpec) -> dict[str, int]:
    """Return the count of records in every specification component."""
    return {
        name: len(getattr(spec, name))
        for name in (
            "parties",
            "roles",
            "actions",
            "obligations",
            "guards",
            "evidence",
            "states",
            "transitions",
            "permissions",
        )
    }


def count_references(spec: ContractSpec) -> int:
    """
    Count explicit model references.

    R(S) =
        2|O|
        + sum_e |required_for(e)|
        + sum_t (3 + guard_present(t) + |evidence(t)|)
        + sum_p (2 + |states(p)|)

    This measures representation-level references, not legal complexity.
    """
    total = 2 * len(spec.obligations)

    total += sum(
        len(item.required_for)
        for item in spec.evidence.values()
    )

    total += sum(
        3
        + int(item.guard is not None)
        + len(item.evidence)
        for item in spec.transitions.values()
    )

    total += sum(
        2 + len(item.states)
        for item in spec.permissions
    )

    return total


def _safe_token(value: str) -> str:
    """Produce a stable identifier token from a string."""
    token = re.sub(r"[^A-Za-z0-9_]", "_", value)
    if not token or token[0].isdigit():
        token = f"X_{token}"
    return token


def _next_id(collection: dict, prefix: str, index: int) -> str:
    """Return a deterministic identifier not already in a collection."""
    candidate = f"V2_{prefix}_{index:04d}"
    if candidate in collection:
        raise ValueError(f"Identifier collision: {candidate}")
    return candidate


def _add_family_a(spec: ContractSpec, amount: int, seed: int) -> None:
    """Add independent, unreferenced records to eligible collections."""
    rng = random.Random(seed)
    collections = list(FAMILY_A_COLLECTIONS)
    rng.shuffle(collections)

    for index in range(amount):
        component = collections[index % len(collections)]
        number = index + 1

        if component == "parties":
            item_id = _next_id(spec.parties, "PARTY", number)
            spec.parties[item_id] = Party(
                id=item_id,
                name=f"Independent Party {number}",
            )

        elif component == "roles":
            item_id = _next_id(spec.roles, "ROLE", number)
            spec.roles[item_id] = Role(
                id=item_id,
                name=f"Independent Role {number}",
            )

        elif component == "actions":
            item_id = _next_id(spec.actions, "ACTION", number)
            spec.actions[item_id] = Action(
                id=item_id,
                name=f"Independent Action {number}",
            )

        elif component == "guards":
            item_id = _next_id(spec.guards, "GUARD", number)
            spec.guards[item_id] = Guard(
                id=item_id,
                expression=f"independent_condition_{number} = TRUE",
            )

        elif component == "evidence":
            item_id = _next_id(spec.evidence, "EVIDENCE", number)
            spec.evidence[item_id] = Evidence(
                id=item_id,
                description=f"Independent evidence {number}",
                required_for=(),
            )

        elif component == "states":
            item_id = _next_id(spec.states, "STATE", number)
            spec.states[item_id] = State(
                id=item_id,
                name=f"Independent State {number}",
            )


def _add_family_b(spec: ContractSpec, amount: int) -> None:
    """
    Add dependency-aware records referencing existing valid baseline records.

    New obligations, evidence, and transitions refer only to records that
    already exist in the specification. Permissions use unique combinations.
    """
    parties = sorted(spec.parties)
    actions = sorted(spec.actions)
    roles = sorted(spec.roles)
    states = sorted(spec.states)
    guards = sorted(spec.guards)
    evidence_ids = sorted(spec.evidence)

    permission_combinations = {
        (item.role, item.action, tuple(item.states))
        for item in spec.permissions
    }

    permission_candidates = [
        (role, action, (state,))
        for role in roles
        for action in actions
        for state in states
    ]

    permission_candidates = [
        item for item in permission_candidates
        if item not in permission_combinations
    ]

    permission_cursor = 0

    for index in range(1, amount + 1):
        kind = FAMILY_B_KINDS[(index - 1) % len(FAMILY_B_KINDS)]

        if kind == "obligation":
            item_id = _next_id(spec.obligations, "OBLIGATION", index)
            spec.obligations[item_id] = Obligation(
                id=item_id,
                party=parties[(index - 1) % len(parties)],
                action=actions[(index - 1) % len(actions)],
                description=f"Dependency-aware obligation {index}",
            )

        elif kind == "evidence":
            item_id = _next_id(spec.evidence, "EVIDENCE", index)
            action = actions[(index - 1) % len(actions)]
            spec.evidence[item_id] = Evidence(
                id=item_id,
                description=f"Dependency-aware evidence {index}",
                required_for=(action,),
            )

        elif kind == "transition":
            item_id = _next_id(spec.transitions, "TRANSITION", index)
            source = states[(index - 1) % len(states)]
            target = states[index % len(states)]
            action = actions[(index - 1) % len(actions)]
            guard = guards[(index - 1) % len(guards)]
            evidence_id = evidence_ids[(index - 1) % len(evidence_ids)]

            spec.transitions[item_id] = Transition(
                id=item_id,
                source=source,
                action=action,
                target=target,
                guard=guard,
                evidence=(evidence_id,),
            )

        elif kind == "permission":
            if permission_cursor >= len(permission_candidates):
                raise ValueError(
                    "Insufficient unique role/action/state combinations "
                    "for the requested Family B workload."
                )

            role, action, permission_states = (
                permission_candidates[permission_cursor]
            )
            permission_cursor += 1

            spec.permissions.append(
                Permission(
                    role=role,
                    action=action,
                    states=permission_states,
                )
            )


def _add_family_c(spec: ContractSpec, amount: int) -> None:
    """
    Add connected lifecycle paths.

    Each five-record unit contains:
        one state, one action, one guard, one evidence record,
        and one transition.

    The first transition starts at the existing 'retired' state.
    Each subsequent transition starts at the preceding added state.
    """
    if amount % FAMILY_C_UNIT_SIZE:
        raise ValueError(
            "Family C requires an addition count divisible by 5. "
            "Each lifecycle unit contains exactly five records."
        )

    units = amount // FAMILY_C_UNIT_SIZE
    previous_state = "retired"

    if previous_state not in spec.states:
        raise ValueError("CRCF baseline does not contain the 'retired' state.")

    for index in range(1, units + 1):
        state_id = _next_id(spec.states, "C_STATE", index)
        action_id = _next_id(spec.actions, "C_ACTION", index)
        guard_id = _next_id(spec.guards, "C_GUARD", index)
        evidence_id = _next_id(spec.evidence, "C_EVIDENCE", index)
        transition_id = _next_id(spec.transitions, "C_TRANSITION", index)

        spec.states[state_id] = State(
            id=state_id,
            name=f"Lifecycle Extension State {index}",
        )

        spec.actions[action_id] = Action(
            id=action_id,
            name=f"Lifecycle Extension Action {index}",
        )

        spec.guards[guard_id] = Guard(
            id=guard_id,
            expression=f"lifecycle_extension_{index}_complete = TRUE",
        )

        spec.evidence[evidence_id] = Evidence(
            id=evidence_id,
            description=f"Lifecycle Extension Evidence {index}",
            required_for=(action_id,),
        )

        spec.transitions[transition_id] = Transition(
            id=transition_id,
            source=previous_state,
            action=action_id,
            target=state_id,
            guard=guard_id,
            evidence=(evidence_id,),
        )

        previous_state = state_id


def build_workload(
    family: str,
    target_additions: int,
    seed: int = 0,
) -> ContractSpec:
    """
    Build one deterministic workload from a fresh CRCF baseline copy.

    Args:
        family: "A", "B", or "C".
        target_additions: number of additional semantic records.
        seed: deterministic Family A allocation seed.

    Returns:
        A new ContractSpec. The original baseline is never mutated.
    """
    family = family.upper()

    if family not in {"A", "B", "C"}:
        raise ValueError("family must be one of: 'A', 'B', 'C'.")

    if not isinstance(target_additions, int) or target_additions < 0:
        raise ValueError("target_additions must be a non-negative integer.")

    spec = deepcopy(build_crcf_spec())

    if family == "A":
        _add_family_a(spec, target_additions, seed)

    elif family == "B":
        _add_family_b(spec, target_additions)

    else:
        _add_family_c(spec, target_additions)

    actual_additions = count_semantic_elements(spec) - 88
    if actual_additions != target_additions:
        raise AssertionError(
            f"Requested {target_additions} additions, "
            f"but constructed {actual_additions}."
        )

    return spec


def _solidity_identifier_collisions(spec: ContractSpec) -> list[str]:
    """
    Detect collisions in the constant namespaces emitted by the Solidity
    generator.

    The generator emits separate STATE_, ACTION_, and ROLE_ namespaces.
    Within each namespace, IDs are transformed using solidity_identifier()
    followed by uppercasing. Other specification components do not produce
    named constants in the current generator.
    """
    collisions: list[str] = []

    component_prefixes = {
        "states": "STATE",
        "actions": "ACTION",
        "roles": "ROLE",
    }

    for component, prefix in component_prefixes.items():
        owners: dict[str, str] = {}

        for item_id in sorted(getattr(spec, component)):
            safe = solidity_identifier(item_id).upper()
            generated_name = f"{prefix}_{safe}"
            previous = owners.get(generated_name)

            if previous is not None and previous != item_id:
                collisions.append(
                    f"Solidity constant-name collision in {component}: "
                    f"{previous!r} and {item_id!r} -> "
                    f"{generated_name!r}"
                )
            else:
                owners[generated_name] = item_id

    return collisions


def _permission_duplicates(spec: ContractSpec) -> list[str]:
    seen: set[tuple[str, str, tuple[str, ...]]] = set()
    issues: list[str] = []

    for permission in spec.permissions:
        key = (
            permission.role,
            permission.action,
            tuple(permission.states),
        )
        if key in seen:
            issues.append(f"Duplicate permission combination: {key!r}")
        seen.add(key)

    return issues


def _family_c_path_issues(spec: ContractSpec) -> list[str]:
    """Check the intended connected Family C extension path."""
    issues: list[str] = []

    transitions = [
        item for item in spec.transitions.values()
        if item.id.startswith("V2_C_TRANSITION_")
    ]

    transitions.sort(key=lambda item: item.id)

    if not transitions:
        return issues

    expected_source = "retired"

    for index, transition in enumerate(transitions, start=1):
        if transition.source != expected_source:
            issues.append(
                f"Family C transition {transition.id} has source "
                f"{transition.source!r}; expected {expected_source!r}."
            )

        expected_action = f"V2_C_ACTION_{index:04d}"
        expected_guard = f"V2_C_GUARD_{index:04d}"
        expected_evidence = f"V2_C_EVIDENCE_{index:04d}"
        expected_target = f"V2_C_STATE_{index:04d}"

        if transition.action != expected_action:
            issues.append(
                f"Family C transition {transition.id} has unexpected action."
            )

        if transition.guard != expected_guard:
            issues.append(
                f"Family C transition {transition.id} has unexpected guard."
            )

        if tuple(transition.evidence) != (expected_evidence,):
            issues.append(
                f"Family C transition {transition.id} has unexpected evidence."
            )

        if transition.target != expected_target:
            issues.append(
                f"Family C transition {transition.id} has unexpected target."
            )

        expected_source = expected_target

    return issues


def check_workload_integrity(
    spec: ContractSpec,
    family: str,
    baseline: ContractSpec | None = None,
) -> list[str]:
    """
    Return integrity issues; an empty list means all implemented checks pass.

    Checks:
        - structural validation;
        - dictionary key / record ID consistency;
        - unique permission combinations;
        - Solidity-sanitised identifier collisions;
        - Family A reference-count invariance;
        - Family C intended connected path.
    """
    family = family.upper()
    issues: list[str] = []

    if family not in {"A", "B", "C"}:
        return [f"Unknown workload family: {family!r}"]

    result = validate_structure(spec)
    if not result.valid:
        issues.extend(
            f"Structural validation: {issue.message}"
            for issue in result.issues
        )

    for component in (
        "parties",
        "roles",
        "actions",
        "obligations",
        "guards",
        "evidence",
        "states",
        "transitions",
    ):
        collection = getattr(spec, component)
        for key, record in collection.items():
            if key != record.id:
                issues.append(
                    f"{component}: dictionary key {key!r} "
                    f"does not match record ID {record.id!r}."
                )

    issues.extend(_permission_duplicates(spec))
    issues.extend(_solidity_identifier_collisions(spec))

    if family == "A":
        reference_baseline = baseline or build_crcf_spec()
        if count_references(spec) != count_references(reference_baseline):
            issues.append(
                "Family A must preserve the baseline reference count."
            )

    if family == "C":
        issues.extend(_family_c_path_issues(spec))

    return issues



def generated_identifier_inventory(spec: ContractSpec) -> dict[str, list[str]]:
    """List generated Solidity constants in their separate namespaces."""
    namespaces = {
        "STATE": spec.states,
        "ACTION": spec.actions,
        "ROLE": spec.roles,
    }
    return {
        prefix: sorted(
            f"{prefix}_{solidity_identifier(item_id).upper()}"
            for item_id in records
        )
        for prefix, records in namespaces.items()
    }


def state_name_support(spec: ContractSpec) -> dict[str, Any]:
    """Describe expected stateName source-generation coverage."""
    ordered_ids = sorted(state.id for state in spec.states.values())
    mapped_ids = list(ordered_ids)
    missing_ids = sorted(set(ordered_ids) - set(mapped_ids))

    return {
        "total_states": len(ordered_ids),
        "mapped_states": len(mapped_ids),
        "missing_state_ids": missing_ids,
        "complete": not missing_ids and len(mapped_ids) == len(ordered_ids),
        "mapping_order": ordered_ids,
    }


def build_manifest(
    spec: ContractSpec,
    family: str,
    seed: int = 0,
    baseline: ContractSpec | None = None,
) -> dict[str, Any]:
    """Build a deterministic, reproducible workload manifest."""
    family = family.upper()
    if family not in {"A", "B", "C"}:
        raise ValueError(f"Unknown workload family: {family!r}")

    baseline_spec = baseline if baseline is not None else build_crcf_spec()
    canonical = spec.canonical_json()
    baseline_canonical = baseline_spec.canonical_json()

    baseline_total = count_semantic_elements(baseline_spec)
    total = count_semantic_elements(spec)
    additions = total - baseline_total

    baseline_counts = component_counts(baseline_spec)
    counts = component_counts(spec)
    validation = validate_structure(spec)

    workload_id = f"{family}-add-{additions:03d}"
    if family == "A":
        workload_id += f"-seed-{seed}"

    return {
        "protocol": "TOSEM-RQ2-V2",
        "workload_id": workload_id,
        "family": family,
        "level": additions,
        "seed": seed if family == "A" else None,
        "baseline_fingerprint": sha256(
            baseline_canonical.encode("utf-8")
        ).hexdigest(),
        "baseline_semantic_elements": baseline_total,
        "semantic_elements": total,
        "additional_semantic_elements": additions,
        "baseline_reference_count": count_references(baseline_spec),
        "reference_count": count_references(spec),
        "component_counts": counts,
        "component_additions": {
            key: counts[key] - baseline_counts[key]
            for key in counts
        },
        "canonical_json_bytes": len(canonical.encode("utf-8")),
        "canonical_sha256": sha256(canonical.encode("utf-8")).hexdigest(),
        "generated_identifier_inventory": generated_identifier_inventory(spec),
        "structural_validation": {
            "valid": validation.valid,
            "error_count": validation.error_count,
            "warning_count": validation.warning_count,
        },
        "integrity_issues": check_workload_integrity(
            spec, family, baseline=baseline_spec
        ),
        "solidity_state_name_support": state_name_support(spec),
    }


def manifest_json(
    spec: ContractSpec,
    family: str,
    seed: int = 0,
    baseline: ContractSpec | None = None,
) -> str:
    """Return a stable, pretty-printed JSON manifest."""
    return json.dumps(
        build_manifest(spec, family, seed=seed, baseline=baseline),
        indent=2,
        sort_keys=True,
    )
