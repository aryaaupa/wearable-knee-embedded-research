#include "wearable.h"
#include <stddef.h>
#include <limits.h>

static uint32_t ceil_sqrt_u64(uint64_t x) {
    /* Restoring square root: bounded at 32 iterations, no FP/libm. */
    uint64_t op=x, root=0, bit=UINT64_C(1)<<62;
    while(bit>op) bit>>=2;
    while(bit) {
        if(op>=root+bit) { op-=root+bit; root=(root>>1)+bit; }
        else root>>=1;
        bit>>=2;
    }
    return (uint32_t)(root+(root*root<x));
}
void wear_reset(wear_state *s) {
    if(s) { s->difference_sum_mdeg=0; s->samples=0; }
}
int wear_push(wear_state *s,int32_t thigh_mdeg,int32_t shank_mdeg) {
    if(!s || thigh_mdeg < -180000 || thigh_mdeg >180000 ||
       shank_mdeg < -180000 || shank_mdeg >180000) return WEAR_INVALID;
    if(s->samples==UINT32_MAX) return WEAR_OVERFLOW;
    /* 360000*UINT32_MAX < 2^51, safely inside int64_t. */
    s->difference_sum_mdeg+=(int64_t)shank_mdeg-thigh_mdeg;
    s->samples++;
    return WEAR_OK;
}
int wear_mean(const wear_state *s,int32_t mount,int32_t *out) {
    if(!s || !out || !s->samples || mount < -360000 || mount >360000)
        return WEAR_INVALID;
    *out=(int32_t)(s->difference_sum_mdeg/s->samples)-mount;
    return WEAR_OK;
}
int wear_query(const wear_state *s,const wear_config *cfg,wear_result *out) {
    if(!cfg || !out) return WEAR_INVALID;
    int32_t mean;
    int status=wear_mean(s,cfg->known_mount_difference_mdeg,&mean);
    if(status!=WEAR_OK) return status;
    uint64_t noise=cfg->difference_noise_variance_mdeg2;
    uint64_t v=(noise+s->samples-1)/s->samples+
               cfg->difference_calibration_variance_mdeg2;
    uint64_t sd=ceil_sqrt_u64(v);
    /* 1.96 >= Gaussian central-95% z; round upwards and include <1 mdeg
     * integer-mean truncation plus <=1 mdeg differential input quantization
     * when both tilts are rounded to nearest millidegree.
     * Coverage remains conditional, not guaranteed
     * for bounded/shifted/temporally dependent sensor errors.
     */
    uint32_t width=(uint32_t)((196*sd+99)/100)+2;
    out->joint_difference_mdeg=mean;
    out->half_width_95_mdeg=width;
    out->samples=s->samples;
    out->accepted=(width<=cfg->allowed_half_width_mdeg);
    return WEAR_OK;
}
