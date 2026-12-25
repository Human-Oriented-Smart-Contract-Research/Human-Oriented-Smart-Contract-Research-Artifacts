# TOSEM RQ2 V2 — Experimental Results Report

**Study:** Specification processing and workload scalability
**Protocol:** TOSEM-RQ2-V2
**Repository branch:** `tosem-rq2-v2-processing-scalability`
**Report generated (UTC):** 2026-12-02T02:34:07.588094+00:00

> This report documents the completed specification-processing benchmark. It does not claim completion of the separate legal-rule scalability or Solidity compilation and behavioural evaluation experiments.

## 1. Executive summary

The V2 specification-processing benchmark evaluated three workload families (A, B and C), five extension levels, and four Python-side operations. Ten independent benchmark processes were aggregated.

- Independent benchmark runs: **10**
- Workloads per run: **15**
- Workload-operation combinations per run: **60**
- Measured observations per run: **6,000**
- Total measured observations: **60,000**
- Warm-up observations per run: **600**
- Primary aggregate estimates: **60**
- Paired growth-ratio estimates: **60**
- Bootstrap replicates per estimate: **10,000**

The benchmark measures Python-side specification processing. Solidity source-generation time is not Solidity compilation, execution, deployment, or gas consumption.

## 2. Experimental scope

### 2.1 Workload families

| Family | Design |
|---|---|
| A | Collection growth: independent, unreferenced records are added. |
| B | Dependency-aware growth: valid referenced semantic elements are added. |
| C | Lifecycle-integrated growth: connected lifecycle paths are added. |

### 2.2 Workload levels

| Extension level | Total semantic elements |
|---:|---:|
| 0 | 88 |
| 10 | 98 |
| 25 | 113 |
| 50 | 138 |
| 100 | 188 |

The baseline contains 88 semantic elements. The largest workload contains 188, an increase of 100 elements (approximately 113.6%).

### 2.3 Operations

| Operation | Measurement boundary |
|---|---|
| Canonical serialization | Python canonical JSON serialization. |
| Structural validation | Python structural validator. |
| Legal validation | Existing legal validator with its fixed five predicates. |
| Solidity source generation | Python-side generation of Solidity source text. |

Input preparation occurs outside the timed source-generation operation. The legal-validation experiment does not vary legal-rule count or predicate complexity.

## 3. Measurement methodology

- Timer: Python `time.perf_counter_ns()`.
- Warm-ups: 10 per workload-operation combination.
- Measured observations: 100 per workload-operation combination per run.
- Workload-operation combinations: 15 workloads × 4 operations = 60.
- Independent replication unit: one benchmark process/run.
- Within-run observations are repeated measurements, not independent runs.
- Each run uses a recorded run identifier, process identifier, workload seed and execution-order seed.

### 3.1 Cross-run estimates

For each workload-operation combination, the primary point estimate is the median of the ten independent run-level medians.

The 95% confidence interval uses a percentile bootstrap with 10,000 replicates. Each replicate resamples ten independent run-level medians with replacement and calculates their median. Confidence limits use 2.5th and 97.5th percentiles with type-7 linear interpolation.

### 3.2 Paired growth ratios

For each family and operation, a workload's run-level median is divided by the same run's family-baseline median. The reported estimate is the median of these ten paired ratios. Bootstrap resampling uses complete within-run ratios, preserving the pairing.

The 100 observations within each run are not pooled to construct confidence intervals.

## 4. Independent benchmark runs

| Run ID | Process ID | Raw result location | Verification |
|---|---:|---|---|
| `tosem-v2-20261201-r01` | 71165 | `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/#MY_RESEARCH_PHD_SELF-AWARE/MASTER_FILE_PHD-SelfAware-SmartContracts/#GITHUB_REPOSITORIES/TOSEM_RQ2_A_CURRENT_REPOSITORY_V2/experiments/scalability_v2/results/tosem-v2-20261201-r01` | Located; summary IDs verified |
| `tosem-v2-20261201-r02` | 73102 | `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/#MY_RESEARCH_PHD_SELF-AWARE/MASTER_FILE_PHD-SelfAware-SmartContracts/#GITHUB_REPOSITORIES/TOSEM_RQ2_A_CURRENT_REPOSITORY_V2/experiments/scalability_v2/results/tosem-v2-20261201-r02` | Located; summary IDs verified |
| `tosem-v2-20261201-r03` | 73367 | `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/#MY_RESEARCH_PHD_SELF-AWARE/MASTER_FILE_PHD-SelfAware-SmartContracts/#GITHUB_REPOSITORIES/TOSEM_RQ2_A_CURRENT_REPOSITORY_V2/experiments/scalability_v2/results/tosem-v2-20261201-r03` | Located; summary IDs verified |
| `tosem-v2-20261201-r04` | 73644 | `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/#MY_RESEARCH_PHD_SELF-AWARE/MASTER_FILE_PHD-SelfAware-SmartContracts/#GITHUB_REPOSITORIES/TOSEM_RQ2_A_CURRENT_REPOSITORY_V2/experiments/scalability_v2/results/tosem-v2-20261201-r04` | Located; summary IDs verified |
| `tosem-v2-20261201-r05` | 73983 | `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/#MY_RESEARCH_PHD_SELF-AWARE/MASTER_FILE_PHD-SelfAware-SmartContracts/#GITHUB_REPOSITORIES/TOSEM_RQ2_A_CURRENT_REPOSITORY_V2/experiments/scalability_v2/results/tosem-v2-20261201-r05` | Located; summary IDs verified |
| `tosem-v2-20261201-r06` | 74199 | `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/#MY_RESEARCH_PHD_SELF-AWARE/MASTER_FILE_PHD-SelfAware-SmartContracts/#GITHUB_REPOSITORIES/TOSEM_RQ2_A_CURRENT_REPOSITORY_V2/experiments/scalability_v2/results/tosem-v2-20261201-r06` | Located; summary IDs verified |
| `tosem-v2-20261201-r07` | 74358 | `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/#MY_RESEARCH_PHD_SELF-AWARE/MASTER_FILE_PHD-SelfAware-SmartContracts/#GITHUB_REPOSITORIES/TOSEM_RQ2_A_CURRENT_REPOSITORY_V2/experiments/scalability_v2/results/tosem-v2-20261201-r07` | Located; summary IDs verified |
| `tosem-v2-20261201-r08` | 75236 | `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/#MY_RESEARCH_PHD_SELF-AWARE/MASTER_FILE_PHD-SelfAware-SmartContracts/#GITHUB_REPOSITORIES/TOSEM_RQ2_A_CURRENT_REPOSITORY_V2/results/tosem-v2-20261201-r08` | Located; summary IDs verified |
| `tosem-v2-20261201-r09` | 75610 | `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/#MY_RESEARCH_PHD_SELF-AWARE/MASTER_FILE_PHD-SelfAware-SmartContracts/results/tosem-v2-20261201-r09` | Located; summary IDs verified |
| `tosem-v2-20261201-r10` | 10087 | `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/results/tosem-v2-20261201-r10` | Located; summary IDs verified |

