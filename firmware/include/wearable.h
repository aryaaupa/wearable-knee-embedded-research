#ifndef WEARABLE_H
#define WEARABLE_H
#include <stdint.h>

/* Inputs are already estimated unwrapped tilts in millidegrees. This is not
 * raw-IMU orientation fusion. Variances are externally supplied assumptions.
 * Independent Gaussian errors are required to interpret conditional coverage.
 */
typedef struct {
    int64_t difference_sum_mdeg;
    uint32_t samples;
} wear_state;
typedef struct {
    int32_t known_mount_difference_mdeg;
    uint32_t difference_noise_variance_mdeg2;
    uint32_t difference_calibration_variance_mdeg2;
    uint32_t allowed_half_width_mdeg;
} wear_config;
typedef struct {
    int32_t joint_difference_mdeg;
    uint32_t half_width_95_mdeg;
    uint32_t samples;
    uint32_t accepted;
} wear_result;

enum { WEAR_OK=0, WEAR_INVALID=-1, WEAR_OVERFLOW=-2 };
void wear_reset(wear_state *s);
int wear_push(wear_state *s, int32_t thigh_mdeg, int32_t shank_mdeg);
int wear_mean(const wear_state *s, int32_t known_mount_difference_mdeg,
              int32_t *out_mdeg);
int wear_query(const wear_state *s, const wear_config *cfg, wear_result *out);
#endif
