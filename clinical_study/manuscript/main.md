---
title: "Reference consistency and identifiability checks for embedded knee-wearable inference"
author: "[Human authors and affiliations to be confirmed]"
date: "16 December 2026 — research working draft; not approved for submission"
geometry: margin=0.85in
fontsize: 11pt
link-citations: true
---

## Abstract

Sparse inertial wearables are attractive for orthopedic monitoring, but correct embedded computation does not establish valid knee-loading inference. We investigated a restricted observability model, public locomotion references from ten healthy adults, a bone-mounted sensor dataset, and an independent marker–sensor consistency control. The planar model admits different knee angles with identical shank measurements; an executed musculoskeletal model contains one independent knee coordinate and no ligament elements. Participant-independent regression on 444 published cycles produced provisional flexion errors near 24°, but poor reference–gyroscope consistency prevents attributing these errors to sensing limits. An independent 25-person dataset supported the consistency diagnostic. A fitted affine kernel matched Python arithmetic and compiled for two microcontroller architectures. These results support separate checks of reference capability, physical consistency, uncertainty and implementation. They establish neither clinical ACL assessment nor a new general observability limit.

<!-- MAIN_TEXT_START -->

Wearable movement measurements could make orthopedic assessment accessible beyond specialist laboratories. For anterior cruciate ligament (ACL) research, however, the desired output ranges from a segment angle to a joint moment or tissue load, and these quantities require different evidence. ACL loading depends on knee pose, muscle actions, external forces, contact and anatomical geometry [@pmid2005151; @pmid2293634; @pmid33957846]. A net moment does not specify how muscles, contact and ligaments share load. Experimentally calibrated finite-element knees can investigate these mechanisms; a conventional gait model does not automatically provide the same outputs [@pmid30977558].

Orthopedic significance also requires distinguishing mechanical associations from clinical prediction. A prospective study of 205 female athletes associated landing valgus loading with subsequent injury, whereas a larger study of 710 elite female athletes found poor drop-jump screening performance [@pmid15722287; @pmid26867936]. Measurement of a related feature therefore cannot inherit an injury-prediction claim. In skiing, slip-catch, back-weighted landing and dynamic snowplow mechanisms illustrate the relevance of multiplanar loading and equipment interaction, but the present data do not validate skiing [@pmid21515807; @pmid23449837].

Portable ACL sensing, patient-related angular-velocity associations, landing regression and high-speed kinematic validation already have substantial precedents [@pmid36934194; @pmid30326570; @pmid34206782; @pmid33810610]. Formal inertial-chain observability, physics-aware sparse reconstruction and musculoskeletal inertial tracking are also established [@observability2022; @pip2022; @pmid38628437; @sparse2025]. The question addressed here is narrower: does an auditable chain of mathematical, reference, statistical and implementation checks support an orthopedic interpretation of a resource-constrained estimator? We report an executed secondary-analysis checkpoint, including a physical-consistency concern that prevents a clinical interpretation of its benchmark errors. An original biotechnology advance remains unestablished.

## Results

### Reference capability constrains orthopedic interpretation

Ten public participant archives provided a right-shank inertial measurement unit (IMU), optical/force-derived OpenSim references and locomotion tasks [@pmid37949938]. We included 444 right-foot cycles and excluded overlapping left-foot segmentation by design. No cycle failed the specified numerical inclusion criteria. The processed knee coordinate and net generalized torque matched raw reference outputs in the first self-selected cycle from every participant: 20 target comparisons passed. This establishes extraction fidelity, not physical sensor–reference agreement.

OpenSim 4.6 loaded and executed the supplied Gait2392 model [@opensim2018]. The model had 23 coordinates, 92 muscles, one independent right-knee coordinate and no ligament force elements. Forward sweeps produced coordinate-dependent translations and muscle moment arms (Fig. 1). These translations are prescribed model geometry, not independently measured anterior laxity. Consequently, this reference cannot independently validate knee abduction, tibial axial rotation, anterior shear or ACL strain. Newly generated virtual IMUs describe a prescribed kinematic scenario only (Supplementary Fig. 2); they were not used to claim synthetic-to-real transfer.

### Restricted ambiguities survive perfect computation

