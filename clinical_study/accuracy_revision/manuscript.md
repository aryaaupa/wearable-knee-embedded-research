---
title: "Reference integrity and sensor architecture govern the accuracy of wearable knee-flexion inference"
author: "Arya Upadhyay — University of Texas at Austin (additional authors and corresponding author to be confirmed)"
date: "28 December 2026"
---

## Abstract

Wearable knee-angle estimation depends on both the integrity of biomechanical references and the information captured by sensors. We investigated unexpectedly large errors in a single-shank inertial benchmark and evaluated a redesign against independent optical measurements. In 90 published walking cycles, segmented inverse kinematics matched raw source files, and overlapping inertial windows agreed exactly. Optical marker-derived shank speed agreed with reconstructed inverse kinematics (mean correlation 0.987), but not recorded gyroscope speed (−0.076). On a separate 25-person, two-session walking dataset, models developed using 13 participants were evaluated on 12 unseen participants. A calibrated thigh–shank hybrid achieved 4.645° mean participant root-mean-square error (95% bootstrap interval 3.84–5.78°), versus 6.37° for shank-only boosting. Its advantage over calibrated dual-sensor boosting was uncertain. A 73-parameter dual-sensor affine comparator achieved 6.03°. These findings support a reference-audited, dual-sensor redesign rather than a retrospective correction of the original recordings.

## Introduction

Knee flexion is an interpretable movement measure for studying gait and rehabilitation, but it is not itself a diagnosis, ligament force measurement or clinical outcome. Wearable inertial measurement units (IMUs) offer continuous data beyond laboratory motion capture. Their reliability rests on two separate conditions: reference recordings must be physically consistent with the measured motion, and sensor placement must capture enough information for the intended joint measurement. Optimizing prediction error before investigating either condition can produce misleading conclusions about the sensing architecture.

A common knee-angle strategy uses orientations of the thigh and shank. Magnetometer-free inertial kinematics, functional sensor alignment and dual-sensor estimation already have substantial precedents [1–3]. In particular, the original analysis of a six-minute-walking dataset reported low knee-flexion errors with a more complete inertial system [1], while recent two-sensor functional calibration work reported optical agreement across daily movements [3]. A two-IMU configuration or complementary filter is therefore not by itself a new biotechnology. We asked a narrower question: when a single-shank benchmark produces unexpectedly poor agreement, what can an independent audit establish, and what accuracy and computational trade-off follow from a reproducible, calibratable redesign?

We first interrogated the original lower-leg IMU and motion-capture dataset [4] at the raw-file level rather than attributing its error to an assumed clock lag. We then used a second, independently collected test–retest dataset with optical anatomical segment orientations and both thigh and shank sensors [2]. We compared like-for-like causal regression, a complementary filter, and a hybrid residual estimator. We report unsuccessful alternatives, participant-level heterogeneity and an affine implementation check alongside the best observed accuracy.

## Results

### The original reference discrepancy persists after raw-file verification

The original 10-person dataset supplied 444 right-foot gait cycles spanning locomotion conditions. Its single-shank estimator errors were provisional because the published inertial and reconstructed tibial speed traces did not align consistently. A prior 90-cycle timing reanalysis found that training-only shift correction did not improve held-out knee-flexion RMSE (22.96° versus 22.99°); reference-assisted calibration improved the corresponding matched-support mean from 22.53° to 21.55°, with uncertainty spanning no improvement. These results motivated an independent audit rather than another target-conditioned lag search.

All 90 segmented inverse-kinematics (IK) tables were matched uniquely to their original trial files by timestamps and selected coordinate values. In all 90 trials, the overlapping left- and right-foot inertial windows agreed exactly across all six channels: 115,620 overlapping native sample rows. This rules against a simple relative segmentation mismatch between the two published gait-cycle windows; it does not establish the absolute motion-capture-to-IMU time origin.

We independently reconstructed shank rotations from five optical markers in 88 trials (two lacked corresponding filtered marker files). The participant-average correlation between optical marker angular speed and the OpenSim IK-derived tibial angular speed was 0.9875. In contrast, mean correlations between optical-marker speed and recorded gyro speed, and between IK-derived speed and recorded gyro speed, were −0.0757 and −0.0681, respectively (Fig. 1a). Rotation-invariant speed comparisons are unaffected by a fixed sensor-to-segment rotation. Consequently, orientation correction alone cannot explain this discrepancy. The underlying cause remains unresolved; sensor/reference clock alignment, recorded signal identity and acquisition processing warrant investigation. We did not alter original labels or claim a repaired source clock.

### Independent optical-reference test separates the architecture from the original discrepancy

