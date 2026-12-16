# Failure and falsification log

- Prior manuscript/checkpoint archive remains absent; no fabricated recovery or copied results.
- Zenodo 11522050 documented API, page and file paths returned HTTP 403. Switched to legally available data, without bypass.
- Primary processed references used MATLAB MCOS tables unreadable by standard loadmat. Implemented a strict schema-specific decoder; first raw target checks passed for all ten participants.
- Raw-file diagnostics initially failed for P02 due uppercase `_IK`/`_ID`. Fixed discovery case only; numerical outcomes unchanged.
- OpenSim SWIG inverse-transform multiplication raised TypeError; replaced it with explicit frame rotation/translation calculation. Forward model then executed.
- Physical diagnostic initially found two P03 models (normal vs sidestep); selected the task-appropriate normal model. No outcome-based model selection.
- Primary benchmark gave only modest gains and large errors. All folds/grid values retained. These errors are provisional because physical consistency remains unresolved.
- Fixed-cycle zero-lag gyro/reference correlations ranged −0.270 to 0.405. Independent marker comparisons were inspected where files existed. No automatic test-derived offset correction or causal diagnosis was made.
- Independent positive-control initial schema used head_imu, absent under that name in many files. Changed to common top_imu independent of correlation; final 491/499 pairs, all 25 participants, eight unequal-length exclusions, no residual-based exclusions.
- Bone optical derivatives contain isolated extreme spikes; retained all test trials. No misleading interpretation as ordinary gyro noise or proof that richer excitation improves outcomes.
- Participant split-conformal yielded ±74.65° flexion intervals and one incomplete all-point test coverage despite 99.45% pointwise coverage. Four calibration people cannot deliver finite 90/95% intervals under the same rule. No window-count workaround.
- Most rates yielded similar errors; no minimum clinically reliable sensor design or energy advantage established.
- No physical MCU, latency, power, full pipeline RAM or energy measurements. No fabricated hardware results.
- NBT-specific CSL filename returned 404; retrieved the standard Nature CSL as an independent formatting aid. Missing tabulate dependency fixed/pinned. Neither is official editorial approval.
- Scientific novelty, meaningful clinical/orthopedic capability and submission-readiness gates remain unmet. No journal submission or editor contact.