For an ideal planar gravity–gyroscope measurement model with four segment angle/rate states and independent unknown segment drives, a shank sensor gave measurement-Jacobian rank two; adding a calibrated femur sensor gave rank four (Fig. 2a). Finite differences agreed with the analytical Jacobian within $1.4\times10^{-9}$ across 100 random states. Two allowed static configurations differing by 20° in femur orientation produced identical shank measurements and different knee angles (Fig. 2b). Any deterministic point estimate must err by at least 10° on one member of this pair. This is a bound for the stated ambiguity set, not a universal wearable accuracy threshold. Known dynamics, initial conditions or anatomical restrictions can change that set.

A separate net-torque equilibrium admits a co-contraction null direction: opposing muscle forces can change while preserving the measured moment. Without sufficient recruitment, contact and tissue constraints, net torque does not uniquely specify ligament loading. The illustrative algebra does not estimate ACL force or establish a new general theorem.

Bone-mounted data from one cadaveric limb supplied a distinct calibration check [@pmid34354084]. Using three fixed calibration trials and 50 remaining test trials, the smallest normalized calibration-information eigenvalue ranged from 0.034 to 0.134 (Fig. 2c). Mean held-out vector angular-velocity errors ranged from 0.307–0.308 rad/s for the femur and 0.309–0.313 rad/s for the tibia. Large trial residuals included isolated optical-derivative spikes, reaching 156.6 rad/s against a paired gyro maximum of 5.73 rad/s in one segment/trial. Every trial was retained. Calibration excitation alone cannot explain these errors, and repeated trials on one limb are not independent participants.

### Published pairings permit a benchmark but leave a physical-consistency concern

Under nested participant-independent evaluation, boosting, ridge and training-mean predictions had mean participant flexion RMSEs of 24.02°, 24.78° and 26.73°, respectively (Fig. 3a). Corresponding net generalized torque errors were 0.373, 0.388 and 0.389 N m/kg (Fig. 3b). Boosting-minus-ridge differences were −0.76° (participant-bootstrap 95% interval −1.32 to −0.23°) and −0.015 N m/kg (−0.025 to −0.004). These are descriptive implementation comparisons conditional on published pairings; they do not establish clinically reliable estimation.

A post-analysis physical check compared gyro speed norm with tibial angular speed reconstructed from the paired reference. Across one fixed self-selected cycle per participant, zero-lag correlations ranged from −0.270 to 0.405, with mean 0.085 (Fig. 3c; Supplementary Fig. 1). Poor agreement could reflect processing, timing, model/skin-motion discrepancies or another unresolved issue. It is not proof that the source data are wrong. No test-informed time shift or waveform correction was applied.

An independent public gait dataset provided a positive control for the marker/gyro diagnostic [@multisensor2022]. Of 499 discovered walking marker files, eight unequal-length pairs were excluded; 491 trials across 25 adults remained. The mean of participant-average zero-lag correlations was 0.905 (bootstrap interval 0.893–0.916). This supports feasibility of the diagnostic, but differences in hardware, movements and marker attachment prevent causal comparison between datasets. It does not externally validate the fitted knee estimator. The unresolved first-dataset discrepancy prevents interpreting its large errors as physiological information limits.

### Uncertainty and sensing trade-offs do not rescue unsupported inference

When all stairs were absent from training and the participant was unseen, boosting and ridge flexion errors were 33.47° and 33.19°; torque errors were 0.529 and 0.527 N m/kg (Fig. 4a,b). A fixed 15° sensor-frame rotation produced smaller changes. These tests characterize the implementations and published pairings; they do not isolate anatomical variability or actual placement changes.

A participant-level split-conformal illustration trained on five participants and calibrated on four. At nominal 80% simultaneous participant coverage, interval half-widths were 74.65° and 1.356 N m/kg (Fig. 4c,d). On the single held-out participant, flexion pointwise coverage was 99.45%, yet at least one point fell outside; torque covered all points. High pointwise coverage therefore did not imply narrow or simultaneous coverage. One test participant cannot establish population calibration, and failure of one 80% interval is not by itself a violation of its theoretical guarantee. With four calibration scores, finite distribution-free 90/95% simultaneous intervals are unavailable under the same rule.

The descriptive rate/channel grid produced similar provisional ridge errors across 25–100 Hz (Fig. 5). For all six channels, mean flexion RMSE was 24.72°, 24.78° and 24.77°. The grid does not identify minimum clinically adequate sensing because no justified reliability threshold or resolved reference pairing is available. Payload rates are analytical scenarios; offline downsampling is not a measured power-saving intervention.

