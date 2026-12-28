---
title: "Supplementary Information — Reference integrity and sensor architecture govern wearable knee-flexion inference"
author: "Arya Upadhyay — University of Texas at Austin"
---

## Supplementary Table 1. All evaluated methods

Mean participant RMSE (degrees), pooled within person across two sessions; descriptive 95% participant bootstrap. All methods retained; no test-set hyperparameter selection. Optical-mount comparators rely on source optical mounting calibration and are distinct from IMU-only models.

| Model | Mean RMSE (°) | 95% interval (°) |
|---|---:|---:|
| mean | 17.61 | 16.40–18.96 |
| physics fixed | 7.11 | 5.75–8.79 |
| physics adaptive | 7.65 | 6.36–9.14 |
| oracle mount fixed | 6.38 | 5.69–7.13 |
| oracle mount adaptive | 7.19 | 6.13–8.42 |
| raw shank ridge | 11.82 | 11.12–12.62 |
| raw shank boosting | 6.37 | 5.48–7.42 |
| raw dual ridge | 7.66 | 7.12–8.24 |
| raw dual boosting | 5.54 | 4.75–6.51 |
| canonical shank ridge | 9.86 | 9.21–10.56 |
| canonical shank boosting | 6.11 | 5.30–7.03 |
| canonical dual ridge | 6.03 | 5.49–6.61 |
| canonical dual boosting | 5.14 | 4.32–6.13 |
| hybrid residual | 4.645 | 3.84–5.78 |

## Supplementary Table 2. Paired improvements

Positive differences favor the dual sensor or hybrid model. Exploratory 95% participant-bootstrap intervals, not multiplicity-adjusted.

| Contrast | Paired reduction (°) | 95% interval (°) |
|---|---:|---:|
| raw ridge shank minus dual | 4.16 | 3.59–4.74 |
| raw boosting shank minus dual | 0.83 | 0.58–1.06 |
| canonical ridge shank minus dual | 3.83 | 3.28–4.36 |
| canonical boosting shank minus dual | 0.97 | 0.65–1.25 |
| fixed minus adaptive | -0.54 | -1.23–0.08 |
| raw shank boosting minus hybrid | 1.73 | 0.80–2.72 |
| canonical shank boosting minus hybrid | 1.47 | 0.64–2.27 |
| canonical dual boosting minus hybrid | 0.49 | -0.14–1.17 |
| physics fixed minus hybrid | 2.47 | 1.59–3.33 |
| physics adaptive minus hybrid | 3.01 | 2.21–3.80 |

## Supplementary Table 3. Held-out individual RMSE

| Person | Shank boosting | Dual calibrated ridge | Dual calibrated boosting | Hybrid residual |
|---|---:|---:|---:|---:|
| P02 | 5.97 | 7.20 | 5.11 | 4.04 |
| P04 | 10.81 | 7.68 | 8.23 | 5.06 |
| P06 | 6.70 | 5.88 | 5.32 | 4.13 |
| P08 | 6.55 | 7.07 | 5.37 | 3.85 |
| P12 | 4.20 | 5.22 | 4.07 | 4.87 |
| P14 | 4.79 | 5.11 | 5.00 | 4.91 |
| P16 | 9.04 | 7.60 | 8.83 | 9.92 |
| P18 | 6.02 | 5.18 | 3.71 | 3.49 |
| P20 | 5.13 | 5.62 | 4.17 | 3.42 |
| P22 | 5.25 | 4.91 | 3.71 | 3.05 |
| P24 | 6.47 | 5.19 | 4.22 | 5.42 |
| P26 | 5.51 | 5.73 | 3.93 | 3.57 |

## Data integrity and reproduction

Source archive MD5: `f086c39d38bce8bd165b7c19cd7f9e95`

Source archive SHA-256: `5ad7f54d286a5ddd2bc875454b9959a15e9affa027a0acb30763b06704722919`

Eight timestamp increments repaired at nominal 1/60 s, across five sessions. The first attempt stopped before fitting; no test errors were used for the repair. Full interval counts, development gain grid, per-person/session metrics, raw-source audit, and C arithmetic receipt are retained as machine-readable files. Other public source files were not redistributed.

Use the repository analysis scripts with Python, NumPy, SciPy, pandas, scikit-learn, h5py, OpenSim 4.6, matplotlib and GCC. See the protocol and reproduction README.

## Limits

The original source discrepancy was not solved. Neither an externally calibrated optical mount nor a separate dataset is an independently measured correction of that original dataset. The hybrid comparison versus dual calibrated boosting is inconclusive. No physical wearable timing/power test, clinical injury prediction or prospective validation was performed.
