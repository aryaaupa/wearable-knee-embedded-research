# Statistical analysis plan and deviations

The detailed plan is `clinical_study/PROTOCOL.md`, written after source-schema/units inspection and before estimator fitting/test-error inspection. This was not external preregistration. No statistical test used time windows as independent people.

- Primary evaluation: ten outer leave-one-participant-out folds; three-fold participant-grouped inner ridge tuning. Boosting settings fixed. Training cap applied per participant, no subject/event/task labels as inputs.
- Two outcomes: model-derived flexion degrees and flexion-positive net sagittal generalized torque N m/kg. Net torque is not ACL force or a knee abduction moment.
- Primary comparison: participant RMSE, boosting minus ridge; all methods/folds reported. 10,000 paired participant-bootstrap resamples, seed 20261216. Intervals descriptive/unadjusted; no confirmatory multiplicity-adjusted significance claim.
- Secondary nine-design rate/channel grid, unseen-person/stair test and fixed sensor-frame rotation. No test-selected design presented as validated optimum.
- Uncertainty: five training people, four calibration people and one illustrative test person. Calibration maximum residual per participant; nominal 80% separate-target simultaneous intervals. Four scores do not permit a finite 90/95% threshold by that rule. Pointwise and all-point coverage reported separately.
- Cadaver: one specimen, three fixed calibration trials, same 50 remaining trial tests. Trials are not anatomical population replicates.
- Added after primary results: model-capability audit, physical pairing checks, independent 25-person marker/gyro positive control, reference-spike diagnostic. Eight unequal-length control pairs excluded; no exclusion based on errors/correlation. These analyses are explicitly exploratory and do not retrofit the primary protocol.

Critical interpretation change: the primary pairing's physical-consistency concern prevents treating empirical errors as sensor-information or clinical limits. CIs describe the executed conditional benchmark, not validated physiological accuracy. Additional clinical external validation, anatomical sensitivity and clinical error thresholds are absent. Full text/expert appraisal of orthopedic evidence remains required.
