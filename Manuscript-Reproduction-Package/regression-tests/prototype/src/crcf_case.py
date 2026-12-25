from __future__ import annotations

import json
from pathlib import Path

from .specification import (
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


def build_crcf_spec() -> ContractSpec:
    """
    Construct the canonical specification for the EU CRCF
    carbon-removal lifecycle case study.

    This artifact encodes the contractual/lifecycle structure
    used for software-engineering evaluation. It does not
    claim to encode the entirety of EU law.
    """

    spec = ContractSpec()

    # ---------------------------------------------------------
    # Parties
    # ---------------------------------------------------------

    parties = {
        "PD": "Project Developer",
        "CBV": "Independent Certification Body / Verifier",
        "CR": "Certification / Registry",
        "B": "Buyer",
        "BR": "Broker / Market Intermediary",
        "RG": "Regulatory Authority",
        "A": "Auditor",
    }

    for party_id, name in parties.items():
        spec.parties[party_id] = Party(party_id, name)

    # ---------------------------------------------------------
    # Roles
    # ---------------------------------------------------------

    roles = {
        "developer": "Project Developer",
        "verifier": "Independent Certification Body / Verifier",
        "registry": "Certification / Registry",
        "buyer": "Buyer",
        "broker": "Broker / Market Intermediary",
        "regulator": "Regulatory Authority",
        "auditor": "Auditor",
    }

    for role_id, name in roles.items():
        spec.roles[role_id] = Role(role_id, name)

    # ---------------------------------------------------------
    # Lifecycle actions
    # ---------------------------------------------------------

    actions = {
        "register": "Register",
        "measure": "Measure",
        "verify": "Verify",
        "certify": "Certify",
        "issue": "Issue",
        "list": "List",
        "transfer": "Transfer",
        "retire": "Retire",
        "reject": "Reject",
        "challenge": "Challenge",
        "suspend": "Suspend",
        "dispute": "Dispute",
        "cancel": "Cancel",
    }

    for action_id, name in actions.items():
        spec.actions[action_id] = Action(action_id, name)

    # ---------------------------------------------------------
    # Contractual obligations
    # ---------------------------------------------------------

    obligations = {
        "O_REGISTER": (
            "PD",
            "register",
            "Project Developer registers the project."
        ),
        "O_MEASURE": (
            "PD",
            "measure",
            "Project Developer provides measurement information."
        ),
        "O_VERIFY": (
            "CBV",
            "verify",
            "Independent verifier performs verification."
        ),
        "O_CERTIFY": (
            "CBV",
            "certify",
            "Certification body certifies a verified project."
        ),
        "O_ISSUE": (
            "CR",
            "issue",
            "Registry issues certified units."
        ),
        "O_LIST": (
            "BR",
            "list",
            "Market intermediary lists eligible units."
        ),
        "O_TRANSFER": (
            "B",
            "transfer",
            "Buyer participates in an authorized transfer."
        ),
        "O_RETIRE": (
            "B",
            "retire",
            "Buyer retires an eligible unit."
        ),
    }

    for obligation_id, (party, action, description) in obligations.items():
        spec.obligations[obligation_id] = Obligation(
            obligation_id,
            party,
            action,
            description,
        )

    # ---------------------------------------------------------
    # Guards
    # ---------------------------------------------------------

    guards = {
        "G_MEASUREMENT_COMPLETE":
            "measurement_complete = TRUE",

        "G_VERIFICATION_COMPLETE":
            "verification_complete = TRUE",

        "G_CERTIFICATION_COMPLETE":
            "certification_complete = TRUE",

        "G_ISSUED":
            "issued = TRUE",

        "G_LISTED":
            "listed = TRUE",

        "G_TRANSFERABLE":
            "transferable = TRUE",

        "G_NOT_RETIRED":
            "retired = FALSE",
    }

    for guard_id, expression in guards.items():
        spec.guards[guard_id] = Guard(
            guard_id,
            expression,
        )

    # ---------------------------------------------------------
    # Evidence
    # ---------------------------------------------------------

    evidence = {
        "E_REGISTRATION":
            (
                "Project registration evidence",
                ("register",),
            ),

        "E_MEASUREMENT":
            (
                "Measurement evidence",
                ("measure",),
            ),

        "E_VERIFICATION":
            (
                "Independent verification evidence",
                ("verify",),
            ),

        "E_CERTIFICATION":
            (
                "Certification evidence",
                ("certify",),
            ),

        "E_ISSUANCE":
            (
                "Registry issuance evidence",
                ("issue",),
            ),

        "E_TRANSFER":
            (
                "Transfer evidence",
                ("transfer",),
            ),

        "E_RETIREMENT":
            (
                "Retirement evidence",
                ("retire",),
            ),
    }

    for evidence_id, (description, required_for) in evidence.items():
        spec.evidence[evidence_id] = Evidence(
            evidence_id,
            description,
            required_for,
        )

    # ---------------------------------------------------------
    # Lifecycle states
    # ---------------------------------------------------------

    states = [
        ("registered", "Registered"),
        ("measured", "Measured"),
        ("verified", "Verified"),
        ("certified", "Certified"),
        ("issued", "Issued"),
        ("listed", "Listed"),
        ("transferred", "Transferred"),
        ("retired", "Retired"),
        ("rejected", "Rejected"),
        ("challenged", "Challenged"),
        ("suspended", "Suspended"),
        ("disputed", "Disputed"),
        ("cancelled", "Cancelled"),
    ]

    for state_id, name in states:
        spec.states[state_id] = State(state_id, name)

    # ---------------------------------------------------------
    # Normal lifecycle transitions
    # ---------------------------------------------------------

    transitions = [
        (
            "T_REGISTER",
            "registered",
            "register",
            "registered",
            None,
            ("E_REGISTRATION",),
        ),
        (
            "T_MEASURE",
            "registered",
            "measure",
            "measured",
            "G_MEASUREMENT_COMPLETE",
            ("E_MEASUREMENT",),
        ),
        (
            "T_VERIFY",
            "measured",
            "verify",
            "verified",
            "G_MEASUREMENT_COMPLETE",
            ("E_VERIFICATION",),
        ),
        (
            "T_CERTIFY",
            "verified",
            "certify",
            "certified",
            "G_VERIFICATION_COMPLETE",
            ("E_CERTIFICATION",),
        ),
        (
            "T_ISSUE",
            "certified",
            "issue",
            "issued",
            "G_CERTIFICATION_COMPLETE",
            ("E_ISSUANCE",),
        ),
        (
            "T_LIST",
            "issued",
            "list",
            "listed",
            "G_ISSUED",
            (),
        ),
        (
            "T_TRANSFER",
            "listed",
            "transfer",
            "transferred",
            "G_TRANSFERABLE",
            ("E_TRANSFER",),
        ),
        (
            "T_RETIRE",
            "transferred",
            "retire",
            "retired",
            "G_NOT_RETIRED",
            ("E_RETIREMENT",),
        ),
    ]

    # ---------------------------------------------------------
    # Exceptional transitions
    # ---------------------------------------------------------

    exceptional_transitions = [
        (
            "T_REJECT",
            "measured",
            "reject",
            "rejected",
            None,
            (),
        ),
        (
            "T_CHALLENGE",
            "verified",
            "challenge",
            "challenged",
            None,
            (),
        ),
        (
            "T_SUSPEND",
            "issued",
            "suspend",
            "suspended",
            None,
            (),
        ),
        (
            "T_DISPUTE",
            "transferred",
            "dispute",
            "disputed",
            None,
            (),
        ),
        (
            "T_CANCEL",
            "issued",
            "cancel",
            "cancelled",
            None,
            (),
        ),
    ]

    all_transitions = transitions + exceptional_transitions

    for (
        transition_id,
        source,
        action,
        target,
        guard,
        evidence_ids,
    ) in all_transitions:
        spec.transitions[transition_id] = Transition(
            transition_id,
            source,
            action,
            target,
            guard,
            evidence_ids,
        )

    # ---------------------------------------------------------
    # Permissions
    # ---------------------------------------------------------

    permissions = [
        Permission(
            "developer",
            "register",
            ("registered",),
        ),
        Permission(
            "developer",
            "measure",
            ("registered",),
        ),
        Permission(
            "verifier",
            "verify",
            ("measured",),
        ),
        Permission(
            "verifier",
            "certify",
            ("verified",),
        ),
        Permission(
            "registry",
            "issue",
            ("certified",),
        ),
        Permission(
            "broker",
            "list",
            ("issued",),
        ),
        Permission(
            "buyer",
            "transfer",
            ("listed",),
        ),
        Permission(
            "buyer",
            "retire",
            ("transferred",),
        ),
        Permission(
            "verifier",
            "reject",
            ("measured",),
        ),
        Permission(
            "buyer",
            "challenge",
            ("verified",),
        ),
        Permission(
            "registry",
            "suspend",
            ("issued",),
        ),
        Permission(
            "buyer",
            "dispute",
            ("transferred",),
        ),
        Permission(
            "registry",
            "cancel",
            ("issued",),
        ),
    ]

    spec.permissions.extend(permissions)

    return spec


def main() -> None:
    output = Path("data/crcf/crcf_contract_spec.json")
    output.parent.mkdir(parents=True, exist_ok=True)

    spec = build_crcf_spec()
    spec.write_json(str(output))

    print(f"Wrote {output}")
    print(f"Parties:      {len(spec.parties)}")
    print(f"Roles:        {len(spec.roles)}")
    print(f"Actions:      {len(spec.actions)}")
    print(f"Obligations:  {len(spec.obligations)}")
    print(f"Guards:       {len(spec.guards)}")
    print(f"Evidence:     {len(spec.evidence)}")
    print(f"States:       {len(spec.states)}")
    print(f"Transitions:  {len(spec.transitions)}")
    print(f"Permissions:  {len(spec.permissions)}")
    print(f"Elements:     {len(spec.semantic_element_ids())}")


if __name__ == "__main__":
    main()
