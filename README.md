# Calibration-aware wearable inference on constrained microcontrollers

[![Verify embedded core](https://github.com/aryaaupa/wearable-knee-embedded-research/actions/workflows/verify.yml/badge.svg)](https://github.com/aryaaupa/wearable-knee-embedded-research/actions/workflows/verify.yml)

Research software for developing an embedded-systems paper on sparse wearable knee assessment. Intended targets are the MSPM0G3507 (Cortex-M0+) and an explicitly identified Cortex-M4 device. **This is work in progress, not a validated ACL-monitoring system or a submission-ready paper.**

## Current status

The requested journal is now **Nature Biotechnology**. The [journal-specific assessment](submission/nature_biotechnology/READINESS_ASSESSMENT.md), [PDF assessment](submission/nature_biotechnology/ASSESSMENT_REPORT.pdf) and [verified checklist](submission/nature_biotechnology/SUBMISSION_CHECKLIST.md) record the current requirements and scientific blockers. **This is not a submission-ready manuscript.** A new biotechnology-relevant capability and independent biomechanical validation have not been demonstrated; the attached research protocol does not restore the missing original manuscript. No submission or editor contact has been made.

The available embedded extension is uploaded to this public repository with the user's explicit approval. GitHub-hosted CI verifies the host tests and Cortex-M0+/M4 cross-compilation; this badge indicates software checks, not scientific or clinical validation.

The previous feasibility archive is absent from this new cloud workspace. See [ARCHIVE_RECOVERY.md](ARCHIVE_RECOVERY.md). Its PDFs, bibliography and prior results are **not yet restored or uploaded**. The importer will preserve them under `research_checkpoint/` once the exact ZIP is available.

New work in this repository adds a small freestanding integer firmware core, deterministic host tests, target-compilation/resource inspection scripts, CI and an embedded-paper evidence protocol. Its input is **already estimated, unwrapped segment tilt**, not raw accelerometer/gyroscope samples. The cost and error of obtaining that tilt must be included before making end-to-end wearable claims.

## What would make this a strong embedded-systems paper

The contribution must demonstrate a useful sensing/computation decision under a real MCU resource budget. A candidate question is whether calibration-aware abstention and sample budgeting give better error–coverage–resource trade-offs than fixed-rate/fixed-budget baselines. That advantage is **a hypothesis**, not an established new result. See [the paper protocol](docs/EMBEDDED_PAPER_PROTOCOL.md) for competitors, controls, falsification and stopping criteria.

Evidence levels are kept separate: host correctness, target compiler outputs, emulation, analytical models and physical board measurements. Compiler resource estimates alone do not establish energy or latency. Device measurements and independent biomechanical references remain missing.

## Build and verify

```bash
make test
python experiments/compile_targets.py --toolchain /path/to/arm-gnu-toolchain
```

Host tests require GCC, Make and Python 3.12. Target inspection uses xPack ARM GNU Toolchain 14.2.1-1.1 (GCC 14.2.1); its exact source/checksum are in configs/toolchain_source.json. Target builds produce Cortex-M0+ and Cortex-M4 freestanding ELF images, disassembly, size and stack-usage reports. They are compiler artifacts, not hardware measurements or a board-ready sensor acquisition application. Executed results are in [reports/TARGET_COMPILATION.md](reports/TARGET_COMPILATION.md).

```bash
python experiments/import_checkpoint.py /path/to/research_project_checkpoint.zip
```

The importer restores the exact previous checkpoint only if its recorded SHA256 matches. Do not replace missing original artifacts with invented files or repeat prior numerical claims without restoring and checking their evidence.

## Research boundaries

The code conditions uncertainty on supplied sensor-error/calibration variances. It cannot detect an incorrect calibration distribution from signals alone, estimate ACL force, or issue return-to-sport clearance. Anatomical modelling and clinical validity are separate requirements. No human co-author roles, conflicts or ethics determinations are invented. Third-party data/toolchains retain their licences; no broad licence is assigned on behalf of unconfirmed human authors.
