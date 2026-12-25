from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class LegalRule:
    """
    Machine-checkable representation of a bounded legal constraint.

    The validator evaluates the operational predicate against the
    canonical ContractSpec.  Legal interpretation remains external
    to this executable predicate.
    """

    id: str
    source: str
    version: str
    effective_date: str
    scope: str
    predicate_description: str
    constraint_description: str
    provenance: str
    check: Callable


# ---------------------------------------------------------------------------
# CRCF rules selected for the prototype
#
# These are deliberately restricted to requirements that can be represented
# using the current canonical lifecycle specification.
# ---------------------------------------------------------------------------

def _has_transition(spec, transition_id: str) -> bool:
    return transition_id in spec.transitions


def _transition(spec, transition_id: str):
    return spec.transitions.get(transition_id)


def rule_r01_independent_verification(spec) -> bool:
    """
    Regulation (EU) 2024/3012, Article 3(b).

    Certification eligibility requires independent verification.

    Operationalisation for this prototype:
    the canonical lifecycle contains an explicit verification transition
    carrying independent-verification evidence, followed by certification
    from the verified state.
    """
    verify = _transition(spec, "T_VERIFY")
    certify = _transition(spec, "T_CERTIFY")

    if verify is None or certify is None:
        return False

    verification_evidence = {
        eid
        for eid, evidence in spec.evidence.items()
        if "independent verification" in evidence.description.lower()
        and "verify" in evidence.required_for
    }

    return (
        verify.source == "measured"
        and verify.target == "verified"
        and verify.action == "verify"
        and bool(set(verify.evidence) & verification_evidence)
        and certify.source == "verified"
        and certify.target == "certified"
    )


def rule_r02_certification_before_issuance(spec) -> bool:
    """
    Regulation (EU) 2024/3012, Article 12(4).

    Units are issued only after the relevant certified state has been
    reached.  The prototype operationalises this as the issuance
    transition originating in the Certified state.
    """
    transition = _transition(spec, "T_ISSUE")
    if transition is None:
        return False

    return transition.source == "certified"


def rule_r03_no_issue_before_certification(spec) -> bool:
    """
    Case-study operationalisation of the verification-certification-
    issuance lifecycle.

    Check that the three transitions form the expected state chain.
    This is a structural consistency check, not a complete legal
    compliance check under Regulation (EU) 2024/3012.
    """
    expected = {
        "T_VERIFY": ("measured", "verified"),
        "T_CERTIFY": ("verified", "certified"),
        "T_ISSUE": ("certified", "issued"),
    }

    for transition_id, (expected_source, expected_target) in expected.items():
        transition = _transition(spec, transition_id)
        if transition is None:
            return False
        if (
            transition.source != expected_source
            or transition.target != expected_target
        ):
            return False

    return True


def rule_r04_no_retirement_before_transfer(spec) -> bool:
    """
    Lifecycle constraint derived from the case representation.

    A unit represented by this case study reaches retirement only
    after transfer.  This is retained as a lifecycle constraint and
    is NOT presented as a standalone statutory rule.
    """
    transition = _transition(spec, "T_RETIRE")
    if transition is None:
        return False

    return transition.source == "transferred"


def rule_r05_registry_distinguishes_unit_lifecycle(spec) -> bool:
    """
    Case-study model-design constraint.

    The specification retains separate certified, issued and retired
    lifecycle states. This check does not verify the statutory
    distinction between categories of carbon-removal units.
    """
    return (
        "certified" in spec.states
        and "issued" in spec.states
        and "retired" in spec.states
    )


LEGAL_RULES = (
    LegalRule(
        id="CRCF-ART3-B",
        source="Regulation (EU) 2024/3012",
        version="2024/3012",
        effective_date="2024-12-26",
        scope="Certification eligibility",
        predicate_description=(
            "Certification depends on independently verified activity."
        ),
        constraint_description=(
            "The verification transition carries independent-verification "
            "evidence and leads to the verified state; the subsequent "
            "certification transition originates from the verified state."
        ),
        provenance=(
            "Regulation (EU) 2024/3012, Article 3(b)"
        ),
        check=rule_r01_independent_verification,
    ),
    LegalRule(
        id="CRCF-ART12-4-ISSUE",
        source="Regulation (EU) 2024/3012",
        version="2024/3012",
        effective_date="2024-12-26",
        scope="Certified-unit issuance",
        predicate_description=(
            "The encoded issuance transition originates from the "
            "certified lifecycle state; this is a partial structural "
            "operationalisation of the issuance prerequisite."
        ),
        constraint_description=(
            "The issuance transition originates from the certified state."
        ),
        provenance=(
            "Regulation (EU) 2024/3012, Article 12(4)"
        ),
        check=rule_r02_certification_before_issuance,
    ),
    LegalRule(
        id="CASE-LIFECYCLE-ORDER",
        source="Case-study lifecycle model",
        version="1.0",
        effective_date="2026-09-07",
        scope="Case-study lifecycle consistency",
        predicate_description=(
            "The encoded verification, certification and issuance "
            "transitions form the expected state chain."
        ),
        constraint_description=(
            "T_VERIFY maps measured to verified, T_CERTIFY maps verified "
            "to certified, and T_ISSUE maps certified to issued."
        ),
        provenance=(
            "Case-study lifecycle specification informed by the CRCF; "
            "not presented as a complete statutory ordering check"
        ),
        check=rule_r03_no_issue_before_certification,
    ),
    LegalRule(
        id="CASE-RETIRE-AFTER-TRANSFER",
        source="Case-study lifecycle model",
        version="1.0",
        effective_date="2026-09-07",
        scope="Case lifecycle",
        predicate_description=(
            "Retirement follows transfer in the represented lifecycle."
        ),
        constraint_description=(
            "The retirement transition originates from the transferred state."
        ),
        provenance=(
            "Case-study lifecycle specification; not asserted as an "
            "independent statutory requirement"
        ),
        check=rule_r04_no_retirement_before_transfer,
    ),
    LegalRule(
        id="CASE-DISTINCT-LIFECYCLE-STATES",
        source="Case-study lifecycle model",
        version="1.0",
        effective_date="2026-09-07",
        scope="Lifecycle-state representation",
        predicate_description=(
            "The case-study model retains separate certified, issued "
            "and retired lifecycle states."
        ),
        constraint_description=(
            "The specification contains the certified, issued and retired "
            "state identifiers; this does not check statutory unit categories."
        ),
        provenance=(
            "Case-study model-design constraint; not asserted as a "
            "direct operationalisation of Article 12(4)"
        ),
        check=rule_r05_registry_distinguishes_unit_lifecycle,
    ),
)


def legal_rule_registry() -> tuple[LegalRule, ...]:
    return LEGAL_RULES
