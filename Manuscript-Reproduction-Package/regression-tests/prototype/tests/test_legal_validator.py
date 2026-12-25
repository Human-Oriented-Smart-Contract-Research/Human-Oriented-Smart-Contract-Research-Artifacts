from __future__ import annotations

import copy
import unittest
from dataclasses import replace

from prototype.src.crcf_case import build_crcf_spec
from prototype.src.legal_validator import validate_legal


class TestLegalValidator(unittest.TestCase):

    def setUp(self):
        self.spec = build_crcf_spec()

    def test_baseline_crcf_spec_is_legally_valid_under_encoded_rules(self):
        result = validate_legal(self.spec)

        self.assertTrue(result.valid)
        self.assertEqual(result.error_count, 0)

    def test_malformed_certification_transition_source_is_detected(self):
        spec = copy.deepcopy(self.spec)

        transition = spec.transitions["T_CERTIFY"]

        spec.transitions["T_CERTIFY"] = replace(
            transition,
            source="measured",
        )

        result = validate_legal(spec)

        self.assertFalse(result.valid)
        self.assertTrue(
            any(issue.rule_id == "CRCF-ART3-B"
                for issue in result.issues)
        )

    def test_missing_independent_verification_evidence_is_detected(self):
        spec = copy.deepcopy(self.spec)

        transition = spec.transitions["T_VERIFY"]

        spec.transitions["T_VERIFY"] = replace(
            transition,
            evidence=(),
        )

        result = validate_legal(spec)

        self.assertFalse(result.valid)
        self.assertTrue(
            any(issue.rule_id == "CRCF-ART3-B"
                for issue in result.issues)
        )


    def test_issuance_before_certification_is_detected(self):
        spec = copy.deepcopy(self.spec)

        transition = spec.transitions["T_ISSUE"]

        spec.transitions["T_ISSUE"] = replace(
            transition,
            source="verified",
        )

        result = validate_legal(spec)

        self.assertFalse(result.valid)
        self.assertTrue(
            any(issue.rule_id == "CRCF-ART12-4-ISSUE"
                for issue in result.issues)
        )

    def test_missing_certification_transition_is_detected(self):
        spec = copy.deepcopy(self.spec)

        del spec.transitions["T_CERTIFY"]

        result = validate_legal(spec)

        self.assertFalse(result.valid)
        self.assertTrue(
            any(issue.rule_id == "CASE-LIFECYCLE-ORDER"
                for issue in result.issues)
        )

    def test_malformed_existing_verification_transition_is_detected(self):
        spec = copy.deepcopy(self.spec)

        transition = spec.transitions["T_VERIFY"]
        spec.transitions["T_VERIFY"] = replace(
            transition,
            target="certified",
        )

        result = validate_legal(spec)

        self.assertFalse(result.valid)
        self.assertTrue(
            any(issue.rule_id == "CASE-LIFECYCLE-ORDER"
                for issue in result.issues)
        )

    def test_retirement_before_transfer_is_detected(self):
        spec = copy.deepcopy(self.spec)

        transition = spec.transitions["T_RETIRE"]

        spec.transitions["T_RETIRE"] = replace(
            transition,
            source="issued",
        )

        result = validate_legal(spec)

        self.assertFalse(result.valid)
        self.assertTrue(
            any(issue.rule_id == "CASE-RETIRE-AFTER-TRANSFER"
                for issue in result.issues)
        )

    def test_distinct_lifecycle_states_are_required(self):
        spec = copy.deepcopy(self.spec)

        del spec.states["retired"]

        result = validate_legal(spec)

        self.assertFalse(result.valid)
        self.assertTrue(
            any(
                issue.rule_id == "CASE-DISTINCT-LIFECYCLE-STATES"
                for issue in result.issues
            )
        )


if __name__ == "__main__":
    unittest.main()
