# Human-Oriented Smart-Contract Research Artifacts

This repository provides research artifacts and reproducibility materials for the study of human-oriented smart-contract construction and assurance.

The research investigates how human contractual intent can be represented through structured specifications, validated against constraints, and connected to formal verification and executable-contract generation.

## Repository contents

### 1. Human-Oriented-Smart-Contract-Reproducibility-Package

This directory contains the reproducibility package for the processing and scalability evaluation. It includes:

- Ten archived benchmark runs and their raw observations.
- Workload definitions and run metadata.
- Aggregation scripts and archived aggregation outputs.
- The relevant source snapshot, prototype implementation, and tests.
- Provenance information and SHA-256 integrity checksums.
- Documentation describing the experimental protocol, reproduction procedure, scope, and limitations.

See the package's `README_REPRODUCIBILITY.md` for detailed instructions.

### 2. Reproduced-Aggregation-Results

This directory contains the separately reproduced aggregation outputs:

- `aggregate_estimates.csv`
- `paired_growth_ratios.csv`
- `aggregation_metadata.json`

These outputs are provided separately for convenient inspection and comparison with the archived aggregation results.

## Reproducibility

The reproducibility package documents how to regenerate the aggregation outputs from the preserved benchmark observations.

The procedure reproduces the reported aggregation from archived inputs; it does not constitute a fresh execution of all benchmark measurements.

## Scope and limitations

The artifacts support the specific construction, validation, formal-verification, correspondence-checking, executable-contract-generation, and bounded evaluation activities documented in the accompanying research.

They should not be interpreted as establishing complete semantic equivalence between contractual intent, formal models, and executable contracts; universal legal compliance; exhaustive verification; or unrestricted scalability.

The detailed scope boundaries and limitations are documented in the reproducibility package and its source snapshot.

## Integrity

The reproducibility package includes a `SHA256SUMS.txt` manifest for checking the integrity of its packaged files.

From inside the reproducibility package directory, run:

```bash
sha256sum -c SHA256SUMS.txt
```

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
