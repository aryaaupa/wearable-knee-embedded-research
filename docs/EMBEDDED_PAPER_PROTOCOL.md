# Embedded-systems paper protocol — 12 December 2026

## Scientific claim under investigation

Working title: **Calibration-aware embedded inference for sparse wearable knee sensing**.

Candidate engineering question: can a calibration-aware policy select a sample budget and abstain when the available information is insufficient, while improving an explicitly measured error–coverage–resource trade-off over simple fixed-budget baselines on constrained MCUs?

This is not a novelty claim. Conditional Gaussian variance floors, arithmetic means, interval thresholds and integer arithmetic are established. A publishable contribution must outperform or clarify a strong simple alternative under independently validated sensing conditions. If the policy merely reproduces a fixed analytic threshold, report that negative result and reconsider the proposed paper. A resource table for a tiny mean estimator is not by itself a strong embedded-systems contribution.

The earlier project was a feasibility investigation; its archive is currently missing. Do not describe the present continuation as a completed original paper or silently reuse its reported numbers as new evidence.

## Evidence ladder and current boundary

| Evidence | Required content | Current status |
|---|---|---|
| Arithmetic correctness | Integer mean/interval oracle, boundaries, overflow, reject paths, deterministic tests | Newly implemented and executed; results/host_validation.json |
| Target compilation | Exact compiler/version, ISA/ABI, linker model, ELF/map/disassembly, static RAM/flash and stack limits | New freestanding M0+/M4 build; report appears only after successful compilation |
| Target execution | Device or disclosed emulator, verification vectors, actual build/configuration | Not performed |
| Latency | Timed complete inference, instrumentation overhead, repetitions and clock/power configuration | Not measured |
| Energy | Defined supply rail, acquisition/fusion/compute/communication accounting, instrument/protocol, confidence intervals | Not measured; no values inferred from host or text size |
| Independent movement estimation | Paired wearable/reference data; participant-separated validation; observed error distributions | Not performed in this extension |
| Orthopedic validity | Anatomical target and reference, model assumptions, expert interpretation | Unresolved; tissue-force inference excluded |

Every table and figure must identify its evidence level. Do not label Cortex-M4 cross-compilation as an MSPM0 hardware experiment. A common compiler envelope compares ISA builds, not complete boards with different peripherals/power modes.

## End-to-end system boundary

The new C core takes already estimated unwrapped thigh/shank tilt. A complete system must include raw IMU acquisition, timestamps, calibration, orientation fusion, buffering, inference, validity flag and communication. Report the memory/energy/error cost of those stages. Otherwise label results as an estimator-core benchmark and limit claims accordingly. Anatomical mapping is not solved by an on-sensor orientation estimate.

The interval assumes independently distributed sample errors plus a known session-level calibration variance. Its accept/abstain flag cannot detect that those supplied variances are wrong. Test calibration shift, bias drift, correlated noise and soft tissue motion explicitly. Avoid optional-stopping coverage claims if the stopping rule uses observed data; any adaptive-data rule needs its own analysis.

## Hardware study that would materially strengthen the work

1. **MSPM0G3507 primary target:** record exact board revision, SDK, device clock, memory map, build flags, sensor model, bus mode, power modes and firmware revision. Use vendor startup/BSP and linker script; the synthetic resource harness is not a board application.
2. **Cortex-M4 comparison:** choose and identify a real board. Separate integer/DSP and FPU variants, clocks and compiler libraries. Do not compare an M0+ complete application with an M4 arithmetic microbenchmark. Report both identical-workload and platform-optimized variants where justified.
3. **Measurements:** define stimulus/replay sources, external timing reference or GPIO protocol, timer resolution and overhead. Cortex-M0+ cannot be assumed to have the same cycle counter features as Cortex-M4. Measure energy on a named rail with a documented instrument/sampling rate; subtract/retain idle baseline explicitly and account for sensor/radio power.
4. **Workloads:** test fixed and changing data/validity conditions, cold/warm paths, sample windows, arithmetic precision, missing samples, overflow and reboot. Validate output against the host/reference vectors before interpreting timing.
5. **Statistics:** repeated firmware runs quantify instrument/run variation, not participant generalization. Participant is the unit for movement accuracy; both visits stay together. Report those uncertainties separately.

Physical boards and an energy instrument are not available in this cloud workspace. Compiler reports are useful preparation; they do not complete this step.

## Baselines and falsification

- Fixed sample count / fixed update rate with the same estimator, preprocessing, calibration and input data.
- Mean-only point estimator with identical arithmetic; isolate interval/abstention overhead.
- A simple analytic calibration-aware threshold/sample-count lookup, which may match a sophisticated controller.
- A conventional lightweight orientation/kinematic estimator once raw IMU/reference data are restored.
- Only add trees/TCN/physics-informed ML if a valid prediction target, adequate participant data and a justified engineering comparison exist. Count preprocessing memory and operations for every method.
- Test float versus fixed-point error and resource costs under identical input scaling, compiler and output requirements. The current core has one integer representation, so no quantization advantage is claimed yet.
- Grid-search the finite configuration space first. An advanced optimizer must improve over that baseline within a fair evaluation budget. No advanced optimizer is presently implemented.

Prespecify a maximum tolerated target error and required coverage based on the actual measurement use. No clinical threshold can be inferred from illustrative 1-degree sensor error. Report failure/abstention even if it reduces apparent usability. Negative results are acceptable.

## Orthopedic outcomes and additional instrumentation

Candidate initial outcome: sagittal knee-angle change or angular velocity with known anatomical conventions and optical reference. This is movement assessment, not ACL force. Independent frontal-plane/axial knee motion needs an appropriate 3D reference and calibration. External knee moments need external-load data and an audited inverse-dynamics model. Muscle/contact/ligament forces additionally require defensible anatomy and force-sharing/tissue assumptions.

Do not call motion asymmetry loading asymmetry. Do not use a one-coordinate gait knee as independent valgus/rotation/translation truth. A human orthopedic collaborator should revise outcome selection, acceptable errors, anatomical assumptions and interpretation before final testing. Record only actual CRediT contributions. No return-to-sport clearance, diagnosis or injury prediction is supported by the current core.

## Proposed main evidence figures

1. Full system boundary, target hardware and measurement instrumentation.
2. Target-specific sensing/calibration limits with measured/reference movement data.
3. Accuracy and robustness versus simple baselines on participant-held-out tests.
4. Coverage, abstention and failure under calibration/noise/task shift.
5. Measured latency, complete RAM/flash and numerical-precision ablations.
6. Measured system energy–accuracy–coverage Pareto curves with grid-search baseline.

The present target compilation report is preliminary evidence for part of Fig. 5 only. No decorative or invented plots should fill the other panels.

## Publication decision

No journal is selected on prestige grounds. Reassess an embedded-systems/wearable-sensing venue only after demonstrating a nontrivial engineering contribution and adequate orthopedic target validity. Strong compilation and reproducibility are necessary support, not a substitute for novelty, board evidence or independent biomechanical validation. Until those conditions are met, retain work-in-progress labels and do not submit.
