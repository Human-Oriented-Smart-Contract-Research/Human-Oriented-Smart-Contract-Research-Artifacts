# V2 Experimental Protocol
## Specification Processing and Legal-Rule Scalability

**Protocol version:** 1.0  
**Repository:** TOSEM_RQ2_A_CURRENT_REPOSITORY_V2  
**Status:** Experimental design baseline  
**Scope:** Repository experiments and implementation only

---

## 1. Purpose and scope

This protocol defines a reproducible evaluation of specification-processing
scalability and legal-rule validation in the self-aware smart-contract
prototype.

The primary evaluation concerns Python-side specification processing.
Solidity source generation is measured separately. Solidity compilation,
execution, deployment and gas consumption must not be conflated with Python
processing costs.

The existing V1 experiments and implementation are retained as historical
artifacts. V2 experiments are developed independently.

No paper source files are in scope. In particular, paper/main.tex and
paper/references.bib must not be modified as part of this work.

## 2. Baseline specification

The CRCF baseline contains 88 semantic elements:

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
| **Total** | **88** |

The baseline includes eight normal lifecycle transitions and five exceptional
transitions. All 13 baseline permissions are retained.

The baseline case and its identifiers must not be silently reinterpreted or
replaced during workload generation.

The baseline legal-rule registry contains five rules:
- Two statutory-source operationalisations:
  CRCF-ART3-B and CRCF-ART12-4-ISSUE.
- Three case-study/model constraints:
  CASE-LIFECYCLE-ORDER,
  CASE-RETIRE-AFTER-TRANSFER, and
  CASE-DISTINCT-LIFECYCLE-STATES.

The two statutory-source rules are bounded operationalisations, not claims
of complete statutory compliance. The three case-study constraints must
never be reported as independent statutory requirements.

## 3. Specification-size metrics

The primary specification-size measure is:

N(S) = |P| + |R| + |A| + |O| + |G| + |E| + |Q| + |Gamma| + |Pi|

where the components denote parties, roles, actions, obligations, guards,
evidence, states, transitions and permissions.

A separate reference-complexity measure must count actual model references.
Its precise counting convention must be documented and tested before
benchmarking. It must not be inferred from the number of elements alone.

Every workload must record both its component counts and its total N(S).

## 4. Specification workload families

Three workload families are evaluated separately.

### Family A: Collection growth

Increase eligible collections while avoiding additional dependency
relationships wherever the schema permits.

Candidate independent additions include parties, roles, actions, guards,
states and evidence records with empty required_for references.

This family must not add invalid obligations, transitions or permissions
merely to increase element counts. Components requiring references belong
in Family B.

### Family B: Dependency-aware growth

Add elements with valid references to existing or generated entities.

Examples include:
- obligations referencing existing parties and actions;
- evidence referencing valid actions;
- transitions referencing valid source and target states, actions and,
  where applicable, guards and evidence;
- permissions referencing valid roles, actions and states.

The generator must preserve referential validity and record the resulting
reference count.

### Family C: Lifecycle-integrated growth

Extend the lifecycle using meaningful, connected transition structures.
Generated transitions must have valid endpoints and actions, and the
intended lifecycle extension must be documented.

Structural validity alone does not establish lifecycle integration.
The workload-integrity checks must verify the intended paths and invariants.

### Workload levels

The initial target extension levels are:

0, 10, 25, 50 and 100 additional elements.

These are target levels, not permission to create invalid or semantically
meaningless records. The actual generated element count must be reported.
If a target cannot be achieved under the workload's rules, record the
reason rather than padding the workload.

Family A, B and C results must be presented separately.

## 5. Legal-rule scalability

The five baseline rules are retained.

Two dimensions must be evaluated independently:

### Rule-count scaling

Target registry sizes are 5, 10, 20, 40 and 80 rules, subject to the
availability of distinct, documented predicates.

Additional rules must be independently specified and tested. Renaming or
duplicating a predicate does not constitute a new meaningful rule.

New synthetic rules must be labelled as case-study or model-consistency
constraints unless independently justified as statutory operationalisations.
No synthetic rule may be presented as a newly established legal requirement.

### Predicate-complexity scaling

Evaluate documented predicate categories, including:
- fixed-reference checks;
- collection-search predicates;
- relational-consistency predicates;
- compound predicates;
- dependency or ordering predicates.

The actual operations and data examined by each predicate must be recorded.
Rule count and predicate complexity must not be treated as the same variable.

A combined rule-count/complexity experiment may follow the independent
experiments and must identify both dimensions.

## 6. Operations to measure

The Python-side evaluation should measure the applicable operations
independently:

1. Canonical specification serialization.
2. Structural validation.
3. Legal-rule validation.
4. Solidity source generation.

The benchmark must call in-memory APIs and avoid overwriting generated
contract files or baseline data.

Each operation must receive the same specified workload input across
comparable repetitions. Input construction and workload validation must
occur outside the timed region unless they are explicitly the operation
under measurement.

