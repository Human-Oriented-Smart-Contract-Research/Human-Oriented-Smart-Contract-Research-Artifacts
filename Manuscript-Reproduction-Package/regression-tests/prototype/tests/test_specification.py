import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.specification import (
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


def build_minimal_spec() -> ContractSpec:
    spec = ContractSpec()

    spec.parties["PD"] = Party(
        "PD",
        "Project Developer",
    )

    spec.roles["developer"] = Role(
        "developer",
        "Project Developer",
    )

    spec.actions["measure"] = Action(
        "measure",
        "Measure",
    )

    spec.actions["verify"] = Action(
        "verify",
        "Verify",
    )

    spec.obligations["O1"] = Obligation(
        "O1",
        "PD",
        "measure",
        "Project Developer performs measurement.",
    )

    spec.guards["G1"] = Guard(
        "G1",
        "measurement_complete = TRUE",
    )

    spec.evidence["E1"] = Evidence(
        "E1",
        "Measurement evidence",
        ("measure",),
    )

    spec.states["registered"] = State(
        "registered",
        "Registered",
    )

    spec.states["measured"] = State(
        "measured",
        "Measured",
    )

    spec.transitions["T1"] = Transition(
        "T1",
        "registered",
        "measure",
        "measured",
        "G1",
        ("E1",),
    )

    spec.permissions.append(
        Permission(
            "developer",
            "measure",
            ("registered",),
        )
    )

    return spec


class TestContractSpecification(unittest.TestCase):

    def test_canonical_tuple_components_exist(self):
        spec = build_minimal_spec()

        self.assertEqual(len(spec.parties), 1)
        self.assertEqual(len(spec.roles), 1)
        self.assertEqual(len(spec.actions), 2)
        self.assertEqual(len(spec.obligations), 1)
        self.assertEqual(len(spec.guards), 1)
        self.assertEqual(len(spec.evidence), 1)
        self.assertEqual(len(spec.states), 2)
        self.assertEqual(len(spec.transitions), 1)
        self.assertEqual(len(spec.permissions), 1)

    def test_canonical_json_is_deterministic(self):
        spec = build_minimal_spec()

        first = spec.canonical_json()
        second = spec.canonical_json()

        self.assertEqual(first, second)

        parsed = json.loads(first)

        expected = {
            "parties",
            "roles",
            "actions",
            "obligations",
            "guards",
            "evidence",
            "states",
            "transitions",
            "permissions",
        }

        self.assertEqual(set(parsed.keys()), expected)

    def test_semantic_element_traceability_ids(self):
        spec = build_minimal_spec()

        ids = spec.semantic_element_ids()

        self.assertIn("P:PD", ids)
        self.assertIn("R:developer", ids)
        self.assertIn("A:measure", ids)
        self.assertIn("O:O1", ids)
        self.assertIn("G:G1", ids)
        self.assertIn("E:E1", ids)
        self.assertIn("Q:registered", ids)
        self.assertIn("T:T1", ids)


if __name__ == "__main__":
    unittest.main(verbosity=2)
