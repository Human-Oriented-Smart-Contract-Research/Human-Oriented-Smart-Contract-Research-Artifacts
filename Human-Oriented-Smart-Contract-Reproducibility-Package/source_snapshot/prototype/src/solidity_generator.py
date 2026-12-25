from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SPEC_PATH = ROOT / "data" / "crcf" / "crcf_contract_spec.json"
OUTPUT_PATH = ROOT / "contracts" / "generated" / "CRCFContract.sol"


def load_spec(path: Path = SPEC_PATH) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def solidity_identifier(value: str) -> str:
    """Convert a canonical identifier to a Solidity-safe identifier."""
    result = []
    for char in value:
        result.append(char if (char.isalnum() or char == "_") else "_")
    return "".join(result)


def state_constants(states: dict) -> str:
    ordered = sorted(states.values(), key=lambda x: x["id"])
    lines = []

    for index, state in enumerate(ordered):
        name = solidity_identifier(state["id"]).upper()
        lines.append(f"    uint8 internal constant STATE_{name} = {index};")

    return "\n".join(lines)


def solidity_string_literal(value: str) -> str:
    """Escape a Python string for use as a Solidity string literal."""
    escaped = (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )
    return f'"{escaped}"'


def state_name_function(states: dict) -> str:
    """Generate state-name branches using the canonical state ordering."""
    ordered = sorted(states.values(), key=lambda x: x["id"])
    lines = []

    for index, state in enumerate(ordered):
        name = solidity_string_literal(state["name"])
        lines.append(f"        if (state == {index}) return {name};")

    lines.append('        revert("unknown state");')
    return "\n".join(lines)


def action_constants(actions: dict) -> str:
    ordered = sorted(actions.values(), key=lambda x: x["id"])
    lines = []

    for index, action in enumerate(ordered):
        name = solidity_identifier(action["id"]).upper()
        lines.append(f"    uint8 internal constant ACTION_{name} = {index};")

    return "\n".join(lines)


def role_constants(roles: dict) -> str:
    ordered = sorted(roles.values(), key=lambda x: x["id"])
    lines = []

    for index, role in enumerate(ordered):
        name = solidity_identifier(role["id"]).upper()
        lines.append(f"    uint8 internal constant ROLE_{name} = {index};")

    return "\n".join(lines)


def state_value(states: dict, state_id: str) -> int:
    ordered = sorted(states.values(), key=lambda x: x["id"])
    for index, state in enumerate(ordered):
        if state["id"] == state_id:
            return index
    raise KeyError(state_id)


def action_value(actions: dict, action_id: str) -> int:
    ordered = sorted(actions.values(), key=lambda x: x["id"])
    for index, action in enumerate(ordered):
        if action["id"] == action_id:
            return index
    raise KeyError(action_id)


def role_value(roles: dict, role_id: str) -> int:
    ordered = sorted(roles.values(), key=lambda x: x["id"])
    for index, role in enumerate(ordered):
        if role["id"] == role_id:
            return index
    raise KeyError(role_id)


def transition_table(spec: dict) -> str:
    states = spec["states"]
    actions = spec["actions"]

    ordered = sorted(
        spec["transitions"].values(),
        key=lambda x: x["id"],
    )

    lines = []

    for transition in ordered:
        source = state_value(states, transition["source"])
        action = action_value(actions, transition["action"])
        target = state_value(states, transition["target"])

        lines.append(
            f"        if (currentState == {source} && action == {action}) "
            f"{{ currentState = {target}; return true; }}"
        )

    return "\n".join(lines)


def permission_table(spec: dict) -> str:
    states = spec["states"]
    actions = spec["actions"]
    roles = spec["roles"]

    ordered = sorted(
        spec["permissions"],
        key=lambda x: (
            x["role"],
            x["action"],
            tuple(x["states"]),
        ),
    )

    lines = []

    for permission in ordered:
        role = role_value(roles, permission["role"])
        action = action_value(actions, permission["action"])

        for state_id in permission["states"]:
            state = state_value(states, state_id)
            lines.append(
                f"        if (role == {role} && action == {action} "
                f"&& state == {state}) return true;"
            )

    return "\n".join(lines)


def generate(spec: dict | None = None) -> str:
    if spec is None:
        spec = load_spec()

    states = spec["states"]

    initial_state = state_value(states, "registered")

    contract = f"""// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/*
 * GENERATED ARTIFACT
 *
 * Source:
 *   data/crcf/crcf_contract_spec.json
 *
 * Semantic scope:
 *   Q = lifecycle states
 *   A = actions
 *   Gamma = canonical transitions
 *   Pi = role/action/state permissions
 *
 * This generated contract intentionally does not claim to execute the
 * richer guard, evidence, obligation, or legal-rule semantics contained
 * in the canonical specification. Those remain outside the current
 * Solidity conformance scope.
 */

contract CRCFContract {{

{state_constants(spec["states"])}

{action_constants(spec["actions"])}

{role_constants(spec["roles"])}

    uint8 public currentState = {initial_state};

    mapping(address => uint8) public roleOf;

    event TransitionExecuted(
        uint8 indexed action,
        uint8 indexed source,
        uint8 indexed target,
        address actor
    );

    error Unauthorized(uint8 role, uint8 action, uint8 state);
    error InvalidTransition(uint8 action, uint8 state);

    function assignRole(address account, uint8 role) external {{
        roleOf[account] = role;
    }}

    function execute(uint8 action) external {{
        uint8 role = roleOf[msg.sender];

        if (!authorized(role, action, currentState)) {{
            revert Unauthorized(role, action, currentState);
        }}

        uint8 source = currentState;

        if (!applyTransition(action)) {{
            revert InvalidTransition(action, currentState);
        }}

        emit TransitionExecuted(
            action,
            source,
            currentState,
            msg.sender
        );
    }}

    function authorized(
        uint8 role,
        uint8 action,
        uint8 state
    ) public pure returns (bool) {{
{permission_table(spec)}
        return false;
    }}

    function applyTransition(uint8 action)
        internal
        returns (bool)
    {{
{transition_table(spec)}
        return false;
    }}

    function stateName(uint8 state)
        external
        pure
        returns (string memory)
    {{
{state_name_function(states)}
    }}
}}
"""

    return contract


def main() -> None:
    spec = load_spec()
    generated = generate(spec)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(generated, encoding="utf-8")

    print(f"Generated: {OUTPUT_PATH}")
    print(f"States: {len(spec['states'])}")
    print(f"Actions: {len(spec['actions'])}")
    print(f"Transitions: {len(spec['transitions'])}")
    print(f"Permissions: {len(spec['permissions'])}")


if __name__ == "__main__":
    main()
