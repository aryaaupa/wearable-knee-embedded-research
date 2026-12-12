#include "wearable.h"
#include <stdint.h>

/* Synthetic resource harness only. No device clocks, sensors, radio or timing.
 * The volatile workload/output prevent dead-code elimination. Do not flash this
 * in place of an MCU vendor's board initialization and acquisition application.
 */
static wear_state state;
volatile int32_t synthetic_thigh_mdeg;
volatile int32_t synthetic_shank_mdeg;
volatile wear_result diagnostic_result;
#ifndef MEAN_ONLY
static const wear_config cfg={0,2000000,2000000,5000};
#endif

void _start(void) {
    wear_reset(&state);
    synthetic_thigh_mdeg=10000; synthetic_shank_mdeg=30000;
    for(;;) {
        (void)wear_push(&state,synthetic_thigh_mdeg,synthetic_shank_mdeg);
#ifdef MEAN_ONLY
        int32_t out=0;
        (void)wear_mean(&state,0,&out);
        diagnostic_result.joint_difference_mdeg=out;
#else
        wear_result out;
        (void)wear_query(&state,&cfg,&out);
        diagnostic_result=out;
#endif
        if(state.samples==100) wear_reset(&state);
    }
}
__attribute__((section(".vectors"),used))
const uintptr_t vectors[]={UINT32_C(0x20008000),(uintptr_t)_start};
