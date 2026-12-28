# Streaming affine inference: implementation and verification

This extension converts the previously exported **provisional** P10-held-out ridge
model into a stateful, allocation-free, 50 Hz inference component. It does not
retrain the model, resolve the known sensor/reference discrepancy, or validate
an injury, ACL force or clinical outcome.

```text
IMU acquisition, frame calibration and causal rate conversion   [NOT implemented]
               ↓
uniform 50 Hz six-axis logical sample + timestamp              [API boundary]
               ↓
finite inputs + cadence check → 11-frame ring history
               ↓
lag order [0, 2, 5, 8, 10] × [AccX,Y,Z,GyroX,Y,Z]
               ↓
original 30-feature, two-output affine C map
               ↓
finite result + status (not physiological confidence)
```

## Exact data contract

| Property | Requirement |
|---|---|
| Sample order | AccX, AccY, AccZ, GyroX, GyroY, GyroZ |
| Representation | float32, dataset-native units and the training coordinate frame |
| Clock | Logical 50 Hz grid; timestamp in microseconds, modulo 2³² |
| Lag samples | 0, 2, 5, 8, 10; NumPy ties-to-even rounding of the original seconds |
| History | 11 consecutive frames (200 ms elapsed); reset on change of session/calibration |
| Outputs | Flexion degrees, flexion-positive net torque N m/kg |
| Initialization | Call `knee_stream_reset` before first push |
| Memory | Caller-owned state, no allocation in the library; no global mutable state |

The historical Python preprocessing uses per-cycle **offline** polyphase
resampling from the original IMU rate to 100 Hz and then 50 Hz, with finite
cycle boundaries. A real causal rate converter will not necessarily produce
identical samples. This is parity **after** rate conversion, not raw-sensor-to-
reference parity. Sensor units, axis polarity, placement, scale and calibration
must be established from source metadata and independently verified before
hardware input. There is no undocumented assumption that native acceleration is
in g or gyro in deg/s. Never feed arbitrary hardware units into the fitted map.

### Status and reset semantics

| Status | Meaning and action |
|---|---|
| READY | Complete history and finite arithmetic; output is a provisional estimate. |
| WARMUP | Need additional contiguous samples; both outputs are NaN. |
| DISCONTINUITY | Duplicate, nonnominal interval or backward timestamp; current finite sample begins a new window. |
| INVALID_SAMPLE | At least one axis is NaN/Inf; discard sample and history. |
| INVALID_PREDICTION | Finite inputs produced nonfinite arithmetic; discard history and prediction. |
| INVALID_ARGUMENT | Null pointer; reset any supplied state and invalidate any writable output. |

A regular wrap of the 32-bit timestamp is supported by unsigned subtraction.
The caller must reset on reconnect, session boundaries, long pauses or a
changed source clock; elapsed intervals spanning whole clock wraps are
ambiguous. Timestamps are resampled logical ticks, not jittery arrival times.
Do not conceal packet loss by synthetically relabeling arrivals as consecutive
ticks. Samples outside the model's training domain can still produce finite
outputs; READY is neither an OOD detector nor a confidence/clinical flag.
Do not compile with fast-math options that assume all inputs are finite.

```c
#include "knee_stream.h"
knee_stream_t state;
knee_stream_reset(&state);
/* For each already-conditioned sample: */
float prediction[2];
knee_stream_status_t status =
    knee_stream_push(&state, logical_timestamp_us, six_axis_sample, prediction);
if (status == KNEE_STREAM_READY) {
    /* Research logging only; do not infer medical status or safety. */
}
```

## Reproduction

From the repository root, install pinned test-only packages
(`numpy==2.3.5`, `pandas==2.2.3`, `pyarrow==21.0.0`), Python 3.12 and a
host C compiler with ASan/UBSan. The tests need no raw participant downloads.

```bash
make test-stream
make audit-derived
python clinical_study/scripts/verify_exported.py
# When the pinned ARM toolchain is installed:
python clinical_study/scripts/compile_stream_targets.py --toolchain .toolchains/xpack-arm-none-eabi-gcc-14.2.1-1.1
```

Local executed host results (2026-12-28, GCC 14.2.0, Python 3.12.16,
NumPy 2.3.5): 4,086 synthetic stream outputs compared with an independently
assembled batch standardized regression over float32 inputs; maximum
absolute output errors 0.000190638 degrees and 0.0000006161 N m/kg,
below the 0.001 arithmetic tolerance. Four Python stream tests and the C
ASan/UBSan smoke test passed. Leak detection was disabled for process-tracing
compatibility; the production component performs no dynamic allocation.
The caller-owned state is 272 bytes on the tested host ABI (264 history bytes
plus metadata/padding); the local 30-element feature buffer is 120 bytes.
Neither is peak system RAM or a target ABI measurement. The affine map
executes 60 multiplications and 60 additions per ready prediction, excluding
stream management and acquisition. ARM harness instructions are compiler
checks only; their output is not proof of a board run, latency, or energy.

See [bench protocol](../BENCH_VALIDATION_PROTOCOL.md) for closing the physical
validation gap. The original C coefficient file, model export, and original
scientific artifacts remain unchanged.
