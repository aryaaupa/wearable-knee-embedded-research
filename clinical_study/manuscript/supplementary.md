---
title: "Supplementary information: Reference consistency and identifiability checks for embedded knee-wearable inference"
author: "[Human authors to confirm]"
date: "16 December 2026 — working research record"
geometry: margin=0.85in
fontsize: 10pt
---

## Supplementary Note 1: ambiguity sets and interpretation

Let $x=(\theta_f,\theta_s,\omega_f,\omega_s)$, with ideal measurements $h_s=(g\sin\theta_s,g\cos\theta_s,\omega_s)$. The Jacobian is

$$H_s=\begin{pmatrix}0&g\cos\theta_s&0&0\\0&-g\sin\theta_s&0&0\\0&0&0&1\end{pmatrix}.$$

Its rank is two for $g\ne0$. In the allowed kinematic family, $\dot\theta_i=\omega_i$ with independent unknown segment drives. Adding a constant $a$ to femur orientation preserves every shank measurement and its time derivatives, but changes $q=\theta_s-\theta_f$ by $-a$. Therefore, measurement history alone does not identify that output over this family. If two admissible outputs differ by $d$, the triangle inequality gives $\max(|\hat q-q_1|,|\hat q-q_2|)\ge d/2$ for any deterministic point estimate based on the common measurement. The 20° example is an illustrative selected separation, not a literature-derived clinical cutoff or population confidence bound. Arbitrarily restricting femur state can shrink the ambiguity set.

Adding the corresponding known-frame femur gravity/gyro triad gives rank four in this planar ideal model. This does not solve three-dimensional heading, initial calibration, translational acceleration or soft-tissue problems. These results are consistent with existing inertial-chain observability literature; no new general theorem is claimed. Finite-difference checks, seed and absolute tolerance are recorded in `observability_verification.json`.

For torque $\tau=r_qF_q-r_hF_h$, increments $\Delta F=(r_h/r_q,1)c$ lie in the measurement null space. Positive co-contraction increments are feasible in an appropriate interior force region. This illustrates why a net moment cannot uniquely decompose muscle forces. Ligament loading additionally depends on contact, geometry, recruitment and constitutive properties. No ACL load is calculated by this algebra; the moment-arm constants in the numerical check are arbitrary coefficients rather than patient anatomy.

## Supplementary Note 2: model capabilities and virtual sensing

The supplied scaled Gait2392 model explicitly declares CC BY 3.0 in its credits and attributes its original creators. The OpenSim 4.6 audit found 23 coordinates and 92 Thelen2003Muscle elements. The right knee has one independent coordinate, range approximately −120 to +10°, and no ligament elements. Right-knee generalized-coordinate output thus does not independently measure frontal/transverse angles or anterior laxity. The deterministic translation sweep and moment arms characterize this particular model, not an anatomical population.

The virtual scenario fixes all coordinates except knee flexion, $\theta(t)=55-45\cos(2\pi t/2.5)$ degrees for five seconds at 100 Hz. A body-fixed station at (0.02, −0.2, 0) m defines a virtual sensor. Specific force is $R^T(\ddot p-g)$; body angular velocity comes from SO(3) increments. Numerical differences at endpoints are implementation approximations. This scenario is not closed-chain athletic loading, landing, cutting, ski–snow interaction or a validated injury event. No external forces, muscle recruitment or ligament mechanics were solved. Synthetic outputs are openly reproducible, with original model attribution and no claimed synthetic-to-real validation.

![Supplementary Figure 2. Prescribed knee flexion and virtual tibial gyroscope/specific-force components from the executed OpenSim scenario. No stochastic variation or population intervals are represented.](../figures/supplementary_virtual_imu.png){width=95%}

## Supplementary Note 3: primary extraction and physical checks

The primary benchmark used the published segmented right-foot cycles, retaining their paired signals and references. We decoded MCOS tables rather than guessing opaque-array content. The table object identity, row/column counts, names and time sequence were checked; the first self-selected cycle per participant matched a raw .mot and .sto file at its original times. These checks establish faithful extraction. They do not verify the original physical synchronization or reference accuracy. Native input gains were not independently calibrated.