The report records the locations found during generation. A run whose location is not verified must be resolved before distributing a complete raw-data replication package.

## 5. Primary results

The following table reports the median of ten run-level medians. Times are converted from nanoseconds to milliseconds.

| Family | Level | Elements | Operation | Median (ms) | 95% CI low (ms) | 95% CI high (ms) | Min run median (ms) | Max run median (ms) |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| A | 0 | 88 | canonical_serialization | 0.792416 | 0.761728 | 0.859527 | 0.677321 | 0.940601 |
| A | 0 | 88 | legal_validation | 0.005553 | 0.005433 | 0.010749 | 0.004595 | 0.010977 |
| A | 0 | 88 | solidity_source_generation | 0.267873 | 0.264188 | 0.294765 | 0.230312 | 0.513191 |
| A | 0 | 88 | structural_validation | 0.016772 | 0.015745 | 0.026002 | 0.013792 | 0.034637 |
| A | 10 | 98 | canonical_serialization | 0.860867 | 0.858630 | 0.912912 | 0.742200 | 1.248855 |
| A | 10 | 98 | legal_validation | 0.005745 | 0.005426 | 0.005969 | 0.004799 | 0.014117 |
| A | 10 | 98 | solidity_source_generation | 0.296678 | 0.284454 | 0.303021 | 0.245998 | 0.538722 |
| A | 10 | 98 | structural_validation | 0.017466 | 0.016161 | 0.026878 | 0.014143 | 0.036285 |
| A | 25 | 113 | canonical_serialization | 0.978014 | 0.960282 | 1.006797 | 0.821496 | 1.036655 |
| A | 25 | 113 | legal_validation | 0.005919 | 0.005595 | 0.006182 | 0.005098 | 0.011778 |
| A | 25 | 113 | solidity_source_generation | 0.346683 | 0.337006 | 0.361998 | 0.301057 | 0.485152 |
| A | 25 | 113 | structural_validation | 0.018048 | 0.017499 | 0.019012 | 0.016042 | 0.037954 |
| A | 50 | 138 | canonical_serialization | 1.138154 | 1.117789 | 1.146844 | 1.040281 | 1.250900 |
| A | 50 | 138 | legal_validation | 0.006761 | 0.006413 | 0.012691 | 0.005940 | 0.014040 |
| A | 50 | 138 | solidity_source_generation | 0.429567 | 0.405573 | 0.440705 | 0.366501 | 0.743699 |
| A | 50 | 138 | structural_validation | 0.019532 | 0.018811 | 0.020251 | 0.016561 | 0.035786 |
| A | 100 | 188 | canonical_serialization | 1.455248 | 1.426878 | 1.500013 | 1.195711 | 2.441463 |
| A | 100 | 188 | legal_validation | 0.007670 | 0.007406 | 0.007796 | 0.006406 | 0.008667 |
| A | 100 | 188 | solidity_source_generation | 0.577110 | 0.573007 | 0.586885 | 0.485391 | 0.598584 |
| A | 100 | 188 | structural_validation | 0.022237 | 0.021668 | 0.022508 | 0.019147 | 0.048491 |
| B | 0 | 88 | canonical_serialization | 0.793376 | 0.783814 | 0.895029 | 0.685110 | 1.024328 |
| B | 0 | 88 | legal_validation | 0.005566 | 0.005182 | 0.009893 | 0.004305 | 0.011692 |
| B | 0 | 88 | solidity_source_generation | 0.266203 | 0.262087 | 0.275274 | 0.224512 | 0.553342 |
| B | 0 | 88 | structural_validation | 0.016522 | 0.015277 | 0.016798 | 0.013431 | 0.033141 |
| B | 10 | 98 | canonical_serialization | 0.902366 | 0.881700 | 1.319050 | 0.853654 | 2.541351 |
| B | 10 | 98 | legal_validation | 0.006107 | 0.005998 | 0.009877 | 0.005082 | 0.013773 |
| B | 10 | 98 | solidity_source_generation | 0.299042 | 0.295415 | 0.307895 | 0.246334 | 0.310933 |
| B | 10 | 98 | structural_validation | 0.019724 | 0.019201 | 0.030682 | 0.016700 | 0.041497 |
| B | 25 | 113 | canonical_serialization | 1.053146 | 1.041521 | 1.075448 | 0.876587 | 1.232878 |
| B | 25 | 113 | legal_validation | 0.006687 | 0.006468 | 0.009470 | 0.005613 | 0.014817 |
| B | 25 | 113 | solidity_source_generation | 0.355324 | 0.348610 | 0.384140 | 0.306615 | 0.629494 |
| B | 25 | 113 | structural_validation | 0.025252 | 0.024316 | 0.026246 | 0.020720 | 0.049367 |
| B | 50 | 138 | canonical_serialization | 1.336701 | 1.319066 | 1.344782 | 1.122414 | 1.377250 |
| B | 50 | 138 | legal_validation | 0.007648 | 0.007241 | 0.012511 | 0.006214 | 0.018335 |
| B | 50 | 138 | solidity_source_generation | 0.455113 | 0.444355 | 0.480102 | 0.386116 | 0.505285 |
| B | 50 | 138 | structural_validation | 0.032510 | 0.031760 | 0.033002 | 0.028262 | 0.061497 |
| B | 100 | 188 | canonical_serialization | 1.883981 | 1.847776 | 1.965347 | 1.514075 | 2.062696 |
| B | 100 | 188 | legal_validation | 0.010290 | 0.009189 | 0.017457 | 0.007997 | 0.020219 |
| B | 100 | 188 | solidity_source_generation | 0.652714 | 0.623728 | 0.773545 | 0.540792 | 1.210767 |
| B | 100 | 188 | structural_validation | 0.045665 | 0.041854 | 0.069147 | 0.038914 | 0.091648 |
| C | 0 | 88 | canonical_serialization | 0.794732 | 0.782636 | 0.857347 | 0.656077 | 1.368459 |
| C | 0 | 88 | legal_validation | 0.005231 | 0.005022 | 0.005529 | 0.004653 | 0.005849 |
| C | 0 | 88 | solidity_source_generation | 0.268216 | 0.262594 | 0.275474 | 0.230738 | 0.313576 |
| C | 0 | 88 | structural_validation | 0.016058 | 0.015389 | 0.021589 | 0.013703 | 0.034467 |
| C | 10 | 98 | canonical_serialization | 0.888047 | 0.841071 | 1.044047 | 0.745283 | 1.537688 |
| C | 10 | 98 | legal_validation | 0.005911 | 0.005529 | 0.011123 | 0.004945 | 0.013448 |
| C | 10 | 98 | solidity_source_generation | 0.317272 | 0.308990 | 0.485743 | 0.263467 | 0.690949 |
| C | 10 | 98 | structural_validation | 0.018745 | 0.018454 | 0.033092 | 0.016176 | 0.039226 |
| C | 25 | 113 | canonical_serialization | 1.013233 | 0.998337 | 1.026675 | 0.865305 | 1.041335 |
| C | 25 | 113 | legal_validation | 0.006520 | 0.006255 | 0.006621 | 0.005561 | 0.006672 |
| C | 25 | 113 | solidity_source_generation | 0.393741 | 0.365368 | 0.407118 | 0.341674 | 0.797598 |
| C | 25 | 113 | structural_validation | 0.021224 | 0.020340 | 0.021886 | 0.018353 | 0.039660 |
| C | 50 | 138 | canonical_serialization | 1.230058 | 1.217840 | 1.288770 | 1.013034 | 1.361027 |
| C | 50 | 138 | legal_validation | 0.007155 | 0.006620 | 0.010568 | 0.006108 | 0.015336 |
| C | 50 | 138 | solidity_source_generation | 0.535956 | 0.531401 | 0.567014 | 0.459852 | 0.901485 |
| C | 50 | 138 | structural_validation | 0.024836 | 0.023274 | 0.026069 | 0.021285 | 0.027610 |
| C | 100 | 188 | canonical_serialization | 1.664222 | 1.566742 | 1.899249 | 1.406759 | 2.752817 |
| C | 100 | 188 | legal_validation | 0.008899 | 0.008691 | 0.009239 | 0.007412 | 0.010420 |
| C | 100 | 188 | solidity_source_generation | 0.873117 | 0.858960 | 0.915417 | 0.723808 | 1.843913 |
| C | 100 | 188 | structural_validation | 0.033606 | 0.031842 | 0.065826 | 0.027849 | 0.069247 |

