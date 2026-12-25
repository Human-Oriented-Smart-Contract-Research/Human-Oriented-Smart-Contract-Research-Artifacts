"""Unit tests for deterministic V2 scalability workload construction."""

import unittest

from prototype.src.crcf_case import build_crcf_spec
from prototype.src.specification import Action, Guard, Party, State
from experiments.scalability_v2.workload_generator import (
    WORKLOAD_LEVELS,
    build_manifest,
    build_workload,
    check_workload_integrity,
    component_counts,
    count_references,
    count_semantic_elements,
    _solidity_identifier_collisions,
)


class TestWorkloadGenerator(unittest.TestCase):

    def setUp(self):
        self.baseline = build_crcf_spec()
        self.baseline_json = self.baseline.canonical_json()

    def test_baseline_size_and_reference_count(self):
        self.assertEqual(count_semantic_elements(self.baseline), 88)
        self.assertEqual(count_references(self.baseline), 115)

    def test_all_families_construct_exact_requested_sizes(self):
        for family in ("A", "B", "C"):
            for level in WORKLOAD_LEVELS:
                with self.subTest(family=family, level=level):
                    spec = build_workload(family, level, seed=2026)
                    self.assertEqual(
                        count_semantic_elements(spec), 88 + level
                    )

    def test_family_a_preserves_reference_count(self):
        for level in WORKLOAD_LEVELS:
            with self.subTest(level=level):
                spec = build_workload("A", level, seed=2026)
                self.assertEqual(count_references(spec), 115)

    def test_family_b_constructs_valid_dependencies(self):
        for level in WORKLOAD_LEVELS:
            with self.subTest(level=level):
                spec = build_workload("B", level)
                self.assertEqual(
                    check_workload_integrity(
                        spec, "B", baseline=self.baseline
                    ),
                    [],
                )

    def test_family_c_constructs_connected_lifecycle_paths(self):
        for level in WORKLOAD_LEVELS:
            with self.subTest(level=level):
                spec = build_workload("C", level)
                self.assertEqual(
                    check_workload_integrity(
                        spec, "C", baseline=self.baseline
                    ),
                    [],
                )

    def test_generation_is_deterministic(self):
        for family in ("A", "B", "C"):
            for level in WORKLOAD_LEVELS:
                with self.subTest(family=family, level=level):
                    first = build_workload(family, level, seed=2026)
                    second = build_workload(family, level, seed=2026)
                    self.assertEqual(
                        first.canonical_json(),
                        second.canonical_json(),
                    )

    def test_baseline_is_not_mutated(self):
        for family in ("A", "B", "C"):
            for level in WORKLOAD_LEVELS:
                build_workload(family, level, seed=2026)
                self.assertEqual(
                    self.baseline.canonical_json(),
                    self.baseline_json,
                )

    def test_duplicate_permission_is_detected(self):
        spec = build_workload("B", 0)
        spec.permissions.append(spec.permissions[0])

        issues = check_workload_integrity(
            spec, "B", baseline=self.baseline
        )
        self.assertTrue(
            any("Duplicate permission combination" in issue for issue in issues)
        )

    def test_case_only_state_identifier_collision_is_detected(self):
        spec = build_crcf_spec()
        lower_id = "V2_TEST_case_probe"
        upper_id = "V2_TEST_CASE_PROBE"

        spec.states[lower_id] = State(lower_id, "Case lower")
        spec.states[upper_id] = State(upper_id, "Case upper")

        issues = _solidity_identifier_collisions(spec)

        self.assertTrue(
            any("STATE_V2_TEST_CASE_PROBE" in issue for issue in issues),
            issues,
        )

    def test_punctuation_state_identifier_collision_is_detected(self):
        spec = build_crcf_spec()
        hyphen_id = "V2_TEST_punct-probe"
        underscore_id = "V2_TEST_punct_probe"

        spec.states[hyphen_id] = State(hyphen_id, "Hyphen")
        spec.states[underscore_id] = State(underscore_id, "Underscore")

        issues = _solidity_identifier_collisions(spec)

        self.assertTrue(
            any("STATE_V2_TEST_PUNCT_PROBE" in issue for issue in issues),
            issues,
        )

    def test_same_identifier_across_constant_namespaces_is_not_a_collision(self):
        spec = build_crcf_spec()
        item_id = "V2_TEST_cross_probe"

        spec.states[item_id] = State(item_id, "Cross namespace state")
        spec.actions[item_id] = Action(item_id, "Cross namespace action")

        self.assertEqual(_solidity_identifier_collisions(spec), [])

    def test_non_constant_components_are_excluded_from_collision_checks(self):
        spec = build_crcf_spec()
        party_id = "V2_TEST_nonconstant-probe"
        guard_id = "V2_TEST_nonconstant_probe"

        spec.parties[party_id] = Party(party_id, "Test party")
        spec.guards[guard_id] = Guard(guard_id, "true")

        self.assertEqual(_solidity_identifier_collisions(spec), [])

    def test_invalid_family_is_rejected(self):
        with self.assertRaises(ValueError):
            build_workload("D", 10)

    def test_negative_addition_count_is_rejected(self):
        with self.assertRaises(ValueError):
            build_workload("A", -1)

    def test_family_c_rejects_non_multiple_of_five(self):
        with self.assertRaises(ValueError):
            build_workload("C", 11)

    def test_manifest_reports_counts_and_validation(self):
        spec = build_workload("B", 10)
        manifest = build_manifest(
            spec, "B", baseline=self.baseline
        )

        self.assertEqual(manifest["family"], "B")
        self.assertEqual(manifest["semantic_elements"], 98)
        self.assertEqual(manifest["additional_semantic_elements"], 10)
        self.assertEqual(manifest["baseline_reference_count"], 115)
        self.assertTrue(manifest["structural_validation"]["valid"])
        self.assertEqual(manifest["integrity_issues"], [])
        self.assertEqual(
            sum(component_counts(spec).values()), 98
        )


    def test_manifest_contains_deterministic_workload_identity(self):
        spec = build_workload("A", 10, seed=7)
        manifest = build_manifest(spec, "A", seed=7, baseline=self.baseline)
        self.assertEqual(manifest["workload_id"], "A-add-010-seed-7")
        self.assertEqual(manifest["level"], 10)
        self.assertEqual(manifest["seed"], 7)

    def test_non_seeded_families_have_null_seed(self):
        for family in ("B", "C"):
            with self.subTest(family=family):
                spec = build_workload(family, 10)
                manifest = build_manifest(
                    spec, family, seed=99, baseline=self.baseline
                )
                self.assertIsNone(manifest["seed"])
                self.assertEqual(manifest["workload_id"], f"{family}-add-010")

    def test_manifest_contains_baseline_fingerprint(self):
        from hashlib import sha256

        spec = build_workload("B", 10)
        manifest = build_manifest(spec, "B", baseline=self.baseline)
        expected = sha256(
            self.baseline.canonical_json().encode("utf-8")
        ).hexdigest()
        self.assertEqual(manifest["baseline_fingerprint"], expected)

    def test_manifest_identifier_inventory_has_separate_namespaces(self):
        spec = build_workload("A", 10, seed=1)
        manifest = build_manifest(spec, "A", seed=1, baseline=self.baseline)
        inventory = manifest["generated_identifier_inventory"]

        self.assertEqual(set(inventory), {"STATE", "ACTION", "ROLE"})
        for prefix, names in inventory.items():
            self.assertEqual(names, sorted(names))
            self.assertTrue(all(name.startswith(prefix + "_") for name in names))

    def test_manifest_reports_complete_state_name_source_coverage(self):
        for family in ("A", "B", "C"):
            with self.subTest(family=family):
                spec = build_workload(family, 10, seed=1)
                manifest = build_manifest(
                    spec, family, seed=1, baseline=self.baseline
                )
                support = manifest["solidity_state_name_support"]
                expected_ids = sorted(state.id for state in spec.states.values())

                self.assertEqual(support["total_states"], len(spec.states))
                self.assertEqual(support["mapped_states"], len(spec.states))
                self.assertEqual(support["mapping_order"], expected_ids)
                self.assertEqual(support["missing_state_ids"], [])
                self.assertTrue(support["complete"])

    def test_manifest_json_is_deterministic_and_accepts_baseline(self):
        from experiments.scalability_v2.workload_generator import manifest_json

        spec = build_workload("A", 10, seed=23)
        first = manifest_json(spec, "A", seed=23, baseline=self.baseline)
        second = manifest_json(spec, "A", seed=23, baseline=self.baseline)

        self.assertEqual(first, second)
        self.assertIn('"workload_id": "A-add-010-seed-23"', first)


if __name__ == "__main__":
    unittest.main()
