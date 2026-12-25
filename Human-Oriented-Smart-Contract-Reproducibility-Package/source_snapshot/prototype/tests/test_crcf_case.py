import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.crcf_case import build_crcf_spec


class TestCRCFCase(unittest.TestCase):

    def setUp(self):
        self.spec = build_crcf_spec()

    def test_expected_parties(self):
        expected = {
            "PD",
            "CBV",
            "CR",
            "B",
            "BR",
            "RG",
            "A",
        }

        self.assertEqual(set(self.spec.parties.keys()), expected)

    def test_expected_lifecycle_states(self):
        expected = {
            "registered",
            "measured",
            "verified",
            "certified",
            "issued",
            "listed",
            "transferred",
            "retired",
            "rejected",
            "challenged",
            "suspended",
            "disputed",
            "cancelled",
        }

        self.assertEqual(set(self.spec.states.keys()), expected)

    def test_normal_lifecycle_is_present(self):
        expected = [
            ("registered", "measure", "measured"),
            ("measured", "verify", "verified"),
            ("verified", "certify", "certified"),
            ("certified", "issue", "issued"),
            ("issued", "list", "listed"),
            ("listed", "transfer", "transferred"),
            ("transferred", "retire", "retired"),
        ]

        actual = [
            (
                t.source,
                t.action,
                t.target,
            )
            for t in self.spec.transitions.values()
            if t.id != "T_REGISTER"
        ]

        for transition in expected:
            self.assertIn(transition, actual)

    def test_exceptional_transitions_are_present(self):
        expected = [
            ("measured", "reject", "rejected"),
            ("verified", "challenge", "challenged"),
            ("issued", "suspend", "suspended"),
            ("transferred", "dispute", "disputed"),
            ("issued", "cancel", "cancelled"),
        ]

        actual = [
            (
                t.source,
                t.action,
                t.target,
            )
            for t in self.spec.transitions.values()
        ]

        for transition in expected:
            self.assertIn(transition, actual)

    def test_canonical_serialization_is_json(self):
        text = self.spec.canonical_json()
        parsed = json.loads(text)

        self.assertEqual(
            set(parsed.keys()),
            {
                "parties",
                "roles",
                "actions",
                "obligations",
                "guards",
                "evidence",
                "states",
                "transitions",
                "permissions",
            },
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