The individual ten run-level medians are retained in the source `aggregate_estimates.csv` file.

## 6. Paired growth-ratio results

The table reports each workload's median paired ratio relative to its own family baseline (level 0). A ratio above 1 indicates a higher measured time than the corresponding baseline.

| Family | Level | Operation | Median paired ratio | 95% CI low | 95% CI high | Min run ratio | Max run ratio |
|---|---:|---|---:|---:|---:|---:|---:|
| A | 0 | canonical_serialization | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| A | 0 | legal_validation | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| A | 0 | solidity_source_generation | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| A | 0 | structural_validation | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| A | 10 | canonical_serialization | 1.0935 | 1.0176 | 1.1273 | 0.9144 | 1.6445 |
| A | 10 | legal_validation | 1.0483 | 0.7793 | 1.0774 | 0.4943 | 1.3071 |
| A | 10 | solidity_source_generation | 1.0882 | 1.0145 | 1.1241 | 0.5565 | 2.0278 |
| A | 10 | structural_validation | 1.0420 | 0.9670 | 1.1118 | 0.4883 | 1.9705 |
| A | 25 | canonical_serialization | 1.2173 | 1.1525 | 1.2761 | 1.0433 | 1.3651 |
| A | 25 | legal_validation | 1.0253 | 0.5598 | 1.1346 | 0.5166 | 2.1567 |
| A | 25 | solidity_source_generation | 1.2930 | 1.1981 | 1.3453 | 0.6893 | 1.8498 |
| A | 25 | structural_validation | 1.0877 | 0.8089 | 1.1631 | 0.5082 | 2.2457 |
| A | 50 | canonical_serialization | 1.4321 | 1.3402 | 1.4944 | 1.2188 | 1.6472 |
| A | 50 | legal_validation | 1.2001 | 0.8683 | 1.7962 | 0.6168 | 2.5710 |
| A | 50 | solidity_source_generation | 1.5990 | 1.4606 | 1.6589 | 0.8246 | 2.7613 |
| A | 50 | structural_validation | 1.1495 | 1.0525 | 1.1912 | 0.6070 | 1.2372 |
| A | 100 | canonical_serialization | 1.7921 | 1.6756 | 1.9195 | 1.5547 | 3.2052 |
| A | 100 | legal_validation | 1.3405 | 0.7146 | 1.4191 | 0.7039 | 1.5870 |
| A | 100 | solidity_source_generation | 2.1449 | 1.9722 | 2.2149 | 1.1119 | 2.2461 |
| A | 100 | structural_validation | 1.3367 | 1.2619 | 1.3934 | 0.6257 | 1.4251 |
| B | 0 | canonical_serialization | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| B | 0 | legal_validation | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| B | 0 | solidity_source_generation | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| B | 0 | structural_validation | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| B | 10 | canonical_serialization | 1.1373 | 0.9956 | 1.6470 | 0.8886 | 3.7094 |
| B | 10 | legal_validation | 1.1218 | 0.8584 | 1.1779 | 0.6034 | 2.6208 |
| B | 10 | solidity_source_generation | 1.1085 | 1.0843 | 1.1702 | 0.5500 | 1.1836 |
| B | 10 | structural_validation | 1.1976 | 1.1783 | 1.3259 | 1.1499 | 2.5643 |
| B | 25 | canonical_serialization | 1.3271 | 1.1738 | 1.3776 | 1.0221 | 1.4160 |
| B | 25 | legal_validation | 1.1914 | 0.6836 | 1.7874 | 0.5484 | 2.8590 |
| B | 25 | solidity_source_generation | 1.3474 | 1.2868 | 1.3822 | 1.1376 | 1.4519 |
| B | 25 | structural_validation | 1.5317 | 1.4668 | 1.5784 | 1.4504 | 1.8142 |
| B | 50 | canonical_serialization | 1.6594 | 1.5087 | 1.6895 | 1.3445 | 1.7069 |
| B | 50 | legal_validation | 1.3982 | 1.3441 | 1.5931 | 0.6518 | 1.8255 |
| B | 50 | solidity_source_generation | 1.7199 | 1.6345 | 1.7792 | 0.8138 | 1.9016 |
| B | 50 | structural_validation | 1.9578 | 1.8955 | 2.0252 | 0.9847 | 4.5787 |
| B | 100 | canonical_serialization | 2.4026 | 2.1343 | 2.4959 | 1.7780 | 2.5798 |
| B | 100 | legal_validation | 1.7191 | 1.5883 | 2.5128 | 0.9304 | 3.9892 |
| B | 100 | solidity_source_generation | 2.4676 | 2.3387 | 2.8120 | 1.1908 | 4.6197 |
| B | 100 | structural_validation | 2.7799 | 2.6992 | 2.8404 | 2.6577 | 5.6632 |
| C | 0 | canonical_serialization | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| C | 0 | legal_validation | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| C | 0 | solidity_source_generation | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| C | 0 | structural_validation | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| C | 10 | canonical_serialization | 1.1208 | 0.9897 | 1.2224 | 0.8119 | 1.9756 |
| C | 10 | legal_validation | 1.1053 | 1.0624 | 1.9019 | 1.0315 | 2.6299 |
| C | 10 | solidity_source_generation | 1.2229 | 1.1840 | 1.8069 | 0.8402 | 2.5082 |
| C | 10 | structural_validation | 1.1673 | 0.9601 | 1.7785 | 0.8373 | 2.4588 |
| C | 25 | canonical_serialization | 1.2870 | 1.1695 | 1.3106 | 0.7408 | 1.3287 |
| C | 25 | legal_validation | 1.2315 | 1.1562 | 1.2737 | 1.1026 | 1.3010 |
| C | 25 | solidity_source_generation | 1.4824 | 1.4267 | 1.5374 | 1.0896 | 2.8954 |
| C | 25 | structural_validation | 1.2942 | 1.1442 | 1.3759 | 0.6432 | 1.7658 |
| C | 50 | canonical_serialization | 1.5455 | 1.4991 | 1.5870 | 0.9336 | 1.7083 |
| C | 50 | legal_validation | 1.3115 | 1.2736 | 2.0118 | 1.2298 | 2.9640 |
| C | 50 | solidity_source_generation | 2.0164 | 1.9262 | 2.2191 | 1.4665 | 3.3802 |
| C | 50 | structural_validation | 1.5090 | 1.2076 | 1.5528 | 0.7563 | 1.7412 |
| C | 100 | canonical_serialization | 2.1004 | 1.8190 | 2.1584 | 1.5401 | 3.5174 |
| C | 100 | legal_validation | 1.7031 | 1.6061 | 1.8382 | 1.4747 | 1.8602 |
| C | 100 | solidity_source_generation | 3.3056 | 3.1443 | 3.5578 | 2.3082 | 6.9138 |
| C | 100 | structural_validation | 2.0209 | 1.7324 | 3.3550 | 0.9672 | 4.3405 |

