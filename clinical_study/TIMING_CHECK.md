# Timing irregularity: 90-cycle raw-data rerun

**Executed December 28, 2026. Exploratory secondary analysis, not a validated
clock correction.** This is an independently implemented rerun prompted by a
previous poster analysis, not the recovered original poster script. The prior
poster figures (60 versus 280 ms, 9/10 methods, 21.6 to 19.8 degrees) are not
reproduced under this explicitly documented analysis and should not be
presented as outputs of this code.

## Source and execution

All ten public Figshare participant ZIPs were downloaded and verified against
the existing archive size/SHA-256 manifest, and all 90 level-ground walking
cycles were recovered from the original frozen cycle inventory (3 speeds ×
3 repetitions × 10 participants). Each raw cycle's six-axis array SHA-256 was
checked against the inventory. The actual supplied level-ground OpenSim
model was used to reconstruct right-tibia angular velocity from the original
IK coordinates. The authors describe cable-based synchronization between
acquisition systems and visual timing checks in their [Scientific Data
article](https://doi.org/10.1038/s41597-023-02679-x); this does not establish
the cause of our later inconsistency in processed cycles. Dataset:
[Dimitrov, Bull and Farina, Figshare v2](https://doi.org/10.6084/m9.figshare.22227337.v2).
No author/source defect is asserted.

**Reproduce:** working code [timing_check.py](scripts/timing_check.py), full
[derived result receipt](results/timing_report.json), test
[test_timing_check.py](tests/test_timing_check.py). Python 3.12.16,
OpenSim 4.6, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0. Use the existing
pinned research environment and allow space for approximately 2.8 GB of
archives plus extraction. Raw archives are not in Git.

```bash
# From repository root and a research environment with dependencies installed.
python clinical_study/scripts/acquire.py --group locomotion
python clinical_study/tests/test_timing_check.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python clinical_study/scripts/timing_check.py
# Output: build/timing-check/timing_report.json (not the original benchmark).
```

The public download host was accessible in the execution environment; no
external assistant settings change was needed. The acquisition script verifies
publisher MD5 and extracts the original archives. The timing script also
checks ZIP SHA-256 when present and the frozen per-cycle hash. It records actual
MAT and model hashes, plus software versions. Existing original result files
are not overwritten by the new analysis; do not commit the local acquisition
cache or accidental manifest changes.

## Diagnostic specification and results

Take the 100 Hz resampled gyroscope's speed norm and the model-reconstructed
tibia speed norm (centered SO(3) derivative). Search signed shifts up to
±400 ms, shortened per cycle if needed to preserve at least 60% and 40 samples
on the same centered reference support for every lag. Positive shift means
the IMU signal appears later: reference[t] is paired with IMU[t + shift].
Estimate shifts using Pearson correlation of norms and, separately, Pearson
correlation of smoothed norm derivatives. These are two criteria on the same
signals, **not two independent reference systems**.

| Diagnostic | Main variable-range analysis | Fixed within-person search-range sensitivity |
|---|---:|---:|
| Mean absolute pairwise shift difference, same person and speed | 92.4 ms | 67.6 ms |
| Mean under 10,000 within-person speed-label permutations | 145.0 ms | 105.5 ms |
| 95% permutation ranges | 120.2–163.6 ms | 84.9–120.9 ms |
| Participant median method agreement within 50 ms | 6/10 | 6/10 |
| Norm estimates at search boundary | 24/90 | 30/90 |

The two methods disagree by more than 50 ms on participant median shifts
for P02, P05, P06 and P07 in the main analysis. All participants and all
90 cycles are included. The fixed-range sensitivity avoids one source of
speed-dependent differences in lag search limits, but may truncate large
candidate shifts. Gait periodicity, differing cycle duration and preprocessing
may still generate apparent peaks without a true clock mismatch; boundary
estimates are particularly weak evidence of a specific lag. The observed
pattern warrants investigating timing/data alignment, not assuming a delay.

## Held-out participant model evaluation

The first repeat for each participant and speed is reserved for calibration
(30 cycles); evaluate other repeats (60 cycles). Each of ten outer folds
holds out one participant from ridge fitting, including nested participant
tuning. Compare corrected and uncorrected ridge on identical reference times
and feature-history support **within each protocol**. The protocols need
not use identical support to each other, so their baseline RMSEs differ.

- **Training-only:** median shift by speed from the nine training people's
  calibration runs; no held-out-person reference used to determine its shift
  or its support. Apply that fold's shift to both training and test repeats.
- **Reference-calibrated:** use each participant's separate first repeat and
  its reference to estimate that person's per-speed shift. The held-out
  participant's evaluation repeats remain excluded from shift estimation and
  model training. This is a reference-assisted procedure, not zero-reference
  deployment.

| Protocol | Uncorrected mean participant RMSE | Corrected | Mean paired improvement | Descriptive 95% participant bootstrap interval | Improved |
|---|---:|---:|---:|---:|---:|
| Training-only shift | 22.96° | 22.99° | −0.03° | −0.92° to +1.03° | 3/10 |
| Reference-calibrated shift | 22.53° | 21.55° | +0.99° | −1.09° to +3.03° | 7/10 |

Both intervals include no improvement. The bootstrap resamples participant
differences, not repeated time samples; it is descriptive given ten subjects
and overlapping training folds. Timing shifts are quantized to 20 ms at the
50 Hz model input rate. The shift protocol is retrospective and may use future
samples for positive shifts; it is not a verified real-time algorithm or a
measured hardware delay. These walking-only subsets cannot replace the
original all-movement benchmark. Do not silently revise the original
ridge coefficient export, accuracy statements or the existing manuscript.

## Suggested updated poster wording

> Across 90 level-ground walking cycles, candidate timing shifts were more
> similar within participant and speed than after within-participant
> permutation (92 versus 145 ms; fixed-range sensitivity: 68 versus 106 ms).
> Two signal-based lag criteria agreed within 50 ms for 6/10 participant
> medians; 24/90 norm-based estimates reached their search boundary. On
> separate evaluation repeats, training-only shift correction did not improve
> participant-average knee-flexion RMSE (22.96° to 22.99°). A reference-
> calibrated correction reduced RMSE from 22.53° to 21.55°, with an uncertain
> paired improvement (95% descriptive interval −1.09° to +3.03°). These results
> indicate a possible timing/reference inconsistency, not an established
> synchronization fault or clinically validated correction.

**Next gate:** compare native acquisition timestamps, trigger edges and
calibrated rigid-fixture angular speed with original paired exports, then
lock a correction on calibration data and test independently before claiming
real-time or clinical accuracy. See [bench protocol](BENCH_VALIDATION_PROTOCOL.md).