### Small embedded arithmetic is a separately verified result

The ridge estimator trained on participants P01–P09 was reduced to an affine map with 62 float32 parameters (248 bytes) and 60 multiplications plus 60 additions per prediction. On 2,000 held-out input vectors, maximum C-versus-Python differences were $3.28\times10^{-5}$° and $1.56\times10^{-7}$ N m/kg. Cortex-M0+ and Cortex-M4 software-floating-point harnesses linked without unresolved symbols, using 2,180 and 1,304 bytes of text/constants, respectively, and 128 bytes of BSS (Fig. 6).

These builds exclude acquisition, anti-alias filters, streaming history, communication and complete uncertainty logic. The 264-byte history scenario at 50 Hz is an analytical buffer budget, not implemented peak RAM. No target timing, power or energy was measured or emulated. The compiler envelope is compatible with considering an MSPM0G3507-class device, but does not establish board-ready firmware. Correct, small arithmetic cannot repair missing biomechanical information or reference uncertainty.

## Discussion

The executed checks separate orthopedic validity from computational feasibility. A supplied musculoskeletal model may contain many muscles while lacking the independent knee degrees of freedom or ligament elements needed for a proposed outcome. An estimator can be participant-independent and numerically reproducible while retaining unresolved physical pairing. A tiny C kernel can faithfully reproduce a model whose clinical interpretation is unsupported. These distinctions are practical design criteria rather than a new universal observability law.

For ACL biomechanics, knee flexion is a useful contextual variable, but it is not sufficient to determine tissue loading. Direct in-vivo and cadaveric studies show dependence on contraction and pose, and specimen-specific finite-element studies require additional tissue/contact information [@pmid7726347; @pmid2293634; @pmid30977558]. Monitoring angles or net moments may eventually support athletic movement assessment when definitions, calibration and task-specific validity are established. Our data do not demonstrate anterior shear, muscle-force separation, interlimb loading asymmetry, skiing perturbations or prospective injury prediction. Greater sensor count can improve a specified kinematic model without making a ligament force uniquely identifiable.

For rehabilitation, a wearable variable could complement longitudinal assessment after independent validation in the intended patient population. Neither the healthy locomotion benchmark nor the unloaded cadaver addresses reconstructed tissue, graft healing or compensation during sport. Return to sport remains a multidisciplinary continuum incorporating functional and psychological assessment, physical examination and biological context [@pmid32347344]. No treatment recommendation, diagnostic accuracy or clearance rule follows from these results.

The uncertainty illustration emphasizes the statistical unit. Thousands of correlated windows cannot replace independent calibration participants. Conservative simultaneous intervals can become too broad to guide interpretation, and distribution shift removes exchangeability-based guarantees. Appropriate uncertainty must address reference/model uncertainty as well as regression residuals. Here, conformal arithmetic was implemented, but useful orthopedic reliability was not established.

The principal limitations are unresolved physical consistency of the primary pairings; a small healthy cohort; short, offline-filtered histories; a limited estimator family; no independent dataset test of the same knee outcomes; one cadaveric specimen; abstract-level appraisal of much clinical literature; and no hardware energy measurement. Low zero-lag correlation identifies a concern, not its cause. More expressive models, documented calibration or different contexts could improve empirical prediction. Our restricted rank calculation cannot rule them out. The original broad investigation and a Nature Biotechnology-level advance are therefore not established. Resolving the consistency concern and obtaining substantive human orthopedic interpretation take priority over further optimization or submission.

<!-- MAIN_TEXT_END -->

## Online Methods

### Design, provenance and analysis sequence

This was secondary computational research without new participants. The analysis protocol was written after P01 schema/unit inspection and before model fitting or held-out error inspection; it was not externally preregistered. Refinements and post-analysis checks are explicitly logged. Public Figshare archives were downloaded through documented URLs and checked against publisher MD5 values; local SHA256 values are recorded. Licences were verified using DataCite: CC BY 4.0 for each dataset and CC BY 3.0 explicitly stated in Gait2392 credits. A separate Zenodo candidate returned HTTP 403 and supplied no numerical data. Access controls were not bypassed.

