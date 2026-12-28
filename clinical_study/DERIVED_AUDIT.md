# Derived-artifact consistency audit (2026-12-28)

This post-hoc audit starts from the existing saved predictions and diagnostic
tables, not the original sensor files; it cannot establish the absence of
training/test leakage from unobserved raw inputs. All primary results remain
provisional due to the unresolved physical pairing discrepancy. No model was
refitted or selected.

Run `make audit-derived` with the pinned research dependencies. The audit
checks source SHA256s against the new [receipt](results/derived_audit.json),
rejects duplicate/missing prediction keys, requires methods to share exactly
the same reference, cross-checks 444 cycle IDs/participants/tasks and the
50 Hz crop against the inventory, and independently reproduces RMSE, MAE, R²
and sample counts for 60 participant/model/target rows. It audits 152,358
prediction rows, representing 25,393 unique participant/cycle/time tuples.
Intentional duplicate, missing, changed-reference, metric and diagnostic
corruption tests verify the checks fail rather than silently passing.

## Descriptive paired baseline audit

Equal-weight participant mean RMSE, difference = model minus mean, and
delete-one-participant sensitivity of the **paired difference**. Negative
differences favor the fitted model. Values rounded here; receipt retains full
precision and all participant differences.

| Target | Model | Mean baseline | Model RMSE | Difference | Participants improved | Delete-one range |
|---|---|---:|---:|---:|---:|---:|
| Flexion (deg) | Ridge | 26.726 | 24.780 | −1.945 | 7/10 | −2.318 to −1.323 |
| Flexion (deg) | Boosting | 26.726 | 24.018 | −2.708 | 8/10 | −3.233 to −2.061 |
| Net torque (N m/kg) | Ridge | 0.38894 | 0.38772 | −0.00123 | 5/10 | −0.00347 to +0.00157 |
| Net torque (N m/kg) | Boosting | 0.38894 | 0.37257 | −0.01638 | 7/10 | −0.02275 to −0.01199 |

The exported ridge's saved net-torque result is nearly indistinguishable
from the constant baseline descriptively, and the paired mean advantage
changes sign when one participant is removed. This is not a new significance
test or a confidence interval. Overlapping training folds and only ten
participants require caution; repeated time samples are not independent
replicates. These values **do not establish real biomechanical accuracy**.

## Reference validity check

Recomputing Pearson correlations from the saved ten primary traces gives a
mean zero-lag norm correlation of **0.08536** (range −0.27011 to 0.40543).
Aggregating the saved independent-control trial correlations across
25 participants and 491 trials reproduces the average participant correlation
**0.90491**. This is an internal arithmetic/aggregation check, not a new raw
marker reconstruction, direct comparison between protocols, lag estimate, or
identification of the source of the discrepancy. No test-derived correction
was applied. The difference reinforces the need for physical pairing
verification before interpreting estimator accuracy.
