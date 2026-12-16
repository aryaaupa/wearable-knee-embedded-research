# Executed statistical analysis report

All errors below are conditional on published pairings and **provisional**. The physical consistency concern prevents a physiological or clinical interpretation. RMSE is summarized per participant; 95% intervals are descriptive percentile bootstrap intervals over ten participants, 10,000 draws, seed 20261216. They are not multiplicity-adjusted confirmatory tests.

| experiment    | method   | target           |    mean |   ci_low |   ci_high |   n |
|:--------------|:---------|:-----------------|--------:|---------:|----------:|----:|
| primary       | boosting | flexion_deg      | 24.018  |  22.4995 |   25.3787 |  10 |
| primary       | boosting | net_torque_Nm_kg |  0.3726 |   0.3454 |    0.4022 |  10 |
| primary       | mean     | flexion_deg      | 26.7258 |  25.1798 |   28.392  |  10 |
| primary       | mean     | net_torque_Nm_kg |  0.3889 |   0.3577 |    0.4227 |  10 |
| primary       | ridge    | flexion_deg      | 24.7804 |  23.6263 |   25.8453 |  10 |
| primary       | ridge    | net_torque_Nm_kg |  0.3877 |   0.3588 |    0.42   |  10 |
| rotation15deg | boosting | flexion_deg      | 24.1363 |  22.6359 |   25.4795 |  10 |
| rotation15deg | boosting | net_torque_Nm_kg |  0.3849 |   0.3549 |    0.4178 |  10 |
| rotation15deg | ridge    | flexion_deg      | 24.9322 |  23.8283 |   25.9949 |  10 |
| rotation15deg | ridge    | net_torque_Nm_kg |  0.393  |   0.3604 |    0.4295 |  10 |
| unseen_stairs | boosting | flexion_deg      | 33.4669 |  31.3058 |   35.9614 |  10 |
| unseen_stairs | boosting | net_torque_Nm_kg |  0.5294 |   0.4832 |    0.5813 |  10 |
| unseen_stairs | ridge    | flexion_deg      | 33.1908 |  30.8595 |   35.5567 |  10 |
| unseen_stairs | ridge    | net_torque_Nm_kg |  0.5268 |   0.4824 |    0.5759 |  10 |

Paired primary differences (boosting minus ridge):

| contrast             | target           |    mean |   ci_low |   ci_high | unit        |   n |
|:---------------------|:-----------------|--------:|---------:|----------:|:------------|----:|
| boosting_minus_ridge | flexion_deg      | -0.7624 |  -1.3201 |   -0.2269 | participant |  10 |
| boosting_minus_ridge | net_torque_Nm_kg | -0.0152 |  -0.0249 |   -0.0039 | participant |  10 |

Uncertainty illustration: four participant maxima, separate nominal 80% targets, one held-out participant. Half-widths 74.65 degrees and 1.356 N m/kg are broad. There is no finite 90/95% threshold from four scores by the stated rule. Test coverage is not a population calibration study. The external dataset validates a different diagnostic, not the knee estimator.
