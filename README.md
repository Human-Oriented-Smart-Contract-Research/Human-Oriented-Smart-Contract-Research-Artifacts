# Human-Oriented Smart-Contract Research Artifacts

This repository provides research artifacts and reproducibility materials for research on human-oriented smart-contract construction and assurance.

The research investigates how human contractual intent can be represented through structured specifications, validated against constraints, and connected to formal verification and executable-contract generation.

## Repository contents

### 1. Manuscript-Reproduction-Package

This package supports reproduction and inspection of the experimental evidence reported in the ACM TOSEM manuscript:

*Human-Oriented, Constraint-Grounded Canonical Contract Specifications for Smart-Contract Generation.*

It contains two distinct evidence components:

- **Scalability reproduction:** September 2026 benchmark source, ten archived raw benchmark runs, the historical aggregation script, the reproduced aggregate CSV, and the recorded experimental environment.
- **Regression tests:** A December 2026 prototype source snapshot, its corresponding test suite, the required CRCF fixture, and the test environment record.

These components originate from different source snapshots and must not be interpreted as one experiment or one software revision.

See `Manuscript-Reproduction-Package/README.md` for the evidence chronology, scope distinctions, and reproduction instructions.

### 2. Human-Oriented-Smart-Contract-Reproducibility-Package

This is a separate V2 processing and scalability experimental package.

It contains:

- Ten archived V2 benchmark-run directories.
- Workload definitions and experimental protocol.
- Benchmark and aggregation scripts.
- Archived aggregation estimates and paired growth ratios.
- Prototype source and tests.
- Git provenance and SHA-256 checksums.

The V2 experiment uses a different workload design and aggregation methodology from the September scalability evaluation documented in the manuscript reproduction package.

Its results must therefore be interpreted separately and must not be substituted for the manuscript's reported Table 8 results.

See `Human-Oriented-Smart-Contract-Reproducibility-Package/README_REPRODUCIBILITY.md` for details.

### 3. Reproduced-Aggregation-Results

This directory contains separately reproduced V2 aggregation outputs:

- `aggregate_estimates.csv`
- `paired_growth_ratios.csv`
- `aggregation_metadata.json`

These files are provided for convenient inspection and comparison with the archived V2 aggregation results.

## Reproducibility

The repository preserves different experimental evidence sets and their associated source histories.

The reproduction procedures operate on archived inputs and aggregation scripts. Reproducing an aggregate from archived observations does not constitute a fresh execution of the original benchmark measurements.

Consult the README in each package before running its reproduction procedure.

## Scope and limitations

The artifacts support the specific construction, validation, formal-verification, correspondence-checking, executable-contract-generation, and bounded evaluation activities documented in the accompanying research.

They should not be interpreted as establishing:

- Complete semantic equivalence between contractual intent, formal models, and executable contracts.
- Universal legal compliance or statutory validity.
- Exhaustive formal verification.
- Hardware-independent performance guarantees.
- Unrestricted scalability or asymptotic complexity.

Each experimental package documents its own workload assumptions, evidence provenance, and limitations.

## Integrity verification

The packages use separate SHA-256 manifests.

**Manuscript reproduction package**

From inside `Manuscript-Reproduction-Package/`:

```bash
sha256sum -c SHA256SUMS
```

**V2 reproducibility package**

From inside `Human-Oriented-Smart-Contract-Reproducibility-Package/`:

```bash
sha256sum -c SHA256SUMS.txt
```

**Reproduced aggregation results**

From inside `Reproduced-Aggregation-Results/`:

```bash
sha256sum -c SHA256SUMS
```

The manuscript package also contains a component-level checksum manifest under `scalability-reproduction/`.

## Licensing

The repository uses separate licenses for software and non-software research materials:

- **Software source code, experiment scripts, and tests:** MIT License (`LICENSES/MIT.txt`).
- **Benchmark observations, workload data, experimental reports, and documentation:** Creative Commons Attribution 4.0 International (`LICENSES/CC-BY-4.0.txt`).
- **Generated Solidity contracts:** MIT, as indicated by the SPDX license identifier in the generator template.

### Attribution

Unless otherwise indicated, attribution for the CC BY 4.0 materials should identify the creators as Abhishek Dixit, Alex Norta, Dirk Draheim, Ahto Buldas, Sowelu Avanzo, and Syed Attique Shah; refer to this repository as *Human-Oriented Smart-Contract Research Artifacts*; link to the [repository](https://github.com/Human-Oriented-Smart-Contract-Research/Human-Oriented-Smart-Contract-Research-Artifacts) and the [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/); and indicate whether changes were made.

Third-party components and materials, if any, remain subject to their own license terms. The licenses above do not override those terms.

## Citation

Citation metadata and the permanent archival DOI will be added when the associated research artifacts are formally archived.
