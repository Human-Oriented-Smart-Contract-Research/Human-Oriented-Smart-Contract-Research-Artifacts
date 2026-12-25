import unittest
from pathlib import Path

from prototype.src.solidity_generator import (
    load_spec,
    generate,
)


class TestSolidityGenerator(unittest.TestCase):

    def setUp(self):
        self.spec = load_spec()
        self.solidity = generate(self.spec)

    def test_canonical_inventory(self):
        self.assertEqual(len(self.spec["states"]), 13)
        self.assertEqual(len(self.spec["actions"]), 13)
        self.assertEqual(len(self.spec["transitions"]), 13)
        self.assertEqual(len(self.spec["permissions"]), 13)

    def test_all_states_are_generated(self):
        for state_id in self.spec["states"]:
            constant = f"STATE_{state_id.upper()}"
            self.assertIn(constant, self.solidity)

    def test_all_actions_are_generated(self):
        for action_id in self.spec["actions"]:
            constant = f"ACTION_{action_id.upper()}"
            self.assertIn(constant, self.solidity)

    def test_all_roles_are_generated(self):
        for role_id in self.spec["roles"]:
            constant = f"ROLE_{role_id.upper()}"
            self.assertIn(constant, self.solidity)

    def test_all_transitions_are_generated(self):
        for transition in self.spec["transitions"].values():
            source = self._state_value(transition["source"])
            action = self._action_value(transition["action"])
            target = self._state_value(transition["target"])

            expected = (
                f"currentState == {source} && action == {action}"
                f") {{ currentState = {target}; return true; }}"
            )

            self.assertIn(expected, self.solidity)

    def test_all_permissions_are_generated(self):
        for permission in self.spec["permissions"]:
            role = self._role_value(permission["role"])
            action = self._action_value(permission["action"])

            for state_id in permission["states"]:
                state = self._state_value(state_id)

                expected = (
                    f"role == {role} && action == {action} "
                    f"&& state == {state}"
                )

                self.assertIn(expected, self.solidity)

    def test_authorization_uses_parameter_not_storage(self):
        section = self.solidity[
            self.solidity.index("function authorized"):
            self.solidity.index("function applyTransition")
        ]

        self.assertIn("uint8 state", section)
        self.assertNotIn("currentState ==", section)

    def test_generated_artifact_header(self):
        self.assertIn("GENERATED ARTIFACT", self.solidity)
        self.assertIn("data/crcf/crcf_contract_spec.json", self.solidity)

    def test_richer_semantics_are_explicitly_out_of_scope(self):
        self.assertIn(
            "does not claim to execute the",
            self.solidity,
        )
        self.assertIn(
            "guard, evidence, obligation",
            self.solidity,
        )

    def _state_value(self, state_id):
        ordered = sorted(
            self.spec["states"].values(),
            key=lambda x: x["id"],
        )
        return next(
            index
            for index, state in enumerate(ordered)
            if state["id"] == state_id
        )

    def _action_value(self, action_id):
        ordered = sorted(
            self.spec["actions"].values(),
            key=lambda x: x["id"],
        )
        return next(
            index
            for index, action in enumerate(ordered)
            if action["id"] == action_id
        )

    def _role_value(self, role_id):
        ordered = sorted(
            self.spec["roles"].values(),
            key=lambda x: x["id"],
        )
        return next(
            index
            for index, role in enumerate(ordered)
            if role["id"] == role_id
        )


if __name__ == "__main__":
    unittest.main()