Post-analysis replay of all supplied reference coordinates through each participant's level-ground model produced shank speed norm for a fixed first self-selected cycle. Its zero-lag correlation with published gyro norm was low in several participants. No diagnostic-derived lag or gain was applied to the estimator data. A supplementary direct optical shank-marker check was also inspected where files were present; it did not establish a documented resolution. These exploratory observations must not be recast as a demonstrated dataset error or as proof that shank sensing fails physiologically. Source processing documentation or additional independent evidence is required.

![Supplementary Figure 1. Standardized gyro speed norm and OpenSim-derived tibial speed norm in the first self-selected right-foot cycle for all ten participants. Standardization is for visualization only; no trace shift was fitted. Low agreement is an unresolved diagnostic concern.](../figures/supplementary_pairing_traces.png){width=100%}

The independent control used the common tracked-box marker names `top_right`, `top_left`, `top_imu` and the published MCU frame column. Using the same rigid-frame/SO(3) diagnostic, 491 of 499 discovered marker files had matching paired lengths and consecutive frame identities. Eight unequal-length trials were excluded before correlation calculation. No low-correlation trial was excluded. All 25 participants remained. Correlation is invariant to a fixed orientation rotation and positive unit gain, making it useful as a diagnostic, but it is not a measure of absolute sensor agreement or joint-angle accuracy. Different hardware and attachment configurations prevent attributing dataset differences to synchronization alone.

## Supplementary Note 4: calibration information and reference spikes

For centered sensor angular velocities $w_t$, infinitesimal rotational perturbation has derivative $-[w_t]_\times$. Summing derivative products gives $\mathcal I=\sum_t(\|w_t\|^2I-w_tw_t^T)$, the rotational information shape after constant-bias centering. If a common isotropic noise variance were valid and specified, multiplication by its inverse would yield the corresponding ideal information scale. We do not estimate that variance from contaminated reference residuals or report a Cramér–Rao bound. Single-axis excitation has a null rotational direction. Richer excitation can reduce conditioning problems, conditional on a valid measurement model.

Rotation and bias were fitted with proper orthogonal Procrustes after centering. Three fixed calibration trials were kept outside the common 50-test-trial set. No provided all-trial alignment entered the held-out fit. Comparisons to a newly fitted all-data rotation are saved only as descriptive sensitivity quantities; they are not an independent truth. All active frames were retained, including optical derivative discontinuities. Four segment/trial pairs exceeded 20 rad/s in their optical derivative; their large contributions cannot be interpreted as normal IMU noise or solely poor calibration. A single cadaveric limb cannot support population anatomy or clinical generalization.

## Supplementary Note 5: interval meaning and resource categories

With four exchangeable participant calibration maxima and a model fixed using separate participants, the nominal 80% split-conformal threshold is the largest score. The exchangeable unit is the entire recorded participant, including its task/time structure. The method does not create a 95% finite interval from the many windows within four people. The two targets were calibrated separately; no joint two-outcome coverage guarantee is claimed. P10 is one test participant, not a population calibration experiment. Reference/model errors and shifted sensors may violate the interpretation needed for practical medical use.

The affine map combines two 30-feature linear outputs. Standardization is absorbed into 60 coefficients and two intercepts; float32 constants use 248 bytes. Arithmetic comprises 60 multiplications and 60 additions per prediction. At 50 Hz, a hypothetical 11-sample × 6-axis float32 history requires 264 bytes; this history buffer and anti-alias filter are not implemented in the generated kernel. The linked harness's 128-byte BSS comprises a synthetic input/output workload. Application stack frames and BSS are not peak system RAM, and constants already included in text must not be counted twice. Compiler floating-point helpers, interrupts, communication and device drivers add costs. No physical/analytical energy result is justified by static size alone.

## Supplementary tables

