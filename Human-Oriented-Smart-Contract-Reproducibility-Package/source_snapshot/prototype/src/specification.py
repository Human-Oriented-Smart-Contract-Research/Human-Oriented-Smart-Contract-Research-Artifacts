from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Set, Tuple
import json


@dataclass(frozen=True)
class Party:
    id: str
    name: str


@dataclass(frozen=True)
class Role:
    id: str
    name: str


@dataclass(frozen=True)
class Action:
    id: str
    name: str


@dataclass(frozen=True)
class Obligation:
    id: str
    party: str
    action: str
    description: str = ""


@dataclass(frozen=True)
class Guard:
    id: str
    expression: str


@dataclass(frozen=True)
class Evidence:
    id: str
    description: str
    required_for: Tuple[str, ...] = ()


@dataclass(frozen=True)
class State:
    id: str
    name: str


@dataclass(frozen=True)
class Transition:
    id: str
    source: str
    action: str
    target: str
    guard: str | None = None
    evidence: Tuple[str, ...] = ()


@dataclass(frozen=True)
class Permission:
    role: str
    action: str
    states: Tuple[str, ...]


@dataclass
class ContractSpec:
    """
    Canonical contractual specification

        S = (P, R, A, O, G, E, Q, Gamma, Pi)

    The specification is the semantic source from which downstream
    representations are derived.
    """

    parties: Dict[str, Party] = field(default_factory=dict)
    roles: Dict[str, Role] = field(default_factory=dict)
    actions: Dict[str, Action] = field(default_factory=dict)
    obligations: Dict[str, Obligation] = field(default_factory=dict)
    guards: Dict[str, Guard] = field(default_factory=dict)
    evidence: Dict[str, Evidence] = field(default_factory=dict)
    states: Dict[str, State] = field(default_factory=dict)
    transitions: Dict[str, Transition] = field(default_factory=dict)
    permissions: List[Permission] = field(default_factory=list)

    def canonical_dict(self) -> dict:
        """
        Return a deterministic JSON-compatible representation.
        Dictionary keys and permission ordering are canonicalized.
        """

        def sorted_dict(values):
            return {
                key: asdict(values[key])
                for key in sorted(values)
            }

        permissions = [
            asdict(p)
            for p in sorted(
                self.permissions,
                key=lambda p: (
                    p.role,
                    p.action,
                    tuple(p.states),
                ),
            )
        ]

        return {
            "parties": sorted_dict(self.parties),
            "roles": sorted_dict(self.roles),
            "actions": sorted_dict(self.actions),
            "obligations": sorted_dict(self.obligations),
            "guards": sorted_dict(self.guards),
            "evidence": sorted_dict(self.evidence),
            "states": sorted_dict(self.states),
            "transitions": sorted_dict(self.transitions),
            "permissions": permissions,
        }

    def canonical_json(self) -> str:
        return json.dumps(
            self.canonical_dict(),
            indent=2,
            sort_keys=True,
        )

    def semantic_element_ids(self) -> Set[str]:
        """
        Return identifiers of all canonical semantic elements.
        Prefixes preserve element type and prevent identifier collisions.
        """
        result: Set[str] = set()

        for prefix, values in (
            ("P", self.parties),
            ("R", self.roles),
            ("A", self.actions),
            ("O", self.obligations),
            ("G", self.guards),
            ("E", self.evidence),
            ("Q", self.states),
            ("T", self.transitions),
        ):
            result.update(f"{prefix}:{key}" for key in values)

        for permission in self.permissions:
            result.add(
                "Pi:"
                f"{permission.role}:"
                f"{permission.action}:"
                f"{','.join(permission.states)}"
            )

        return result

    def write_json(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(self.canonical_json())
            handle.write("\n")
