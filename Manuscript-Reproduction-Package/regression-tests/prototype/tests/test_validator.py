import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.crcf_case import build_crcf_spec
from src.validator import validate_structure


class TestStructuralValidator(unittest.TestCase):

    def setUp(self):
        self.spec = build_crcf_spec()

    def test_valid_crcf_specification(self):
        result = validate_structure(self.spec)

        self.assertTrue(result.valid)
        self.assertEqual(result.error_count, 0)

    def test_detects_unknown_transition_source(self):
        spec = copy.deepcopy(self.spec)

        spec.transitions["T_MEASURE"] = (
            spec.transitions["T_MEASURE"].__class__(
                "T_MEASURE",
                "does_not_exist",
                "measure",
                "measured",
                "G_MEASUREMENT_COMPLETE",
                ("E_MEASUREMENT",),
            )
        )

        result = validate_structure(spec)

        self.assertFalse(result.valid)
        self.assertTrue(
            any(
                issue.code == "T_SOURCE_REF"
                for issue in result.issues
            )
        )

    def test_detects_unknown_transition_action(self):
        spec = copy.deepcopy(self.spec)

        transition = spec.transitions["T_MEASURE"]

        spec.transitions["T_MEASURE"] = transition.__class__(
            transition.id,
            transition.source,
            "does_not_exist",
            transition.target,
            transition.guard,
            transition.evidence,
        )

        result = validate_structure(spec)

        self.assertFalse(result.valid)
        self.assertTrue(
            any(
                issue.code == "T_ACTION_REF"
                for issue in result.issues
            )
        )

    def test_detects_unknown_obligation_party(self):
        spec = copy.deepcopy(self.spec)

        obligation = spec.obligations["O_MEASURE"]

        spec.obligations["O_MEASURE"] = obligation.__class__(
            obligation.id,
            "does_not_exist",
            obligation.action,
            obligation.description,
        )

        result = validate_structure(spec)

        self.assertFalse(result.valid)
        self.assertTrue(
            any(
                issue.code == "O_PARTY_REF"
                for issue in result.issues
            )
        )

    def test_detects_unknown_permission_state(self):
        spec = copy.deepcopy(self.spec)

        permission = spec.permissions[0]

        spec.permissions[0] = permission.__class__(
            permission.role,
            permission.action,
            ("does_not_exist",),
        )

        result = validate_structure(spec)

        self.assertFalse(result.valid)
        self.assertTrue(
            any(
                issue.code == "PI_STATE_REF"
                for issue in result.issues
            )
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
