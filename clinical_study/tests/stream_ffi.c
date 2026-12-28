/* Test-only bridge so ctypes allocates correctly aligned opaque C state. */
#include "knee_stream.h"
#include <stdlib.h>

knee_stream_t *test_state_create(void)
{
    knee_stream_t *state = malloc(sizeof(*state));
    knee_stream_reset(state);
    return state;
}

void test_state_destroy(knee_stream_t *state) { free(state); }
size_t test_state_size(void) { return sizeof(knee_stream_t); }
