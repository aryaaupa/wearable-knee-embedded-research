# Locked exploratory reference stress test (28 December 2026)

Purpose: determine how often a signal-level timing diagnostic detects *known
added index shifts* in an independent real marker/gyro dataset, and whether it
rejects deliberate wrong-trial pairings. This tests a reference-auditing tool,
not a knee estimator, true physical synchronization, or a clinical endpoint.
The original paired recordings have unknown residual alignment error.

Use all 491 original usable trials (25 participants); enforce identical trial
inventory and recompute the original correlation before perturbation. Sort
participant IDs; even-indexed IDs (13) are development, odd-indexed (12) are
held-out. Freeze this split before computing the stress-test results.

For each real paired trial, generate five shifts (-200, -100, 0, 100, 200 ms)
without circular wrap; score the norm and smoothed norm-derivative correlation
over fixed common support on a 10 ms grid at +/-400 ms. Repeat with deterministic
additive vector noise (Gaussian standard deviation 0.15 times original RMS gyro
magnitude per axis, multiplied by a 1.2 gain). Noise and shifts are synthetic
interventions on real data, not new acquisitions. One wrong-pair negative
control per trial: use the next sorted trial of the same participant/day,
wrapping at the last, truncate to shared length and apply no synthetic shift.
This intentionally difficult control can be phase-similar. Do not mix participants
across development/test. Group with only one trial is excluded from wrong-pair
test and counted; it remains in the correct-pair test.

Baseline always returns the signed norm-correlation maximum. Candidate gate
requires norm peak correlation, derivative/norm shift agreement, separation
of the norm peak from alternatives outside +/-50 ms, and no norm or derivative
maximum at the search boundary. Tune finite threshold grid on development
people only, then lock on test. Target development: participant-average
wrong-pair acceptance <=10%; participant-average unsafe accepted correct-pair
fraction (absolute injected-index error >20 ms) <=5% of all correct perturbations.
Among feasible thresholds maximize participant-average correctly accepted
fraction over clean/noisy correct cases, then prefer lower wrong acceptance,
lower unsafe acceptance, stricter thresholds. Reject-all is an explicit
fallback, not a successful diagnostic. No test-set threshold selection.
Report coverage and unsafe accepted fraction separately, conditional accuracy
when defined, wrong-pair acceptance, naive shift recovery, and participant
level rates. Report both clean and noisy correct trials. The index target assumes
the published pairing is nominally aligned, not independently known physical
time; retain and report baseline zero-lag correlation. Multiple perturbations
per person/trial are not independent samples.

This protocol is an exploratory, within-project analysis fixed before running
these new perturbations. It is not an externally registered protocol, a
clinical validation, or a guarantee of future error or false acceptance.
