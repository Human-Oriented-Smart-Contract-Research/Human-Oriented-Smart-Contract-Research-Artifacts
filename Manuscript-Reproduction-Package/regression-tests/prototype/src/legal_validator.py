from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .legal_rules import LegalRule, legal_rule_registry


@dataclass(frozen=True)
class LegalValidationIssue:
    rule_id: str
    source: str
    message: str
    provenance: str
    severity: str = "ERROR"


@dataclass(frozen=True)
class LegalValidationResult:
    valid: bool
    issues: List[LegalValidationIssue]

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


def validate_legal(
    spec,
    rules: tuple[LegalRule, ...] | None = None,
) -> LegalValidationResult:
    """
    Validate the canonical specification against a bounded,
    explicitly encoded legal-rule set.

    This function does not interpret legislation.  It evaluates
    previously operationalised predicates.
    """
    if rules is None:
        rules = legal_rule_registry()

    issues: list[LegalValidationIssue] = []

    for rule in rules:
        try:
            satisfied = bool(rule.check(spec))
        except Exception as exc:
            satisfied = False
            issues.append(
                LegalValidationIssue(
                    rule_id=rule.id,
                    source=rule.source,
                    message=f"Rule evaluation failed: {exc}",
                    provenance=rule.provenance,
                )
            )
            continue

        if not satisfied:
            issues.append(
                LegalValidationIssue(
                    rule_id=rule.id,
                    source=rule.source,
                    message=rule.constraint_description,
                    provenance=rule.provenance,
                )
            )

    return LegalValidationResult(
        valid=(len(issues) == 0),
        issues=issues,
    )
