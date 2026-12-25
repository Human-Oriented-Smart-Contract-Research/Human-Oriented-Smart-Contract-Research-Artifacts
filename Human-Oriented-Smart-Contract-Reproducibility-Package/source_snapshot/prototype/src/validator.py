from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .specification import ContractSpec


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    element: str
    message: str
    severity: str = "ERROR"


@dataclass
class ValidationResult:
    valid: bool
    issues: List[ValidationIssue]

    @property
    def error_count(self) -> int:
        return sum(
            1 for issue in self.issues
            if issue.severity == "ERROR"
        )

    @property
    def warning_count(self) -> int:
        return sum(
            1 for issue in self.issues
            if issue.severity == "WARNING"
        )


def validate_structure(spec: ContractSpec) -> ValidationResult:
    """
    Validate structural consistency of the canonical specification.

    This validator checks only representation and reference
    consistency. It does not interpret external law.
    """

    issues: List[ValidationIssue] = []

    party_ids = set(spec.parties)
    role_ids = set(spec.roles)
    action_ids = set(spec.actions)
    obligation_ids = set(spec.obligations)
    guard_ids = set(spec.guards)
    evidence_ids = set(spec.evidence)
    state_ids = set(spec.states)
    transition_ids = set(spec.transitions)

    # ---------------------------------------------------------
    # Obligations
    # ---------------------------------------------------------

    for obligation_id, obligation in spec.obligations.items():

        if obligation.party not in party_ids:
            issues.append(
                ValidationIssue(
                    "O_PARTY_REF",
                    obligation_id,
                    f"Unknown party '{obligation.party}' "
                    f"referenced by obligation.",
                )
            )

        if obligation.action not in action_ids:
            issues.append(
                ValidationIssue(
                    "O_ACTION_REF",
                    obligation_id,
                    f"Unknown action '{obligation.action}' "
                    f"referenced by obligation.",
                )
            )

    # ---------------------------------------------------------
    # Guards
    # ---------------------------------------------------------

    for guard_id, guard in spec.guards.items():

        if not guard.expression.strip():
            issues.append(
                ValidationIssue(
                    "G_EMPTY",
                    guard_id,
                    "Guard expression is empty.",
                )
            )

    # ---------------------------------------------------------
    # Evidence
    # ---------------------------------------------------------

    for evidence_id, evidence in spec.evidence.items():

        for action_id in evidence.required_for:

            if action_id not in action_ids:
                issues.append(
                    ValidationIssue(
                        "E_ACTION_REF",
                        evidence_id,
                        f"Unknown action '{action_id}' "
                        f"referenced by evidence.",
                    )
                )

    # ---------------------------------------------------------
    # Transitions
    # ---------------------------------------------------------

    for transition_id, transition in spec.transitions.items():

        if transition.source not in state_ids:
            issues.append(
                ValidationIssue(
                    "T_SOURCE_REF",
                    transition_id,
                    f"Unknown source state '{transition.source}'.",
                )
            )

        if transition.target not in state_ids:
            issues.append(
                ValidationIssue(
                    "T_TARGET_REF",
                    transition_id,
                    f"Unknown target state '{transition.target}'.",
                )
            )

        if transition.action not in action_ids:
            issues.append(
                ValidationIssue(
                    "T_ACTION_REF",
                    transition_id,
                    f"Unknown action '{transition.action}'.",
                )
            )

        if (
            transition.guard is not None
            and transition.guard not in guard_ids
        ):
            issues.append(
                ValidationIssue(
                    "T_GUARD_REF",
                    transition_id,
                    f"Unknown guard '{transition.guard}'.",
                )
            )

        for evidence_id in transition.evidence:

            if evidence_id not in evidence_ids:
                issues.append(
                    ValidationIssue(
                        "T_EVIDENCE_REF",
                        transition_id,
                        f"Unknown evidence '{evidence_id}'.",
                    )
                )

    # ---------------------------------------------------------
    # Permissions
    # ---------------------------------------------------------

    for index, permission in enumerate(spec.permissions):

        element = f"Pi:{index}"

        if permission.role not in role_ids:
            issues.append(
                ValidationIssue(
                    "PI_ROLE_REF",
                    element,
                    f"Unknown role '{permission.role}'.",
                )
            )

        if permission.action not in action_ids:
            issues.append(
                ValidationIssue(
                    "PI_ACTION_REF",
                    element,
                    f"Unknown action '{permission.action}'.",
                )
            )

        for state_id in permission.states:

            if state_id not in state_ids:
                issues.append(
                    ValidationIssue(
                        "PI_STATE_REF",
                        element,
                        f"Unknown state '{state_id}'.",
                    )
                )

    # ---------------------------------------------------------
    # Empty canonical components
    # ---------------------------------------------------------

    components = {
        "parties": party_ids,
        "roles": role_ids,
        "actions": action_ids,
        "states": state_ids,
    }

    for name, values in components.items():

        if not values:
            issues.append(
                ValidationIssue(
                    "EMPTY_COMPONENT",
                    name,
                    f"Required canonical component '{name}' is empty.",
                )
            )

    return ValidationResult(
        valid=not any(
            issue.severity == "ERROR"
            for issue in issues
        ),
        issues=issues,
    )