### Locomotion references and preprocessing

The primary dataset contains ten healthy adults, five women and five men, aged 24–35 years [@pmid37949938]. The right-shank six-axis IMU and lower-leg HDsEMG were sampled at 2000 Hz, optical markers at 100 Hz and forces at 1000 Hz. We did not use EMG to claim quadriceps/hamstring force. MATLAB v5 MCOS tables were decoded with a dataset-specific, schema-checked SciPy reader. Only right-foot gait-cycle structures were used. Inclusion required finite paired arrays, at least 0.4 s, matching IK/ID times and IMU/reference duration discrepancy no greater than one reference sample. All 444 cycles passed; no residual-based exclusion occurred.

The flexion target was $\theta=-q_{\mathrm{knee}}180/\pi$ if starting from radians; the supplied table is already in degrees, so its values were simply negated. The torque target was $\tau_{\theta}=-\tau_q/m$ in N m/kg, preserving power under the sign transformation. Source .mot/.sto headers and all ten first-cycle raw matches establish these conversions; the table torque was not already mass-normalized. Reference uncertainty from skin motion, inverse dynamics and anatomical scaling was not quantified.

IMU values remained in dataset-native numeric units. We applied `resample_poly` at 2000→100 Hz, then 100→target rate, without temporal stretching. Reference values were linearly interpolated at corresponding elapsed times. The first 0.2 s and last 0.1 s were removed to reduce cycle-boundary effects. Lag features used five delays, 0/50/100/150/200 ms, rounded to samples at each rate. They contained no participant identifiers, event times, phase, task labels, anthropometry or reference variables. Filtering was offline; the full preprocessing pipeline is not a validated streaming implementation.

### Estimators, splits and statistics

The primary rate was 50 Hz with all six axes. Ridge used training-only standardization and alpha 0.1, 10 or 1000, selected by three-fold GroupKFold within each outer training set. Histogram gradient boosting used 100 iterations, 15 maximum leaves, minimum leaf size 40, L2 regularization 10, learning rate 0.1 and no early stopping. Targets were fit separately. Every method used up to 3,000 deterministically spaced training samples per participant. Outer validation left one whole participant out in each of ten folds. This is a constrained conventional benchmark, not an exhaustive comparison with all temporal or physics-informed estimators.

Participant RMSE was the primary error summary; MAE and participant R² are saved. Confidence intervals used 10,000 participant-bootstrap resamples with seed 20261216. Paired method differences used the ten paired participant RMSE differences. Intervals are descriptive, unadjusted percentile intervals; no multiplicity-adjusted confirmatory significance claim is made. We report the complete rate/channel grid rather than selecting a test-winning design. Repeated windows were never counted as independent participants. The additional stair test removed all training stairs and all test-participant observations. Sensor rotation applied the same fixed 15° z-axis rotation to both vector triads without retraining.

### Participant-level uncertainty

P01–P05 trained a ridge model with internal participant tuning; P06–P09 supplied calibration scores $s_i=\max_t|y_{it}-\hat y_{it}|$. For $n_c=4$ and miscoverage $\alpha=0.2$, the threshold was order statistic $k=\lceil(n_c+1)(1-\alpha)\rceil=4$. The interval was $\hat y\pm s_{(4)}$. Its simultaneous new-participant interpretation requires exchangeability of complete participant recordings. For 90/95% desired coverage, $k=5>n_c$, giving no finite threshold by this rule. We did not replace participants with windows to obtain narrower intervals. P10 supplied one illustrative test record, separately reported for simultaneous and pointwise coverage. No guarantee is asserted under sensor/task shift or reference/model misspecification.

### Mathematical measurement model

For $x=(\theta_f,\theta_s,\omega_f,\omega_s)$, ideal planar shank measurements were

$$h_s(x)=(g\sin\theta_s,\;g\cos\theta_s,\;\omega_s),\qquad q=\theta_s-\theta_f.$$

The quasi-static gravity term assumes negligible linear acceleration. Kinematic evolution has $\dot\theta_f=\omega_f$, $\dot\theta_s=\omega_s$, with independent unknown drives. The femur angle/rate columns remain absent from shank measurement derivatives under these assumptions. A constant allowed femur offset changes $q$ without changing the full shank measurement trajectory. A calibrated femur triad removes this particular planar ambiguity. Unknown heading, dynamic acceleration, soft tissue and anatomical calibration are outside this ideal model. Central differences used step $10^{-6}$. We did not derive a Cramér–Rao bound for the real dataset.

