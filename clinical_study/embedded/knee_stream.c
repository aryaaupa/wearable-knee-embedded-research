#include "knee_stream.h"
#include "knee_affine.h"

#include <math.h>
#include <stddef.h>

/* data_io.features(): np.rint([0,.05,.1,.15,.2] * 50) => [0,2,5,8,10].
 * Note ties-to-even rounding at 2.5 and 7.5; do not round half up.
 */
static const uint8_t lags[] = {0u, 2u, 5u, 8u, 10u};

void knee_stream_reset(knee_stream_t *state)
{
    if (state != NULL) {
        state->filled = 0u;
        state->next = 0u;
        state->last_us = 0u;
    }
}

knee_stream_status_t knee_stream_push(knee_stream_t *state, uint32_t timestamp_us,
                                      const float sample[KNEE_STREAM_AXES],
                                      float output[2])
{
    if (output != NULL) {
        output[0] = NAN;
        output[1] = NAN;
    }
    if (state == NULL || sample == NULL || output == NULL) {
        knee_stream_reset(state);
        return KNEE_STREAM_INVALID_ARGUMENT;
    }
    for (size_t axis = 0; axis < KNEE_STREAM_AXES; ++axis) {
        if (!isfinite(sample[axis])) {
            knee_stream_reset(state);
            return KNEE_STREAM_INVALID_SAMPLE;
        }
    }

    const int discontinuity = state->filled != 0u &&
        (uint32_t)(timestamp_us - state->last_us) != KNEE_STREAM_PERIOD_US;
    if (discontinuity) {
        knee_stream_reset(state);
    }
    const size_t current = state->next;
    for (size_t axis = 0; axis < KNEE_STREAM_AXES; ++axis) {
        state->history[current][axis] = sample[axis];
    }
    state->last_us = timestamp_us;
    state->next = (uint8_t)((current + 1u) % KNEE_STREAM_HISTORY);
    if (state->filled < KNEE_STREAM_HISTORY) {
        ++state->filled;
    }
    if (discontinuity) {
        return KNEE_STREAM_DISCONTINUITY;
    }
    if (state->filled < KNEE_STREAM_HISTORY) {
        return KNEE_STREAM_WARMUP;
    }

    float features[30];
    for (size_t lag = 0; lag < sizeof(lags) / sizeof(lags[0]); ++lag) {
        const size_t index = (current + KNEE_STREAM_HISTORY - lags[lag]) %
            KNEE_STREAM_HISTORY;
        for (size_t axis = 0; axis < KNEE_STREAM_AXES; ++axis) {
            features[lag * KNEE_STREAM_AXES + axis] = state->history[index][axis];
        }
    }
    float prediction[2];
    knee_affine_predict(features, prediction);
    if (!isfinite(prediction[0]) || !isfinite(prediction[1])) {
        knee_stream_reset(state);
        return KNEE_STREAM_INVALID_PREDICTION;
    }
    output[0] = prediction[0];
    output[1] = prediction[1];
    return KNEE_STREAM_READY;
}
