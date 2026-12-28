/* Standalone sanitizer test; the Python oracle covers model parity. */
#include "knee_stream.h"

#include <assert.h>
#include <float.h>
#include <math.h>
#include <stddef.h>

static void check_nonready(knee_stream_status_t actual,
                           knee_stream_status_t expected, const float out[2])
{
    assert(actual == expected);
    assert(isnan(out[0]) && isnan(out[1]));
}

int main(void)
{
    knee_stream_t s;
    knee_stream_reset(&s);
    float x[6] = {0, 1, 2, 3, 4, 5};
    float y[2];
    uint32_t ts = UINT32_MAX - 150000u;
    for (unsigned i = 0; i < 1000; ++i, ts += KNEE_STREAM_PERIOD_US) {
        x[0] = (float)i;
        knee_stream_status_t actual = knee_stream_push(&s, ts, x, y);
        if (i < 10) check_nonready(actual, KNEE_STREAM_WARMUP, y);
        else {
            assert(actual == KNEE_STREAM_READY);
            assert(isfinite(y[0]) && isfinite(y[1]));
        }
    }
    ts += KNEE_STREAM_PERIOD_US;
    check_nonready(knee_stream_push(&s, ts, x, y), KNEE_STREAM_DISCONTINUITY, y);
    x[1] = NAN;
    check_nonready(knee_stream_push(&s, ts + KNEE_STREAM_PERIOD_US, x, y),
                   KNEE_STREAM_INVALID_SAMPLE, y);
    x[1] = 1;
    check_nonready(knee_stream_push(&s, ts, x, y), KNEE_STREAM_WARMUP, y);
    check_nonready(knee_stream_push(&s, ts, x, y), KNEE_STREAM_DISCONTINUITY, y);
    check_nonready(knee_stream_push(&s, ts, NULL, y), KNEE_STREAM_INVALID_ARGUMENT, y);
    check_nonready(knee_stream_push(NULL, ts, x, y), KNEE_STREAM_INVALID_ARGUMENT, y);
    assert(knee_stream_push(&s, ts, x, NULL) == KNEE_STREAM_INVALID_ARGUMENT);
    /* A finite sample can still overflow the affine computation. */
    x[2] = FLT_MAX;
    for (unsigned i = 0; i < 10; ++i) {
        check_nonready(knee_stream_push(&s, ts, x, y), KNEE_STREAM_WARMUP, y);
        ts += KNEE_STREAM_PERIOD_US;
    }
    check_nonready(knee_stream_push(&s, ts, x, y), KNEE_STREAM_INVALID_PREDICTION, y);
    x[2] = 2;
    check_nonready(knee_stream_push(&s, ts, x, y), KNEE_STREAM_WARMUP, y);
    return 0;
}
