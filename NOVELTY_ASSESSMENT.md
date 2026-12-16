# Novelty assessment — updated 16 December 2026

**The Nature Biotechnology originality/significance gate remains unmet.** The work now contains executed secondary-data analyses, mathematical verification, OpenSim forward checks and compiled inference. These do not establish a new biotechnology capability or a clinically validated ACL assessment. No missing earlier archive has been recovered.

## Closest prior work

- [Kok et al., inertial-chain observability](https://doi.org/10.1016/j.conengprac.2022.105206): direct precedent for relative-motion observability. Our restricted planar rank/invariance example is explanatory, not a new general theorem.
- [PIP](https://doi.org/10.1109/CVPR52688.2022.01282): established physics-aware sparse inertial reconstruction. Neither adding a musculoskeletal model nor compiling arithmetic creates novelty alone.
- [Nitschke et al., 2024 optimal-control reconstruction](https://doi.org/10.3389/fbioe.2024.1285845) and [2025 sparse setup comparison](https://doi.org/10.3389/fbioe.2025.1507162): direct precedents for physics-based kinematics/kinetics and configuration studies.
- [Portable ACL sensing review](https://doi.org/10.1038/s41746-023-00782-2), [kinetics review](https://doi.org/10.3390/s24072163), [landing regression](https://doi.org/10.3390/s21134383), [MoJoXlab](https://doi.org/10.2196/17872): existing orthopedic wearable estimation, including actual ACLR cohorts in some studies.
- [Weygers et al.](https://doi.org/10.1038/s41597-021-00995-8): sensor-to-bone alignment validation and excitation already central to the original dataset publication.

Identities verified through PubMed, exact Crossref DOI records and publisher/repository sources. `clinical_study/literature/comparison_matrix.csv` contains 22 detailed orthopedic/method/dataset comparisons. Seventy DOI-bearing PubMed records and five exact engineering DOI records are catalogued. Most clinical papers have abstract-level appraisal only, not comprehensive full-text review; the literature investigation is targeted and incomplete as a systematic review.

## Narrowed research question and executed gate experiments

We narrowed the question to whether an auditable claim chain—from reference capability and physical consistency, through participant-independent uncertainty, to embedded arithmetic—supports orthopedic interpretation. A limited secondary benchmark (10 participants; 444 right-foot cycles), one-limb calibration analysis, and an independent 25-person marker/IMU diagnostic were run to test feasibility and failure conditions, not a large confirmatory clinical study. Protocol recorded before estimator fitting; post-analysis checks labelled separately.

The source-pairing discrepancy remains unresolved, so observed benchmark error cannot yet be claimed as a physiological observability limit. The source model has no ACL element and only one independent knee coordinate. Compiler and C/Python verification show a small correct arithmetic kernel, not useful clinical prediction or measured low-energy operation. These are valuable falsification/checkpoint findings; they do not establish that the candidate integrated audit is a novel journal contribution. A manuscript working draft reports them with these boundaries.

## Decision

Do not launch a larger hyperparameter sweep, add neural-network complexity, invent clinical outcomes, or recast the same results as an original Nature Biotechnology advance. First resolve reference/sensor consistency with defensible evidence, obtain substantive orthopedic interpretation, and identify an original, externally valid capability beyond these precedents. If that cannot be achieved with permitted public resources, retain the reproducible limitations study and consider a more appropriate methods/biomechanics venue after validation. The present blocker is scientific, not formatting.