Failures and invalid workloads must be recorded, not silently discarded.

## 7. Measurement protocol

Use Python's time.perf_counter_ns() for elapsed-time measurements.

Measurement plan:
- 10 warm-up iterations per operation/workload combination;
- 100 measured iterations per independent run;
- at least 10 independent process runs;
- predetermined randomized execution order;
- recorded random seed and run identifier.

The 100 observations within one run are repeated measurements, not 100
independent experimental sessions. The independent process/run is the unit
of replication for cross-run inference.

Retain raw observations. For each workload-operation combination within
each run, report:
- median;
- mean;
- sample standard deviation (n-1 denominator);
- 95th percentile using the nearest-rank convention;
- minimum and maximum.

### 7.1 Cross-run aggregation and confidence intervals

The primary run-level statistic is the median of the 100 measured
observations for a workload-operation combination. Across independent runs,
report the median of the run-level medians as the primary point estimate.
Also retain and report the individual run-level medians and their range
(minimum and maximum).

Calculate a two-sided 95% percentile-bootstrap confidence interval for the
primary point estimate as follows:
- resampling unit: independent process/run-level medians, never individual
  within-run observations;
- resampling: sample the 10 run-level medians with replacement, retaining
  a sample size of 10 for each bootstrap replicate;
- number of bootstrap replicates: 10,000;
- bootstrap statistic: median of the resampled run-level medians;
- interval: 2.5th and 97.5th percentiles of the bootstrap statistics;
- quantile convention: linear interpolation between adjacent order
  statistics (equivalent to the common type-7 sample quantile convention);
- reproducibility: use and record a deterministic bootstrap seed.

For workload-growth comparisons, calculate a paired ratio within each
independent run: the workload's run-level median divided by the corresponding
family baseline's run-level median for the same operation. Report the median
of these paired run-level ratios and a 95% percentile-bootstrap interval.
Resample complete run pairs (ratio values) with replacement, not the
numerator and denominator independently. Use 10,000 replicates, the same
linear-interpolation quantile convention, and a deterministic, recorded
bootstrap seed for each comparison.

Do not pool the 100 within-run observations across runs to construct
confidence intervals. Do not treat workload-operation combinations or
different operations from the same process as additional independent runs.

With only 10 independent runs, bootstrap intervals have limited precision.
Report this limitation; the intervals do not eliminate possible machine,
process, or temporal effects and should not be presented as proof of
general performance on other systems.

Record machine, operating system, Python version, dependency versions,
repository revision, workload identifier, source hashes, run identifier,
random seed and timestamps. The aggregation output must record the exact
input run identifiers, independent process identifiers, bootstrap settings,
and bootstrap seeds.

## 8. Solidity evaluation boundary

Solidity source-generation time is a Python-side measurement.

Compilation time, execution behaviour, deployment and gas consumption are
separate Solidity evaluation dimensions. They must not be combined with
Python processing timings.

The existing generator's supported semantics and limitations must be
documented. In particular, generation of source code alone does not establish
behavioural equivalence between the complete ContractSpec and deployed
Solidity behaviour.

Any extended-specification evaluation must test the generated contracts
against explicitly stated supported behaviours.

## 9. Workload integrity and reproducibility

Before timing, each workload must pass:
1. structural validation;
2. workload-specific reference checks;
3. workload-specific lifecycle checks where applicable;
4. legal-rule precondition checks where applicable;
5. deterministic serialization and workload fingerprint checks.

The workload generator must be deterministic for a recorded seed.

Store:
- workload definitions;
- exact generated inputs;
- workload-integrity results;
- raw timing observations;
- aggregated results;
- environment information;
- source revision and hashes;
- execution logs.

Each benchmark run must use a unique output directory or filename.
Existing raw data must never be silently overwritten.

## 10. Implementation order

Implementation proceeds in this order:

1. Freeze and review this protocol.
2. Inspect and document baseline semantics and generator limitations.
3. Design workload schemas and deterministic generators.
4. Test workload integrity independently of timing.
5. Implement specification-processing benchmarks.
6. Implement legal-rule count and complexity benchmarks.
7. Implement the separate Solidity evaluation.
8. Run experiments and retain raw data.
9. Aggregate, analyse and document results.

No benchmark should be treated as final evidence until its workload
definitions, integrity checks and measurement procedure are reproducible.

## 11. Repository protection

All V2 work remains in this repository.

The original V1 repository and its historical results must remain unchanged.
No paper source files are to be modified.

No Git staging, commit, push, branch change, tag, cleanup, reset or deletion
is authorised by this protocol. Such actions require separate explicit
approval.

## 12. Protocol change control

Any change after benchmark execution begins must be documented with:
- the affected protocol section;
- the reason for the change;
- the date;
- the affected workloads and results;
- whether previous measurements must be repeated.

Do not silently change workload definitions or measurement settings after
observing results.