For the illustrative net torque $\tau=r_qF_q-r_hF_h$, any feasible co-contraction increment proportional to $(r_h/r_q,1)$ preserves $\tau$. Moment-arm values used in the algebra are arbitrary positive coefficients, not patient anatomy. This demonstrates underdetermination of force decomposition without specifying an ACL constitutive/contact model.

### Bone-mounted calibration and reference diagnostics

All 53 movement files in the one-limb dataset were acquired [@pmid34354084]. We constructed right-handed optical frames by Gram–Schmidt orthonormalization of three cluster markers. Symmetric SO(3) increments at 100 Hz yielded body-frame angular velocity. Arrays were truncated to common length where necessary. An optical speed floor of 0.1 rad/s removed pseudo-static samples; no residual-based trimming or lag optimization was used. A proper orthogonal Procrustes rotation and constant bias mapped sensor gyro to optical-frame gyro. Fixed calibration files were V_15_m_110, H_15_m_110 and M_15_m_110; `m` denotes mixed speed. Each was evaluated on the same remaining 50 files. The supplied all-trial alignment was not used as held-out calibration.

After centering $w$, the rotational information shape was $\mathcal I=\sum(\|w\|^2I-ww^T)$. Its smallest eigenvalue divided by trace describes excitation for this local rotation/bias problem. Without a specified noise covariance this is not an absolute Fisher-information or clinical-error bound. Optical derivative spikes were diagnosed after analysis and retained in reported errors.

The post-analysis locomotion check used the first self-selected right-foot cycle for each participant, replayed all supplied coordinates through that participant's level-ground OpenSim model and compared tibial speed norm with resampled gyro norm at zero lag. No gain or timing correction improved estimator test inputs. The independent positive control used fixed common box markers `top_right`, `top_left`, `top_imu`, consecutive published frame indices and matching array lengths [@multisensor2022]. Eight mismatches were excluded, with a complete log. Initial schema checks using a less consistently named third marker were replaced by the common marker name, independently of residuals. This check was added after primary results and is not confirmatory clinical validation.

### Forward modeling and embedded verification

OpenSim 4.6 executed P01 model position sweeps at 1° intervals over 0–110° flexion and computed four muscle coordinate moment arms. A smooth prescribed flexion scenario generated virtual body gyroscopes and station specific force by numerical differentiation. It involved no contact, inverse dynamics, optimized muscle recruitment or ligament force. It is a model-capability and software check.

For one fixed ridge fold, scaling was absorbed into coefficients: $a_j=\beta_j/\sigma_j$, $b=\beta_0-\sum a_j\mu_j$. Portable C evaluated two affine outputs on 30 lag features. GCC host arithmetic was compared with float64 Python predictions on 2,000 P10 inputs, tolerance $10^{-3}$ in each output's units. GNU ARM 14.2.1 compiled freestanding synthetic harnesses with `-Os`, software floating point and a common linker envelope for Cortex-M0+ and Cortex-M4. ELF section sizes and per-application-function stack frames were extracted; runtime-helper/interrupt stack, peripherals and peak RAM are unmeasured. The official [MSPM0G3507 datasheet](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf), accessed 16 December 2026, lists 128 KB flash, 32 KB SRAM and operation up to 80 MHz. No board execution or energy estimate is inferred from those specifications. Grid payload assumes two bytes per channel sample and omits communication overhead; it is not recorded traffic or power.

## Data availability

