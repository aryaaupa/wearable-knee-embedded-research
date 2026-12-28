#ifndef KNEE_STREAM_H
#define KNEE_STREAM_H

#include <stdint.h>

#define KNEE_STREAM_AXES 6u
#define KNEE_STREAM_HISTORY 11u
#define KNEE_STREAM_PERIOD_US UINT32_C(20000)

/*
 * Fixed 50 Hz, already-conditioned inputs in the training coordinate frame
 * and dataset-native units: AccX/Y/Z, GyroX/Y/Z. No acquisition, calibration,
 * anti-aliasing, resampling or physiological validity check is performed.
 */
typedef struct {
    float history[KNEE_STREAM_HISTORY][KNEE_STREAM_AXES];
    uint32_t last_us;
    uint8_t next;
    uint8_t filled;
} knee_stream_t;

typedef enum {
    KNEE_STREAM_READY = 0,
    KNEE_STREAM_WARMUP,
    KNEE_STREAM_DISCONTINUITY,
    KNEE_STREAM_INVALID_SAMPLE,
    KNEE_STREAM_INVALID_PREDICTION,
    KNEE_STREAM_INVALID_ARGUMENT
} knee_stream_status_t;

/* Initialize before use and reset at session/cycle/calibration boundaries.
 * No dynamic allocation. Separate state per stream; not thread-safe.
 */
void knee_stream_reset(knee_stream_t *state);

/*
 * timestamp_us is the logical, uniformly resampled timestamp, not the
 * arrival time. Unsigned wraparound is supported with a 20,000 us interval.
 * On a discontinuity a valid sample starts a fresh window; bad samples and
 * nonfinite predictions clear the window. Non-ready outputs are NaN.
 * state, sample and output must not overlap. A null pointer is rejected;
 * a valid state is reset and writable output is invalidated.
 * Only READY means arithmetic succeeded; it is not a confidence/clinical gate.
 * output order: flexion (degrees), net torque (N m/kg), provisional model.
 */
knee_stream_status_t knee_stream_push(knee_stream_t *state, uint32_t timestamp_us,
                                      const float sample[KNEE_STREAM_AXES],
                                      float output[2]);

#endif