We acquired the TUK six-minute-walking archive [2], which contains matched lower-body IMUs and optical segment orientations. Across 25 healthy participants and two sessions each, we analyzed 1,124,952 inertial interval samples. There were no recording exclusions. After a ten-second functional calibration, 0.4-s additional history and twofold evaluation subsampling, 546,890 indexed samples remained; 262,246 were from the 12 held-out participants. The raw gyro and optical marker-cluster angular-speed correlations averaged 0.946 for the right thigh and 0.948 for the right shank across the recordings (Fig. 1b). These are substantially more physically consistent paired signals than the original dataset. They do not establish independent clock ground truth or an injury endpoint.

The models used the same reference samples, a fixed participant split, and development-only training or gain selection. The main reference was the signed sagittal projection of the shank proximal axis into the thigh sagittal plane from optical segment orientations. This is an operational knee-flexion measure, not a complete three-dimensional joint-coordinate-system validation.

### Adding the thigh sensor improves held-out knee-angle accuracy

For matched raw-history ridge models, mean participant RMSE declined from 11.82° with only the shank to 7.66° with both thigh and shank (paired reduction 4.16°, descriptive 95% participant-bootstrap interval 3.59–4.74°). Raw-history boosting decreased error from 6.37° to 5.54° (paired reduction 0.83°, interval 0.58–1.06°). After static-gravity and functional-axis calibration, the corresponding dual-sensor ridge and boosting models reached 6.03° and 5.14°. Calibrated shank-only boosting produced 6.11°. Adding the thigh signal thus yielded gains even when model family and evaluation support were held constant (Fig. 2).

The gain-selected, magnetometer-free fixed-gain complementary estimator produced 7.11°, whereas the norm-adaptive variant yielded 7.65°. The adaptive filter did not outperform fixed gain (paired fixed-minus-adaptive reduction −0.54°, interval −1.23 to 0.08°). A separate comparator using optical-derived mounting transformations achieved 6.38° with fixed gain; it is a calibration-assisted diagnostic, not an independent deployable estimate.

We evaluated a hybrid that corrects the adaptive fusion estimate using a small residual gradient-boosting model trained on both calibrated histories. Its participant-average RMSE was 4.645° (95% interval 3.84–5.78°), compared with 6.37° for raw shank-only boosting (paired reduction 1.73°, 0.80–2.72°; 9 of 12 people improved) and 6.11° for calibrated shank-only boosting (reduction 1.47°, 0.64–2.27°; 10 of 12 improved). The improvement over calibrated dual-sensor boosting was 0.49° (−0.14 to 1.17°), which does not establish a reliable incremental benefit of hybridization. No model was refit or selected using held-out outcomes.

### Accuracy varies across individuals and sessions

The hybrid yielded individual held-out RMSEs from 3.05° to 9.92°. A prespecified example from the first held-out participant illustrates the measured angle and both estimates (Fig. 3a). Paired participant outcomes (Fig. 3b) prevent the large number of time samples from obscuring the small independent sample size. Mean session-specific hybrid RMSE was 4.46° in test and 4.71° in retest; these are descriptive averages, not a formal repeatability coefficient. The considerable errors in one participant and some recordings (Fig. 4) demonstrate why a mean below 5° cannot be treated as a guarantee for clinical monitoring.

### A compact alternative trades accuracy for model size

The calibrated dual-sensor ridge comparator, at 6.03° held-out participant-average RMSE (5.49–6.61°), takes 72 conditioned features and 73 fitted scalar parameters. Folding the normalization into the weights gives 292 bytes of float32 coefficients, excluding code, calibration, buffer, stack and sensor infrastructure. A portable C affine kernel was compiled on the host and evaluated on 4,096 held-out conditioned inputs: its maximum numerical discrepancy from the Python model was 0.000027° (not physiological error). This verifies arithmetic only. Neither the hybrid model nor the acquisition-to-output system was deployed on a physical wearable board in this study.

## Discussion

This study separates an unexplained original reference discrepancy from performance attainable using a different, physically more consistent dataset and additional sensor information. The absence of improvement from training-only timing correction, exact overlapping IMU samples and strong optical-to-IK agreement narrow the original failure modes. They do not identify an absolute synchronization fault. The alternative architecture is supported by independent optical measurements rather than by adjusting original test labels or substituting a model-generated target.

The strongest comparative evidence is the addition of a thigh sensor, with positive participant-paired improvements across the prespecified ridge and boosting comparisons. The hybrid residual estimator provided a further lower point estimate, but the interval for its comparison with conventional calibrated dual-sensor boosting included zero. Thus, the study supports a dual-sensor design and compact embedded alternative; it does not establish that the more complex hybrid is superior to conventional dual-sensor methods. The 4.645° result applies specifically to healthy, controlled six-minute walking in the external cohort. It is not a correction of the 22–23° original benchmark, and the cohorts' endpoints, sensor placements and tasks differ.

