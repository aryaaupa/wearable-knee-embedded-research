/* Compiler-only freestanding harness; not a board application or timing test. */
#include "knee_stream.h"

static knee_stream_t state;
static volatile float input_signal[6];
static volatile float result[2];
static volatile uint32_t status;

void _start(void)
{
    knee_stream_reset(&state);
    uint32_t tick = 0;
    for (;;) {
        float sample[6], prediction[2];
        for (unsigned i = 0; i < 6; ++i) sample[i] = input_signal[i];
        status = (uint32_t)knee_stream_push(&state, tick, sample, prediction);
        result[0] = prediction[0];
        result[1] = prediction[1];
        tick += KNEE_STREAM_PERIOD_US;
    }
}

__attribute__((section(".vectors"), used))
const unsigned vectors[] = {0x20008000u, (unsigned)_start};