The individual paired run-level ratios are retained in `paired_growth_ratios.csv`.

## 7. Observed results at the largest workload

The following values summarize level 100 relative to level 0. They are descriptive estimates, not universal complexity guarantees.

| Family | Operation | Median paired ratio | 95% CI |
|---|---|---:|---:|
| A | canonical_serialization | 1.7921× | [1.6756, 1.9195] |
| A | legal_validation | 1.3405× | [0.7146, 1.4191] |
| A | solidity_source_generation | 2.1449× | [1.9722, 2.2149] |
| A | structural_validation | 1.3367× | [1.2619, 1.3934] |
| B | canonical_serialization | 2.4026× | [2.1343, 2.4959] |
| B | legal_validation | 1.7191× | [1.5883, 2.5128] |
| B | solidity_source_generation | 2.4676× | [2.3387, 2.8120] |
| B | structural_validation | 2.7799× | [2.6992, 2.8404] |
| C | canonical_serialization | 2.1004× | [1.8190, 2.1584] |
| C | legal_validation | 1.7031× | [1.6061, 1.8382] |
| C | solidity_source_generation | 3.3056× | [3.1443, 3.5578] |
| C | structural_validation | 2.0209× | [1.7324, 3.3550] |

### 7.1 Interpretation

- Family A exhibits moderate growth in canonical serialization and Solidity source generation. Its legal-validation paired interval for the largest workload includes 1.0; therefore, the results do not support a clear increase for that comparison.
- Family B exhibits the largest observed structural-validation growth at level 100. This family adds dependency-aware references, so the result must be interpreted in the context of its changing reference structure.
- Family C exhibits the largest observed Solidity source-generation growth at level 100. This is Python-side source generation only.
- The families differ in their semantic relationships and reference counts. They are distinct workload constructions, not interchangeable replications of one isolated complexity variable.