The following tables are generated from machine-readable outputs without selecting favorable participants. Original full result files include all conditions, targets and designs. Intervals are descriptive, unadjusted participant-bootstrap intervals; no window-wise inferential sample size is used.

<!-- GENERATED_TABLES -->

### Supplementary Table 1: Flexion RMSE (degrees)

| Participant   |   Training mean |   Ridge |   Boosting |
|:--------------|----------------:|--------:|-----------:|
| P01           |          24.313 |  25.615 |     26.02  |
| P02           |          24.171 |  25.579 |     26.191 |
| P03           |          27.089 |  24.556 |     24.279 |
| P04           |          26.354 |  25.579 |     23.757 |
| P05           |          30.574 |  27.147 |     26.43  |
| P06           |          26.785 |  26.9   |     26.117 |
| P07           |          24.221 |  22.399 |     20.007 |
| P08           |          30.703 |  23.161 |     22.177 |
| P09           |          23.582 |  21.42  |     20.184 |
| P10           |          29.465 |  25.446 |     25.018 |

### Supplementary Table 1: Net generalized torque RMSE (N m/kg)

| Participant   |   Training mean |   Ridge |   Boosting |
|:--------------|----------------:|--------:|-----------:|
| P01           |           0.32  |   0.339 |      0.361 |
| P02           |           0.438 |   0.454 |      0.448 |
| P03           |           0.432 |   0.424 |      0.409 |
| P04           |           0.391 |   0.397 |      0.377 |
| P05           |           0.495 |   0.488 |      0.448 |
| P06           |           0.348 |   0.366 |      0.352 |
| P07           |           0.412 |   0.386 |      0.357 |
| P08           |           0.366 |   0.339 |      0.339 |
| P09           |           0.324 |   0.334 |      0.302 |
| P10           |           0.363 |   0.352 |      0.333 |

### Supplementary Table 2: fixed-cycle physical diagnostic

| Participant   |   Zero-lag norm correlation |
|:--------------|----------------------------:|
| P01           |                      0.4054 |
| P02           |                     -0.036  |
| P03           |                      0.1194 |
| P04           |                      0.1676 |
| P05           |                     -0.0506 |
| P06           |                      0.2363 |
| P07           |                     -0.2701 |
| P08           |                      0.1884 |
| P09           |                      0.0494 |
| P10           |                      0.0436 |

### Supplementary Table 3: calibration excitation

| Calibration   | Segment   |   N active |   min / trace |   Condition number |
|:--------------|:----------|-----------:|--------------:|-------------------:|
| V_15_m_110    | femur     |       2623 |        0.0344 |            14.4644 |
| H_15_m_110    | femur     |       1694 |        0.1119 |             4.4374 |
| M_15_m_110    | femur     |       2169 |        0.1342 |             3.5152 |
| V_15_m_110    | tibia     |       2466 |        0.1066 |             4.5854 |
| H_15_m_110    | tibia     |       1718 |        0.0437 |            11.3861 |
| M_15_m_110    | tibia     |       2171 |        0.0649 |             7.4003 |

### Supplementary Table 4: all independent-control exclusions

| trial                                 | reason               |
|:--------------------------------------|:---------------------|
| capture_user01_day2_0005_qtm_walk.mat | Array lengths differ |
| capture_user05_day1_0008_qtm_walk.mat | Array lengths differ |
| capture_user05_day1_0009_qtm_walk.mat | Array lengths differ |
| capture_user16_day2_0005_qtm_walk.mat | Array lengths differ |
| capture_user19_day2_0001_qtm_walk.mat | Array lengths differ |
| capture_user24_day2_0002_qtm_walk.mat | Array lengths differ |
| capture_user26_day2_0002_qtm_walk.mat | Array lengths differ |
| capture_user30_day2_0010_qtm_walk.mat | Array lengths differ |

All 444 primary cycles passed numerical inclusion. The eight control exclusions used unequal array lengths, not correlation or prediction error. Source archive contained 499 matching walking marker files, although the original publication describes 500 trials. No missing file was synthesized.
