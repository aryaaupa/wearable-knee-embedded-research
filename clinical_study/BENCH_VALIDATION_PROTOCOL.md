# Next experiment: synchronized sensing and real-device evidence

**Prospective protocol proposal — not executed, no participants recruited.**
Freeze hardware, metric definitions, acceptance bounds and analysis code before
collecting evaluation runs. The principal finding to resolve is the poor
primary IMU/reference consistency, not merely estimator complexity. A plausible
firmware demonstration does not repair the offline primary dataset.

## Phase A — characterize the stream without a human subject

Use an instrumented rotary fixture, encoder or calibrated optical tracker
independent of the wearable IMU, a common clock/trigger, and the actual target
MCU plus sensor. Document part numbers, firmware commit, compiler flags,
sensor range, gain, sample rate, oscillator and power configuration, fixture
axis alignment, and reference resolution/uncertainty.

1. Record stationary holds at several orientations and repeat after remount,
   checking bias, gravity magnitude, axis polarity, sign, drift and reference
   repeatability. Record physical units and the exact transform into the
   dataset input frame (if it can be established).
2. Command repeatable slow, medium and fast rotations about known fixture axes,
   covering both directions and stationary transitions; repeat each condition
   in randomized order. Use independent reference timestamps/angle, not
   firmware estimates as ground truth. Acquire synchronization events at the
   beginning and end of each recording to quantify clock offset and drift.
3. Calibrate scale/frame/time on an explicitly separate set of runs. Record
   configuration, then lock it before testing remounts, speeds and directions.
   Do not optimize test-trial lag to improve agreement or model errors.
4. Compare synchronized angular speed and angle at fixed timestamps. Report
   absolute difference, RMS error, bias, error-versus-speed, reference
   uncertainty and missingness alongside correlation. Plot time-domain traces
   with raw and calibrated streams, marking exclusions and discontinuities.
   High correlation alone does not establish agreement; poor agreement is a
   reason to stop downstream validation.
5. Implement and separately characterize the causal 50 Hz rate converter and
   quantify its latency, aliasing and discrepancy with the offline training
   resampling. Do not silently transfer the fold-specific model to a differently
   conditioned stream. Refit only after the input/reference mapping is validated.
6. Deliberately inject timestamp duplicates, out-of-order frames, dropped
   packets, a sensor reset, nonfinite/corrupt data, and remount/session resets.
   Record expected versus actual status and recovery time. A valid fresh
   frame after a gap requires an entire new history before READY.

## Phase B — measure device-level resources

Use the selected microcontroller and real sensor, not a compiler size proxy.
Mount a GPIO timing marker around acquisition, preprocessing and inference
separately and as a full pipeline. Record logic-analyzer traces and independent
power traces with sampling adequate for the transient current. Include idle,
streaming, sensor/radio active and transmission configurations; document supply
voltage, shunt/calibration, radio payload/interval, logging, temperature and
debug configuration. Store raw traces and report median/p95/p99/max latency,
missed deadlines, measured current and integrated energy per update, including
idle and sensor/radio costs. Record linker-map sections, configured stack and
stack high-water marks; account for runtime, driver, FIFO, BLE and buffering.
Do not use `sizeof(state)` or per-function compiler stack frames as total RAM.

Engineering acceptance candidates to review before data collection:
- At the specified 50 Hz workload, p99 end-to-end processing latency below one
  20 ms sample period; also report actual missed deadlines and worst case.
- Zero READY emissions during incomplete/invalid history in the declared
  injected-fault sequence. Verify recovery only after a fresh contiguous history.
- Predeclare reference agreement limits based on the fixture uncertainties and
  intended research use; report all runs, including failures. No universal
  clinical angular/torque limit is asserted here.
- Freeze the intended lifetime/resource budgets based on the selected battery,
  sensor and use case; evaluate against measured full-system energy.

## Phase C — independent biomechanics validation (separate future study)

Only after physical consistency and acquisition are demonstrated, secure
appropriate approvals/consent and qualified biomechanical review for any new
human measurements. Validate against independent, synchronized relative
thigh/shank kinematics using a scientifically justified reference. Net joint
moment requires an independent kinetic/reference method and a specified
biomechanical model; fixture motor torque does not establish physiological
joint torque or ligament loading. Compare simple kinematic and mean
baselines with the learned estimator using held-out participants and
pre-specified movement families, uncertainty, failure rates and patient-level
units of analysis. Freeze outcomes, analysis, exclusions, sample-size rationale
and any thresholds before evaluation. Clinical claims require separate
appropriate evidence.

## Minimum reproducibility record for each run

| Field group | Fields |
|---|---|
| Identity | run ID, time, hardware IDs, firmware commit, compiler, configuration hash |
| Fixture/reference | axis, condition, independent reference ID, uncertainty, units |
| Timing | source timestamp, reference timestamp, sequence index, trigger events |
| Inference | six calibrated axes, preprocessing version, status, output when READY |
| Device | acquisition/filter/inference/full-pipeline timing, supply V/current trace ID |
| Integrity | calibration/test designation, missingness, exclusions with reason, raw-file checksum |

Keep any new controlled or participant data in authorized storage; publish
only material whose rights and privacy have been reviewed. No such data or
physical measurements are included in this extension.