Earlier work already reported low inertial knee-flexion errors in the source TUK experiment using a more complete system [1] and functional alignment of two sensors for several movements [3]. The present results cannot be ranked against those published estimates without a common target definition, calibration procedure and evaluation support. The scientific contribution here is an auditable failure diagnosis and matched-capacity architecture comparison, not the invention of dual-sensor knee estimation, a new general observability theorem or an advance over all published methods.

The clinically relevant next experiment is a prospective synchronized fixture and independent human validation of a specified wearable placement, followed by a clinically relevant activity or patient cohort. A physical board must also be used to assess end-to-end latency, power and fault behavior. The study did not measure ACL loading, predict injury, provide treatment recommendations, or establish rehabilitation efficacy. Independent orthopedic review and prospective validation are prerequisites for clinical claims. A Nature Biotechnology submission would additionally require a clearly demonstrated novel biotechnology capability beyond this engineering and secondary-data investigation.

## Methods

### Original source reconstruction

We used the 90 previously frozen right-foot, level-walking cycles from the original 10-person source [4]. Each cycle's times, knee coordinate, hip flexion and pelvis translation were matched to raw MOT tables within numeric rounding (time tolerance 10⁻⁷ s, coordinate tolerance 10⁻⁶). Overlapping left/right sensor records were compared at native 2,000-Hz sample indices implied by the source reference timestamps. Raw right-shank marker positions (shank upper, front and rear; medial and lateral ankle) were matched to the same trial and timestamp. For each optical sample, a rigid least-squares rotation mapped the initial centered marker cluster to the current centered cluster. SO(3) centered increments at 100 Hz produced marker-derived angular speed. Independently, the supplied OpenSim model was set to source IK coordinates and the right-tibia rotation differentiated. Gyroscopes were resampled to 100 Hz using the previous polyphase procedure; norms were converted from degree/s to rad/s, and two extra edge samples excluded. The correlations used fixed nominal support, not per-trial target alignment. Two missing filtered TRC files were counted.

### Independent source, reference, and evaluation split

The CC BY 4.0 TUK archive [2] was retrieved and verified against its published MD5 and a local SHA-256. It contains 25 source participants with two recordings each, 60-Hz synchronized inertial and optical measurements, published gyroscope biases, and optical anatomical segment poses. Raw IMU arrays were indexed using the HDF5 sensor-ID order; optical pose arrays used skeleton order. Scalar-first orientation quaternions encode global segment rotations. The proximal shank y direction in the thigh frame was calculated from the relative rotation, and the projected angle was atan2(Rₓᵧ, Rᵧᵧ). The inertial interval at index i was assigned to the optical endpoint pose i+1, consistent with N inertial intervals and N+1 optical poses. This is an explicit indexing convention, not a measured sub-sample synchronization claim.

Before fitting, an initially strict timestamp check identified eight zero or near-zero intervals in five recordings. Only those intervals were replaced with nominal 1/60 s for integration; indexed pose pairings were retained. No angle-dependent shifts were applied. All 50 recordings were retained. In each session, the first 15 samples were used for the static gravity direction and first 600 samples for calibration. The evaluation started at sample 624, then used every second sample. Participants were sorted numerically and alternately allocated to development (13) and held-out (12); both sessions of each individual remained in the same group.

### Calibration, regression and residual fusion

The published pretrial static gyro bias was subtracted. A segment-local proximal axis was defined by the normalized median early accelerometer vector. The dominant functional rotation axis was computed by principal-component analysis of the initial gyroscope vectors projected perpendicular to that gravity axis, fixing sign to nominal sensor +z. The cross product formed a right-handed coordinate frame. This procedure requires a neutral pose, a brief functional movement and sensor mounting consistent with the sign convention. It used no optical angles. Optical-derived mounting rotations were used only in separately labeled oracle-mount comparators.

All supervised models used six causal lags at 0, 3, 6, 12, 18 and 24 samples (up to 0.4 s), six acceleration/gyro channels per sensor, with the same per-session training cap of 2,500 uniformly indexed samples. Ridge used standardized features and alpha 10. Gradient boosting used 120 iterations, at most 15 leaves, minimum 40 samples per leaf, L2 regularization 10, and learning rate 0.1. Both were fixed-capacity comparisons. The training-only mean served as a low-information baseline.