These observations should not be described as proof of linear or asymptotic scalability.

## 8. Legal-rule scalability: not yet evaluated

The completed benchmark invokes the existing legal validator with a fixed set of five predicates. It measures the cost of that fixed validation operation as the specification workloads grow.

It does not vary:
- the number of registered legal rules;
- the computational complexity of individual predicates;
- the categories of data examined by each predicate.

The separate protocol experiments remain pending:
- Rule-count scaling, with independently specified and tested rules.
- Predicate-complexity scaling, covering documented predicate categories.
- Any combined rule-count/complexity experiment, only after the independent experiments.

Synthetic case-study constraints must not be represented as newly established statutory requirements.

## 9. Solidity evaluation boundary

The measured Solidity operation generates source text in Python. The experiment does not establish:
- Solidity compiler acceptance or successful compilation;
- deployed-contract execution behaviour;
- behavioural equivalence with the complete ContractSpec;
- deployment cost or gas consumption;
- legal compliance of a deployed contract.

Compilation and behavioural conformance require separate evaluation and explicitly stated supported behaviours.

## 10. Threats to validity and limitations

1. **Single-machine environment:** all ten runs were performed on the same machine. Independent processes do not provide independent hardware-level replication.
2. **Limited independent-run count:** ten runs provide limited bootstrap precision. Confidence intervals do not remove machine, process, or temporal effects.
3. **Short operations:** some operations take only microseconds. Runtime overhead, scheduling, and other system activity may influence measurements.
4. **Workload-family differences:** families differ in semantic structure and reference counts. Their results should be interpreted as family-specific workload behaviour.
5. **Limited workload range:** five extension levels and the tested specification sizes do not establish asymptotic complexity.
6. **Fixed legal-rule set:** the benchmark does not establish legal-rule-count or predicate-complexity scalability.
7. **Source generation only:** Solidity source-generation time does not establish compilation, execution, deployment, gas, or correctness.
8. **Modelled legal constraints:** the implemented predicates represent the encoded model constraints and should not be equated with a comprehensive legal interpretation.

## 11. Pending experimental work

| Experiment | Status |
|---|---|
| Specification workload design and integrity | Completed |
| Specification-processing benchmark, ten independent runs | Completed |
| Cross-run aggregation and paired bootstrap intervals | Completed |
| Legal-rule count scalability | Pending |
| Predicate-complexity scalability | Pending |
| Solidity compilation evaluation | Pending |
| Solidity behavioural-conformance evaluation | Pending |
| Deployment and gas evaluation | Pending |

