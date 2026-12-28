# Wearable knee biomechanics and embedded research

[![Verify embedded core](https://github.com/aryaaupa/wearable-knee-embedded-research/actions/workflows/verify.yml/badge.svg)](https://github.com/aryaaupa/wearable-knee-embedded-research/actions/workflows/verify.yml)

An executed public-data investigation of sparse knee sensing, reference validity and constrained embedded inference. Requested journal: **Nature Biotechnology**. **Current status: a research working draft; scientific and human-review prerequisites remain before submission.** No new participants, clinical trial, patient treatment, journal submission or editor contact occurred.

## Latest: independent optical-reference accuracy revision (28 December 2026)

[New manuscript PDF](clinical_study/accuracy_revision/manuscript.pdf) · [Word](clinical_study/accuracy_revision/manuscript.docx) · [Supplement](clinical_study/accuracy_revision/supplementary.pdf) · [Reproduction and results](clinical_study/accuracy_revision/README.md). A new independent 25-person, two-session walking dataset supports a dual-IMU redesign: hybrid participant-average RMSE 4.645° in 12 held-out people, versus 6.37° for raw shank-only boosting. The original reference discrepancy remains unresolved. This is a separate benchmark, not a corrected original result or a validated clinical device.

## Nature Biotechnology Article revision (28 December 2026)

Start with the [new manuscript source](clinical_study/nbt_revision/manuscript.md), [supplement](clinical_study/nbt_revision/supplementary.md), [reproduction instructions](clinical_study/nbt_revision/README.md) and [submission gates](clinical_study/nbt_revision/SUBMISSION_GATE.md). An independent 25-person, 491-trial reference-pair stress test adds 5,401 controlled perturbation/wrong-trial cases. In 12 held-out participants the gate accepted 67.8% of clean shifted pairs and 0.83% of wrong-trial pairs; a simple peak-only threshold gave identical decisions. This is a negative novelty result; not physical synchronization or clinical validation. See the original manuscript and evidence below as a preserved checkpoint.

## Original manuscript and research package

- [Manuscript PDF](clinical_study/manuscript/main.pdf) · [Editable Word](clinical_study/manuscript/main.docx) · [LaTeX](clinical_study/manuscript/main.tex)
- [Supplement PDF](clinical_study/manuscript/supplementary.pdf) · [Supplement Word](clinical_study/manuscript/supplementary.docx) · [Verified BibTeX](clinical_study/manuscript/references.bib)
- [Eight reproducible figures](clinical_study/figures) · [All numerical results](clinical_study/results) · [Run instructions](clinical_study/README.md)
- [Clinical evidence review](clinical_study/CLINICAL_EVIDENCE_REVIEW.md) · [Protocol](clinical_study/PROTOCOL.md) · [Novelty assessment](NOVELTY_ASSESSMENT.md)
- [Orthopedic co-author work](ORTHOPEDIC_REVIEW.md) · [Critical prerequisites](HUMAN_REVIEW_REQUIRED.md) · [Internal review](clinical_study/INTERNAL_PEER_REVIEW.md) · [Journal strategy](clinical_study/JOURNAL_STRATEGY.md)

## What was actually executed

Three legally public datasets were downloaded and checksum-verified. The primary benchmark used 10 healthy adults and 444 right-foot cycles, with participant-held-out evaluation, nested ridge tuning, conventional boosting, a complete rate/channel grid and participant-level uncertainty. A separate bone-mounted dataset supplied 53 trials on one cadaveric limb. An independently collected 25-person dataset supplied 491 valid marker/IMU diagnostic trials. Neither dataset provides validated injury outcomes or a new clinical trial here.

The primary benchmark's physical signal/reference consistency is unresolved. Its errors are therefore **provisional**, not evidence that no sparse sensor can estimate knee motion. An actual OpenSim model audit showed one independent knee coordinate and no ligament elements. The restricted mathematical ambiguity example does not establish a new general observability theorem or ACL-loading limit.

A fitted affine C kernel matched Python on 2,000 held-out inputs and compiled for Cortex-M0+ and Cortex-M4. These are host/compiler results, not measured MCU latency, energy, peak wearable RAM or clinical usefulness. Correct arithmetic and small code do not establish the missing orthopedic/biotechnology capability. See [limitations](LIMITATIONS.md) and [failure log](FAILURE_LOG.md).

## New: streaming estimator and evidence audit

The fixed, provisional ridge model now has a [stateful 50 Hz C inference API](clinical_study/embedded/STREAMING.md) with exact lag extraction, timestamp continuity, warm-up and nonfinite-input/output rejection. It was checked locally on 4,086 synthetic predictions against the independent Python batch model (maximum arithmetic discrepancy 0.000191 degrees and 0.000000617 N m/kg). This is **not** physiological accuracy or a complete sensor acquisition pipeline.

The [derived-artifact audit](clinical_study/DERIVED_AUDIT.md) verifies 152,358 saved prediction rows and reproduces all 60 primary metric rows, with participant-paired baseline sensitivity and a separate reference-diagnostic check. It confirms the primary reference concern remains unresolved.

```bash
# With Python 3.12, NumPy/pandas/PyArrow and host GCC installed:
make test-stream
make audit-derived
```

[Next physical experiment](clinical_study/BENCH_VALIDATION_PROTOCOL.md): establish independent sensor/reference synchronization, verify causal preprocessing, measure actual board latency and energy, and only then proceed to independent biomechanics validation. No physical work is represented as completed.

## Timing-check update: original data rerun

[Timing-check code](clinical_study/scripts/timing_check.py) · [Methods, results and poster wording](clinical_study/TIMING_CHECK.md) · [Full receipt](clinical_study/results/timing_report.json).

All 90 level-ground walking cycles were reprocessed from ten checksum-verified participant archives. Candidate timing shifts were more similar within participant and speed (92 vs 145 ms under permutation; fixed-range sensitivity 68 vs 106 ms), but two criteria agreed within 50 ms for only 6/10 participants and some lag estimates reached search bounds. Held-out walking error was unchanged by training-only shift correction (22.96° → 22.99°); separate reference-assisted calibration gave 22.53° → 21.55°, with a descriptive interval spanning no improvement. These are exploratory results, not identification or repair of a physical clock fault.

## Reproduce

```bash
bash clinical_study/reproduce.sh
```

See [dependencies and external tools](clinical_study/README.md). All quantitative figures come from saved computational outputs. Original third-party archives/full texts/toolchains are excluded from Git; verified metadata, attribution and checksums remain. The user explicitly approved this public upload. Unconfirmed authorship, ethics, funding, conflicts and code rights are not silently declared.

## Earlier embedded continuation

The separate [integer firmware core](firmware) consumes already-estimated unwrapped segment tilt, not raw IMUs. Its host tests and compiler evidence remain available:

```bash
make test
python experiments/compile_targets.py --toolchain /path/to/arm-gnu-toolchain
```

The existing CI badge covers those original embedded tests/builds, not clinical validation or the complete data analysis. The [research-artifact workflow](.github/workflows/research-artifacts.yml) separately checks shipped hashes and synthetic C arithmetic, without claiming to rerun public-data analyses or clinical validation. Full local verification outputs are in the research results. The earlier feasibility archive remains missing; [recovery status](ARCHIVE_RECOVERY.md). This newly executed checkpoint does not pretend to recover its files/results.
