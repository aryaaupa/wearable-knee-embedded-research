---
title: "Supplementary Information: Reference-integrity gating for wearable biomechanics and embedded knee inference"
date: "28 December 2026"
geometry: margin=0.85in
fontsize: 11pt
---

## Supplementary Table 1 | Study and validation units

| Evidence source | Number of independent individuals | Recording unit | Analysis role |
|---|---:|---|---|
| Locomotion primary dataset | 10 | 444 right-foot cycles | Provisional knee flexion/moment benchmark |
| Locomotion timing reanalysis | Same 10 | 90 level-walking cycles | Candidate lag diagnostics; 30 calibration, 60 evaluation cycles |
| Bone-mounted dataset | 1 cadaveric limb | 53 movements | Optical–gyro calibration and restricted ambiguity illustration |
| Independent rigid-marker/IMU dataset | 25 | 491 usable trials | Reference-pair stress test, 13 development and 12 held-out |
| Host synthetic stream | Not applicable | 4,086 generated ready outputs | Arithmetic and fault behavior, not clinical validation |

Original raw data and verified hash receipts are linked from the manuscript and the repository. No new patients or injury outcomes were studied.

## Supplementary Table 2 | Independent stress-test outcomes

All percentages are averages of participant-specific fractions, not pooled perturbation counts. A 20-ms absolute nominal added-index tolerance was used for correct-pair cases. A wrong-trial pair is always a known wrong pair irrespective of the candidate lag.

| Split, condition | Cases | Always-return within tolerance (%) | Gate accepted (%) | Gate accepted within tolerance (%) | Gate accepted out of tolerance or wrong (%) |
|---|---:|---:|---:|---:|---:|
| Development, clean | 1,265 | 97.95 | 79.47 | 77.81 | 1.66 |
| Development, noisy | 1,265 | 96.78 | 27.46 | 25.79 | 1.66 |
| Development, wrong | 253 | Not applicable | 2.77 | Not applicable | 2.77 |
| Held-out, clean | 1,190 | 99.58 | 67.76 | 67.35 | 0.42 |
| Held-out, noisy | 1,190 | 99.58 | 28.49 | 28.07 | 0.42 |
| Held-out, wrong | 238 | Not applicable | 0.83 | Not applicable | 0.83 |

The chosen correlation, peak-separation and agreement thresholds were 0.90, 0.15 and 10 ms; boundary maxima were rejected. In the post-hoc correlation-only comparator the threshold selected from the same development grid and constraints was 0.90. Its decisions were identical on every one of the 5,401 cases (including held-out participants). No incremental benefit of the multi-criterion gate is demonstrated.

## Supplementary Table 3 | Timing correction

| Held-out protocol | Mean baseline flexion RMSE | Mean corrected RMSE | Mean paired improvement | Descriptive 95% participant interval | Participants improved |
|---|---:|---:|---:|---:|---:|
| Training-only correction | 22.96° | 22.99° | −0.03° | −0.92 to 1.03° | 3/10 |
| Reference-assisted correction | 22.53° | 21.55° | 0.99° | −1.09 to 3.03° | 7/10 |

Identical target-time and history support within each protocol; support differs between protocols. No evaluation repeat was used for its own lag estimation. Candidate shifts were variable and boundary-limited; no physical cause established.

## Supplementary Figure 1 | Restricted identifiability and calibration

![Analytical model and one-limb calibration.](../figures/figure2_identifiability.pdf){width=95%}

(a) Four-state ideal planar measurement Jacobian; shank rank two under independent unknown femur/shank drives. (b) Two allowed configurations with the same shank signal and different joint angle. (c) Minimum normalized calibration-information eigenvalue in fixed calibration movements for one cadaveric limb. Neither a universal observability limit nor a population accuracy estimate follows.

## Supplementary Figure 2 | Task shift and participant-level uncertainty

![Shift and uncertainty.](../figures/figure4_shift_and_uncertainty.pdf){width=95%}

The unseen-stair experiment withheld all stairs from training and the test participant. A fixed 15° sensor rotation was simulated. Participant-level split-conformal illustration with four calibration people used a nominal 80% simultaneous coverage construction; half-widths 74.65° and 1.356 N m/kg. Only one illustrative person was tested. These calculations do not establish clinical calibration or coverage under shift.

## Supplementary Figure 3 | Descriptive sensing design grid

![Rate and channel grid.](../figures/figure5_sensing_grid.pdf){width=95%}

Rates and channel subsets are compared on the original provisional pairings, not after timing correction. Filtered streams and payload quantities are offline computational scenarios, not measured radio or power performance.

## Supplementary Figure 4 | Original physical diagnostic traces

![Reference pairing traces.](../figures/supplementary_pairing_traces.pdf){width=95%}

One fixed self-selected cycle per original participant. A poor zero-lag correlation is a signal-level inconsistency, not attribution of its physical cause.

## Reproduction details

From the repository root, use the pinned research environment and original data acquisition scripts, then run:

```bash
python clinical_study/tests/test_timing_check.py
python clinical_study/scripts/timing_check.py
python clinical_study/tests/test_reference_stress.py
python clinical_study/scripts/reference_stress.py
python clinical_study/scripts/nbt_revision_figures.py
make test-stream
make audit-derived
```

Acquisition of the complete locomotion and independent marker/gyroscope archives is required for the full raw-data scripts; do not commit those archives. The exact run receipts include candidate lags, fold results, trial-table checksum and participant-level summaries. Original baseline figures and files were retained rather than changed in place.