## 12. Reproducibility artifacts

- Protocol: `experiments/scalability_v2/PROTOCOL.md`
- Workload design: `experiments/scalability_v2/WORKLOAD_DESIGN.md`
- Workload generator: `experiments/scalability_v2/workload_generator.py`
- Benchmark runner: `experiments/scalability_v2/benchmark_runner.py`
- Aggregation implementation: `experiments/scalability_v2/aggregate_benchmarks.py`
- Aggregation metadata: `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/results/tosem-v2-20261201-aggregate-r01-r10/aggregation_metadata.json`
- Primary estimates: `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/results/tosem-v2-20261201-aggregate-r01-r10/aggregate_estimates.csv`
- Paired growth ratios: `Documents/UBUNTU_DOCUMENTS_ONE_DRIVE/results/tosem-v2-20261201-aggregate-r01-r10/paired_growth_ratios.csv`

The aggregation script validates run-summary metadata and combination summaries. It does not independently re-audit every raw observation, preflight record, and workload manifest. The individual run audits remain part of the evidence supporting the accepted runs.

## 13. Aggregation metadata

```json
{
  "bootstrap": {
    "confidence_level": 0.95,
    "interval": "two-sided 2.5th and 97.5th percentiles",
    "master_seed": 20261201,
    "method": "percentile bootstrap of independent run-level statistics",
    "per_comparison_seeds": {
      "paired_ratio:A:0:canonical_serialization": 16825580953037042934,
      "paired_ratio:A:0:legal_validation": 13623814917972596875,
      "paired_ratio:A:0:solidity_source_generation": 3338267188551593823,
      "paired_ratio:A:0:structural_validation": 7992093217762127659,
      "paired_ratio:A:100:canonical_serialization": 14214212417780489984,
      "paired_ratio:A:100:legal_validation": 3906499833560896116,
      "paired_ratio:A:100:solidity_source_generation": 16997359380870007205,
      "paired_ratio:A:100:structural_validation": 6515244887679545860,
      "paired_ratio:A:10:canonical_serialization": 9546799984696822152,
      "paired_ratio:A:10:legal_validation": 2452052931088337892,
      "paired_ratio:A:10:solidity_source_generation": 253960728040434051,
      "paired_ratio:A:10:structural_validation": 15244000442865401500,
      "paired_ratio:A:25:canonical_serialization": 15432604380781358673,
      "paired_ratio:A:25:legal_validation": 9616288405484407571,
      "paired_ratio:A:25:solidity_source_generation": 16040581387775135116,
      "paired_ratio:A:25:structural_validation": 14465665648900231473,
      "paired_ratio:A:50:canonical_serialization": 6671681797763793100,
      "paired_ratio:A:50:legal_validation": 16177377107831270220,
      "paired_ratio:A:50:solidity_source_generation": 11662455030754874250,
      "paired_ratio:A:50:structural_validation": 9778661012095543933,
      "paired_ratio:B:0:canonical_serialization": 5109051174385885067,
      "paired_ratio:B:0:legal_validation": 6640677078600899998,
      "paired_ratio:B:0:solidity_source_generation": 10275016006792157176,
      "paired_ratio:B:0:structural_validation": 15456508658872512295,
      "paired_ratio:B:100:canonical_serialization": 12375163762008156772,
      "paired_ratio:B:100:legal_validation": 1004782128940772716,
      "paired_ratio:B:100:solidity_source_generation": 7708653213501065586,
      "paired_ratio:B:100:structural_validation": 18365572267318564737,
      "paired_ratio:B:10:canonical_serialization": 16592742231461936379,
      "paired_ratio:B:10:legal_validation": 3856068582022129781,
      "paired_ratio:B:10:solidity_source_generation": 6919517410764382407,
      "paired_ratio:B:10:structural_validation": 3437844573634144493,
      "paired_ratio:B:25:canonical_serialization": 5389186886151567180,
      "paired_ratio:B:25:legal_validation": 6041390972183810323,
      "paired_ratio:B:25:solidity_source_generation": 17006016522926234772,
      "paired_ratio:B:25:structural_validation": 9916846940077423923,
      "paired_ratio:B:50:canonical_serialization": 16159003014351855619,
      "paired_ratio:B:50:legal_validation": 11138943533228123516,
      "paired_ratio:B:50:solidity_source_generation": 12770820591231758569,
      "paired_ratio:B:50:structural_validation": 17517169001136726176,
      "paired_ratio:C:0:canonical_serialization": 2316774381514317249,
      "paired_ratio:C:0:legal_validation": 16459817112698480945,
      "paired_ratio:C:0:solidity_source_generation": 15118749138582673888,
      "paired_ratio:C:0:structural_validation": 5708623122158063559,
      "paired_ratio:C:100:canonical_serialization": 15112761628718908373,
      "paired_ratio:C:100:legal_validation": 14120715541209347492,
      "paired_ratio:C:100:solidity_source_generation": 12566967653503389220,
      "paired_ratio:C:100:structural_validation": 11800215156264592929,
      "paired_ratio:C:10:canonical_serialization": 13156372163015362082,
      "paired_ratio:C:10:legal_validation": 10240030619828959737,
      "paired_ratio:C:10:solidity_source_generation": 5817108399736810331,
      "paired_ratio:C:10:structural_validation": 10053747285597898845,
      "paired_ratio:C:25:canonical_serialization": 2846209432341498950,
      "paired_ratio:C:25:legal_validation": 5466027064649069441,
      "paired_ratio:C:25:solidity_source_generation": 4295636656033307725,
      "paired_ratio:C:25:structural_validation": 16575949818499113546,
      "paired_ratio:C:50:canonical_serialization": 18114689010586336697,
      "paired_ratio:C:50:legal_validation": 6377548432353291743,
      "paired_ratio:C:50:solidity_source_generation": 7502161708088637209,
      "paired_ratio:C:50:structural_validation": 12004312394072377492,
      "primary:A:0:canonical_serialization": 18154625299952505585,
      "primary:A:0:legal_validation": 1498123264401230744,
      "primary:A:0:solidity_source_generation": 16581847741788850561,
      "primary:A:0:structural_validation": 3459795610120135953,
      "primary:A:100:canonical_serialization": 8202729792967580484,
      "primary:A:100:legal_validation": 17248504310742431735,
      "primary:A:100:solidity_source_generation": 9763525060889100541,
      "primary:A:100:structural_validation": 5111818171225789935,
      "primary:A:10:canonical_serialization": 17802102605270355320,
      "primary:A:10:legal_validation": 6151918771749051680,
      "primary:A:10:solidity_source_generation": 15450648961570823053,
      "primary:A:10:structural_validation": 7456359109837148378,
      "primary:A:25:canonical_serialization": 13807157656863395351,
      "primary:A:25:legal_validation": 6412540112605519750,
      "primary:A:25:solidity_source_generation": 6015002599234262657,
      "primary:A:25:structural_validation": 17919798262035174742,
      "primary:A:50:canonical_serialization": 13429733588967939577,
      "primary:A:50:legal_validation": 16134693277358958892,
      "primary:A:50:solidity_source_generation": 10871624781054621385,
      "primary:A:50:structural_validation": 7489210317703195816,
      "primary:B:0:canonical_serialization": 701723155206242596,
      "primary:B:0:legal_validation": 7078540516414402795,
      "primary:B:0:solidity_source_generation": 5832278339173928941,
      "primary:B:0:structural_validation": 16747906381187121888,
      "primary:B:100:canonical_serialization": 15430662614648008035,
      "primary:B:100:legal_validation": 8908426847363564512,
      "primary:B:100:solidity_source_generation": 12740146626509592469,
      "primary:B:100:structural_validation": 4369848359481133707,
      "primary:B:10:canonical_serialization": 7401637103034910568,
      "primary:B:10:legal_validation": 10098013218209212156,
      "primary:B:10:solidity_source_generation": 17975371290936877106,
      "primary:B:10:structural_validation": 5110166875943029122,
      "primary:B:25:canonical_serialization": 132278353277919979,
      "primary:B:25:legal_validation": 2661263403522542187,
      "primary:B:25:solidity_source_generation": 15051041359292596400,
      "primary:B:25:structural_validation": 313185852927722224,
      "primary:B:50:canonical_serialization": 3136613693672000184,
      "primary:B:50:legal_validation": 8919916172192384653,
      "primary:B:50:solidity_source_generation": 248763601852036676,
      "primary:B:50:structural_validation": 11363147647264550914,
      "primary:C:0:canonical_serialization": 6959849184384015233,
      "primary:C:0:legal_validation": 7135771350938229545,
      "primary:C:0:solidity_source_generation": 13008141242536638325,
      "primary:C:0:structural_validation": 7554622324858838754,
      "primary:C:100:canonical_serialization": 11655436401321452122,
      "primary:C:100:legal_validation": 6575303250798889168,
      "primary:C:100:solidity_source_generation": 7958005453439647366,
      "primary:C:100:structural_validation": 14278345867149334355,
      "primary:C:10:canonical_serialization": 17078446932696203610,
      "primary:C:10:legal_validation": 14090712783192886774,
      "primary:C:10:solidity_source_generation": 1750435341366381566,
      "primary:C:10:structural_validation": 3107096653908918481,
      "primary:C:25:canonical_serialization": 13478297951637156785,
      "primary:C:25:legal_validation": 8987981016569136461,
      "primary:C:25:solidity_source_generation": 8352095401002161052,
      "primary:C:25:structural_validation": 17647729860925347201,
      "primary:C:50:canonical_serialization": 4181229264193304205,
      "primary:C:50:legal_validation": 15267838077821563843,
      "primary:C:50:solidity_source_generation": 9303357514535686308,
      "primary:C:50:structural_validation": 14195661632599276559
    },
    "quantile_convention": "linear interpolation, type 7",
    "replicates": 10000
  },
  "combinations_per_run": 60,
  "created_utc": "2026-12-01T17:23:02.092220+00:00",
  "independent_process_ids": [
    71165,
    73102,
    73367,
    73644,
    73983,
    74199,
    74358,
    75236,
    75610,
    10087
  ],
  "input_run_ids": [
    "tosem-v2-20261201-r01",
    "tosem-v2-20261201-r02",
    "tosem-v2-20261201-r03",
    "tosem-v2-20261201-r04",
    "tosem-v2-20261201-r05",
    "tosem-v2-20261201-r06",
    "tosem-v2-20261201-r07",
    "tosem-v2-20261201-r08",
    "tosem-v2-20261201-r09",
    "tosem-v2-20261201-r10"
  ],
  "limitations": [
    "Ten independent runs provide limited bootstrap precision.",
    "Bootstrap intervals do not eliminate machine, process, or temporal effects.",
    "The 100 within-run observations are not treated as independent sessions.",
    "Python-side measurements do not establish Solidity compilation, execution, deployment, or gas scalability.",
    "Legal validation timing uses the fixed currently registered rule set; it is not a legal-rule-count scalability experiment."
  ],
  "number_of_independent_runs": 10,
  "operations": [
    "canonical_serialization",
    "legal_validation",
    "solidity_source_generation",
    "structural_validation"
  ],
  "output_files": [
    "aggregate_estimates.csv",
    "paired_growth_ratios.csv",
    "aggregation_metadata.json"
  ],
  "paired_comparison": {
    "definition": "workload run-level median divided by same-family baseline run-level median, paired by run",
    "resampling_unit": "complete within-run paired ratios"
  },
  "primary_statistic": "median of independent run-level medians",
  "protocol": "TOSEM-RQ2-V2",
  "runs": [
    {
      "ended_utc": "2026-12-01T13:51:41.473200+00:00",
      "execution_order_seed": 4073780699,
      "independent_process_id": 71165,
      "measured_iterations_per_combination": 100,
      "run_id": "tosem-v2-20261201-r01",
      "started_utc": "2026-12-01T13:51:38.640279+00:00",
      "warmups_per_combination": 10,
      "workload_seed": 20261201
    },
    {
      "ended_utc": "2026-12-01T15:26:44.081249+00:00",
      "execution_order_seed": 2075331946,
      "independent_process_id": 73102,
      "measured_iterations_per_combination": 100,
      "run_id": "tosem-v2-20261201-r02",
      "started_utc": "2026-12-01T15:26:40.438053+00:00",
      "warmups_per_combination": 10,
      "workload_seed": 20261201
    },
    {
      "ended_utc": "2026-12-01T15:29:18.903988+00:00",
      "execution_order_seed": 4290317629,
      "independent_process_id": 73367,
      "measured_iterations_per_combination": 100,
      "run_id": "tosem-v2-20261201-r03",
      "started_utc": "2026-12-01T15:29:15.681132+00:00",
      "warmups_per_combination": 10,
      "workload_seed": 20261201
    },
    {
      "ended_utc": "2026-12-01T15:31:21.597261+00:00",
      "execution_order_seed": 583279167,
      "independent_process_id": 73644,
      "measured_iterations_per_combination": 100,
      "run_id": "tosem-v2-20261201-r04",
      "started_utc": "2026-12-01T15:31:18.139656+00:00",
      "warmups_per_combination": 10,
      "workload_seed": 20261201
    },
    {
      "ended_utc": "2026-12-01T15:33:21.443371+00:00",
      "execution_order_seed": 2421506103,
      "independent_process_id": 73983,
      "measured_iterations_per_combination": 100,
      "run_id": "tosem-v2-20261201-r05",
      "started_utc": "2026-12-01T15:33:18.015701+00:00",
      "warmups_per_combination": 10,
      "workload_seed": 20261201
    },
    {
      "ended_utc": "2026-12-01T15:34:42.905769+00:00",
      "execution_order_seed": 2131849998,
      "independent_process_id": 74199,
      "measured_iterations_per_combination": 100,
      "run_id": "tosem-v2-20261201-r06",
      "started_utc": "2026-12-01T15:34:39.724798+00:00",
      "warmups_per_combination": 10,
      "workload_seed": 20261201
    },
    {
      "ended_utc": "2026-12-01T15:35:50.769767+00:00",
      "execution_order_seed": 456487249,
      "independent_process_id": 74358,
      "measured_iterations_per_combination": 100,
      "run_id": "tosem-v2-20261201-r07",
      "started_utc": "2026-12-01T15:35:47.713079+00:00",
      "warmups_per_combination": 10,
      "workload_seed": 20261201
    },
    {
      "ended_utc": "2026-12-01T15:43:22.192120+00:00",
      "execution_order_seed": 1509113356,
      "independent_process_id": 75236,
      "measured_iterations_per_combination": 100,
      "run_id": "tosem-v2-20261201-r08",
      "started_utc": "2026-12-01T15:43:18.610787+00:00",
      "warmups_per_combination": 10,
      "workload_seed": 20261201
    },
    {
      "ended_utc": "2026-12-01T15:46:50.596804+00:00",
      "execution_order_seed": 3327201766,
      "independent_process_id": 75610,
      "measured_iterations_per_combination": 100,
      "run_id": "tosem-v2-20261201-r09",
      "started_utc": "2026-12-01T15:46:46.981068+00:00",
      "warmups_per_combination": 10,
      "workload_seed": 20261201
    },
    {
      "ended_utc": "2026-12-01T16:31:40.413171+00:00",
      "execution_order_seed": 2054181191,
      "independent_process_id": 10087,
      "measured_iterations_per_combination": 100,
      "run_id": "tosem-v2-20261201-r10",
      "started_utc": "2026-12-01T16:31:36.954125+00:00",
      "warmups_per_combination": 10,
      "workload_seed": 20261201
    }
  ],
  "within_run_sample_size": 100,
  "workload_count": 15
}
```

---
**Report status:** Draft generated from the existing ten-run aggregation. Review run archive locations and verify the complete raw-data package before external submission or publication.