Original data: Figshare [locomotion archive](https://doi.org/10.6084/m9.figshare.22227337.v2), [bone-mounted collection](https://doi.org/10.6084/m9.figshare.c.5328773) and [independent gait archive](https://doi.org/10.6084/m9.figshare.14727231.v1). Provenance, verified checksums, exclusions, derived outputs and acquisition scripts are provided in the project repository. Original archives/full texts are excluded from Git. No patient injury-outcome data were analyzed. Human authors must verify the final data statement and institutional secondary-use determination.

## Code availability

Source, frozen protocol, results, figure scripts, numerical tests and C kernel are at <https://github.com/aryaaupa/wearable-knee-embedded-research>. The exact final manuscript commit will be recorded in the repository delivery report; no archival DOI or release accession is invented. Dependencies and seed are pinned in `clinical_study/requirements.txt` and code. `clinical_study/reproduce.sh` documents execution, including external tool requirements.

## Acknowledgments

[Human authors to confirm contributors, funding, facility acknowledgments and permissions. No funding is asserted.]

## Author contributions

[Human authors to record actual CRediT contributions, author order, affiliations, accountability and final approval. Orthopedic review has been requested in a separate repository document but has not been claimed as completed.]

## Competing interests

[Each human author must supply and approve a declaration. No absence of competing interests is asserted.]

## AI assistance

OpenAI ChatGPT/Codex assisted literature retrieval, programming, computation, analysis and manuscript drafting. Human authors must critically verify scientific interpretations, source accuracy and outputs, approve the final disclosure and accept responsibility. No AI system is an author. No human authorship, approval or independent peer review is implied by this working draft.

## Figure captions

**Figure 1 | Reference capability and implementation chain.** (a) Evidence stages. (b) Deterministic changes of prescribed model-frame translations relative to 0° flexion in the executed P01 Gait2392 model. These are not measured anterior laxity. (c) Four muscle moment arms relative to the supplied knee coordinate, not inferred muscle forces. The model has one independent knee coordinate and no ligament elements. Curves are deterministic model calculations; no population uncertainty is represented.

![Figure 1.](../figures/figure1_model_and_evidence.png){width=95%}

**Figure 2 | Restricted identifiability and calibration excitation.** (a) Analytical Jacobian rank for a four-state planar ideal measurement model with known sensor frames. (b) Allowed femur offsets alter knee angle while leaving shank signals identical. This construction does not bound every possible constrained dynamic model. (c) Smallest centered-gyro rotational-information eigenvalue divided by trace for three fixed calibration movements, separately for femur and tibia sensors on one cadaveric limb. Trial differences are not independent-person evidence.

![Figure 2.](../figures/figure2_identifiability.png){width=95%}

**Figure 3 | Provisional benchmark and physical-consistency concern.** (a,b) Participant-independent RMSE under published pairings; dots are ten participants, black squares their mean and bars percentile participant-bootstrap 95% intervals (10,000 resamples). Results cannot yet be attributed to physiological sensing limits. (c) Zero-lag speed-norm correlations: ¹one fixed reference/gyro cycle per participant in the primary dataset, versus ²participant averages over 491 valid independent marker/gyro trials across 25 adults. Black lines indicate means. Different protocols prevent a causal dataset-quality comparison; correlation does not establish absolute agreement.

![Figure 3.](../figures/figure3_benchmark_and_pairing.png){width=95%}

**Figure 4 | Shift tests and participant-level uncertainty.** (a,b) Mean participant errors with descriptive bootstrap 95% intervals, ten held-out participants per condition. Rotation is a simulated fixed frame error; unseen stairs excludes all stairs from training. Pairing concerns apply to every condition. (c,d) Maximum absolute residual per calibration participant; dashed line is the finite-sample nominal 80% participant-level threshold. Models trained on P01–P05; P06–P09 calibrated; P10 was the single illustrated test participant. Pointwise and all-point coverage are distinct; no clinical coverage guarantee is established.

![Figure 4.](../figures/figure4_shift_and_uncertainty.png){width=95%}

**Figure 5 | Descriptive channel/rate grid.** (a,b) Mean of ten participant RMSEs for nested-tuned ridge. All nine designs are shown; none is selected as a confirmed reliable operating point. (c) Flexion error versus nominal raw payload under two bytes per channel sample. These are offline resampling/payload scenarios, not measured energy, transmitted traffic or minimum clinical requirements. Correlated rates do not constitute independent replications.

![Figure 5.](../figures/figure5_sensing_grid.png){width=95%}

**Figure 6 | Verified affine computation and compiled resource scope.** (a) Text/constants in two linked software-floating-point synthetic harnesses. (b) Parameter bytes, harness BSS and a separately calculated history-buffer scenario are different resource categories and must not be summed as measured peak memory. (c) Host numerical verification and arithmetic counts. No MCU execution, latency, complete firmware memory, energy or patient validity was measured.

![Figure 6.](../figures/figure6_embedded.png){width=95%}

## References
