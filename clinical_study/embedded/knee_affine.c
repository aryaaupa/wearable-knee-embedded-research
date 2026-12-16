/* Generated from ridge_export.json. Train P01-P09; held-out P10.
 * Input: 30 lag features in dataset-native units at 50 Hz, order [lag, 6 axes].
 * Output: flexion deg; flexion-positive net torque N m/kg.
 * Offline filters/segmentation and clinical validity are not implemented here.
 */
#include <stddef.h>
const float knee_weights[2][30] = {
  {1.907596867e+00f, 1.833412262e+00f, -5.485098592e+00f, -5.581510086e-02f, -2.113602494e-03f, -6.813780967e-03f, 1.378809190e+00f, 1.233691893e+00f, -4.010265094e+00f, -3.164345277e-02f, 1.264105341e-02f, -1.487935321e-03f, 1.564754593e-01f, 1.078512455e+00f, -4.672280932e+00f, 3.964266139e-03f, 1.246546613e-02f, 3.161932085e-04f, 4.826645766e-01f, 1.817950643e+00f, -2.420631822e+00f, 2.671725163e-03f, 1.410951019e-02f, 9.615609511e-03f, -7.764644630e-01f, 1.502320456e+00f, -6.906978103e-01f, -3.323478631e-02f, 2.010958045e-02f, 1.194546530e-02f},
  {1.689964116e-02f, -4.567220416e-03f, 3.170163562e-02f, 7.573965883e-04f, 3.349139732e-04f, -3.166418512e-04f, -2.052206214e-03f, -2.204079530e-02f, 1.436638952e-02f, 1.825402578e-05f, 5.267762558e-04f, -4.733889178e-04f, 2.181159954e-02f, -1.631662159e-02f, 1.333001463e-02f, -2.048732967e-04f, 4.000505171e-04f, -9.426764450e-05f, 2.696162617e-02f, -1.215322468e-02f, -1.921495332e-04f, -1.043165147e-04f, 2.530601229e-04f, -9.342596016e-05f, -8.010330292e-03f, -3.128718121e-02f, -1.983063605e-02f, 3.286642489e-04f, 2.782623371e-04f, -3.928871494e-04f}
};
const float knee_intercept[2] = {3.913374811e+01f, -2.393245236e-01f};
void knee_affine_predict(const float x[30], float y[2]) {
    for (size_t k=0;k<2;k++) {
        float sum=knee_intercept[k];
        for (size_t j=0;j<30;j++) sum += knee_weights[k][j]*x[j];
        y[k]=sum;
    }
}