For fusion, each segment pitch was propagated using the calibrated lateral gyroscope and corrected toward its acceleration-derived tilt. The accelerometer correction gain depended on elapsed time and, for adaptive fusion, an exponential reliability weight based on acceleration norm deviation from gravity. We evaluated a finite development-only grid of six time constants (0.08–4 s) and three norm-reliability settings, and selected fixed (1 s) and adaptive (0.5 s, reliability scale 0.35) gains separately. The hybrid added a development-trained boosting residual to the adaptive dual-segment angle estimate, using both calibrated histories and the fused relative pitch as inputs. All evaluation models were fixed before held-out comparison; the protocol and schema amendment are published with the code.

### Statistical and implementation analysis

We pooled the two session squared-error sums within each individual, took their square root, and averaged individual RMSEs. Descriptive 95% intervals used 10,000 participant bootstrap resamples; paired contrasts resampled per-person differences. Multiple comparisons are exploratory and intervals are not multiplicity-adjusted. Session-specific means and individual errors are additionally reported. No clinical performance threshold was selected after seeing these data.

For the calibrated dual-sensor ridge comparator we re-fit the same development-only normalized ridge, verified its identical held-out RMSE, folded standardization into the coefficients, and compiled the C affine map with host GCC. We compared 4,096 uniformly selected held-out feature vectors to the floating-point Python prediction. No accelerator/MCU measurements were inferred from host arithmetic.

## Data and code availability

Original data: Dimitrov et al. (Figshare DOI 10.6084/m9.figshare.22227337.v2) [4]; TUK six-minute-walking data (Zenodo DOI 10.5281/zenodo.10253111) [2]. Source checksums, protocol, analysis scripts, complete participant/session metrics and derived figures are available in the project repository: https://github.com/aryaaupa/wearable-knee-embedded-research. The original archives and raw participant recordings are not redistributed. No new patients were recruited. Source data secondary-use and ethical review requirements must be confirmed by the authors before submission.

## Author information and declarations

Arya Upadhyay, University of Texas at Austin, is the confirmed author at this stage. Other authors, corresponding author and contributions remain to be confirmed. Funding and competing interests were reported as not applicable by Arya; final declarations must be independently confirmed. The work has not received independent orthopedic review. AI-assisted code, analysis and drafting were used; human authors must verify and approve the analysis, language, citations and final disclosure. No AI system is an author. No journal submission has been made.

## References

1. Teufl, W., Miezal, M., Taetz, B., Fröhlich, M. & Bleser, G. Validity, test-retest reliability and long-term stability of magnetometer-free inertial sensor based 3D joint kinematics. *Sensors* **18**, 1980 (2018). https://doi.org/10.3390/s18071980
2. Teufl, W., Miezal, M., Taetz, B., Lorenz, M. & Bleser-Taetz, G. TUK-6-minute-walking dataset. *Zenodo* (2023). https://doi.org/10.5281/zenodo.10253111
3. Song, K. & Baxter, J. R. A simple minimum-setup pipeline for using leg-worn inertial sensors to track knee flexion: validation on 10 movements. *Sensors* **26**, 3704 (2026). https://doi.org/10.3390/s26123704
4. Dimitrov, H., Bull, A. M. J. & Farina, D. High-density EMG, IMU, kinetic, and kinematic open-source data for comprehensive locomotion activities. *Scientific Data* **10**, 789 (2023). https://doi.org/10.1038/s41597-023-02679-x

## Figures

**Fig. 1. Reference integrity audit.** a, All ten original participants, means over available matched trials. In 88 marker–IK–IMU pairs, independent optical shank rotations and IK agree closely; gyro angular speed does not. b, Independent TUK optical cluster and gyro angular-speed correlations, per participant (two sessions averaged); horizontal segments denote means. The two cohorts have different instrumentation.

![](figures/reference_audit.png)

**Fig. 2. Participant-held-out architecture and model comparison.** Mean RMSE in degrees across 12 unseen people, with 95% descriptive participant-bootstrap intervals. Each person contributes both sessions. All candidates use identical target support; calibration uses inertial data only. Oracle-mount and mean comparators are in Supplementary Table 1.

![](figures/heldout_models.png)

**Fig. 3. Waveform and paired errors.** a, First ten evaluation seconds from prespecified held-out P02 test session. b, Individual pooled-session RMSEs for raw shank-only boosting and hybrid residual estimates. The consecutive samples and repeated sessions are not independent participants.

![](figures/trace_and_pairs.png)

**Fig. 4. Test and retest performance.** Each point represents one held-out participant; errors are computed separately for the two sessions. Dashed line indicates identity. Participants with errors exceeding 8° in either session are labeled. These are descriptive repeat-session comparisons.

![](figures/test_retest.png)
