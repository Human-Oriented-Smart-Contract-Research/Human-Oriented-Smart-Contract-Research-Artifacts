# V2 Workload Design
## Specification Growth and Reference Complexity

**Version:** 1.0
**Parent protocol:** PROTOCOL.md, version 1.0
**Status:** Design specification; workload generator, integrity checks and manifest implementation completed. Benchmark runner and experimental measurements remain pending.

---

## 1. Baseline

The immutable experimental baseline is the existing CRCF specification
with 88 semantic elements:

| Component | Baseline |
|---|---:|
| Parties | 7 |
| Roles | 7 |
| Actions | 13 |
| Obligations | 8 |
| Guards | 7 |
| Evidence | 7 |
| States | 13 |
| Transitions | 13 |
| Permissions | 13 |
| Total | 88 |

The workload generator must construct a fresh copy of the baseline for
each workload. It must never mutate the baseline object or its source
case definition.

Existing baseline identifiers and their meanings must be preserved.

## 2. Complexity measures

### 2.1 Semantic element count

N(S) = |P| + |R| + |A| + |O| + |G| + |E| + |Q| + |Gamma| + |Pi|

The generator must report every component count and N(S).

### 2.2 Reference count

For the current ContractSpec representation:

R(S) =
    2|O|
    + sum over e in E of len(e.required_for)
    + sum over t in Gamma of
        (3 + indicator(t.guard is not None) + len(t.evidence))
    + sum over p in Pi of (2 + len(p.states))

Interpretation:

- Each obligation contributes its party and action references.
- Each evidence item contributes its required_for action references.
- Each transition contributes source-state, action and target-state
  references, optional guard reference, and evidence references.
- Each permission contributes role and action references and its
  permitted-state references.

This is a model-reference count, not a measure of semantic importance,
legal complexity or computational cost.

The implementation must test this calculation against manually
calculated small examples.

## 3. Workload family A: independent collection growth

Purpose: examine processing as collections grow without adding
inter-element references.

Eligible additions:

- Parties with unique identifiers.
- Roles with unique identifiers.
- Actions with unique identifiers.
- Guards with unique identifiers and nonempty expressions.
- States with unique identifiers.
- Evidence with unique identifiers and empty required_for tuples.

No new obligations, transitions or permissions are added in this family.

No existing baseline element is changed.

The generator must record the number of additions in each eligible
component. It must not claim that all component types grow equally.

Reference count should remain unchanged because the added records
introduce no references.

## 4. Workload family B: dependency-aware growth

Purpose: examine processing as valid references are introduced.

Permitted additions include:

- Obligations referencing valid parties and actions.
- Evidence referencing valid actions.
- Transitions referencing valid source states, target states and actions,
  with optional valid guards and evidence.
- Permissions referencing valid roles, actions and states.

Generated identifiers must be unique.

All baseline records must remain unchanged.

Additional transitions in this family may use existing baseline states.
They are reference-connected extensions, not automatically claims of
a newly defined lifecycle path.

The generator must report:
- component counts;
- total semantic element count;
- total reference count;
- reference count by component;
- structural validation outcome.

## 5. Workload family C: lifecycle-integrated growth

Purpose: examine specifications extended with meaningful lifecycle paths.

Each generated lifecycle extension must document:

- its new state identifiers;
- its action identifiers;
- its transition identifiers;
- its source and target states;
- any guard and evidence references;
- its intended path;
- its entry and exit points.

The integrity checker must verify:
- every referenced state exists;
- every referenced action exists;
- every referenced guard exists when specified;
- every referenced evidence item exists;
- the intended path is connected;
- no identifier collides with a baseline identifier.

A structurally valid transition set is not, by itself, proof of
lifecycle integration. The intended path must be checked explicitly.

## 6. Extension levels

Initial target levels:

| Level | Target additional elements |
|---|---:|
| L0 | 0 |
| L1 | 10 |
| L2 | 25 |
| L3 | 50 |
| L4 | 100 |

These are targets, not permission to create invalid or meaningless
elements.

The generator must report actual additions and actual total size.
If a family cannot attain a target under its construction constraints,
the workload must record the reason. It must not silently pad the
specification.

Each family and level must have a stable workload identifier.

## 7. Legal-rule workload separation

Specification-growth workloads and legal-rule-growth workloads are
separate experimental dimensions.

The baseline five rules must remain identifiable and unchanged.

Additional legal predicates must have:
- unique identifiers;
- documented predicate descriptions;
- documented computational characteristics;
- explicit provenance classification;
- independent tests.

Synthetic case-study predicates must not be described as statutory
requirements.

Rule-count scaling and predicate-complexity scaling must be generated
and measured independently before any combined experiment.

## 8. Solidity generator boundary

Python source-generation time may be measured for each valid workload.

The Solidity generator dynamically generates the stateName() mapping
from the specification's states. States are ordered consistently with
the generated state constants and state_value() mapping. The generator
preserves the unknown-state revert behaviour.

Regression tests verify state-name mapping for the baseline specification,
extended Family A and Family C workloads, and the largest tested extensions.
String-literal escaping and unknown-state handling are also tested.

These tests establish source-generation completeness for the tested
state inventories. They do not establish Solidity compilation,
execution correctness, lifecycle equivalence or legal compliance.

Compilation and behavioural conformance require separate tests.

## 9. Determinism and integrity

The generator must accept an explicit seed and produce deterministic
workloads for the same baseline, family, level and seed.

Each workload must include a machine-readable manifest containing:

- workload identifier;
- family and level;
- seed;
- baseline fingerprint;
- component counts;
- total semantic element count;
- total reference count;
- generated identifier inventory;
- structural validation result;
- family-specific integrity result;
- Solidity state-name support indicator.

The fields above define the manifest contract. The current
build_manifest() implementation emits these fields, and the manifest
behaviour is covered by workload-generator tests.

The manifest records workload identity, baseline provenance, structural
counts, reference counts, generated identifier inventory, integrity
results and expected Solidity state-name source coverage.

Manifest completeness does not constitute benchmark execution or
independent verification of Solidity compilation and runtime behaviour.
Those evaluations remain separate experimental tasks.

The integrity checker must run before any timing measurement.

The generator must not write into baseline data directories or overwrite
existing workload artifacts.

## 10. Implementation constraints

- Use the existing ContractSpec data model.
- Do not modify the CRCF baseline case to create benchmark variants.
- Do not change V1 experiments.
- Do not modify paper/main.tex or paper/references.bib.
- Do not add unnecessary dependencies.
- Do not alter existing legal-rule semantics.
- Do not run benchmarks during generator development.
- Preserve existing repository changes and untracked files.
