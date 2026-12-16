#include "knee_affine.h"
static volatile float input_signal[30];
static volatile float result[2];
void _start(void) {
    float x[30],y[2];
    for(unsigned j=0;j<30;j++) x[j]=input_signal[j];
    knee_affine_predict(x,y);
    result[0]=y[0];result[1]=y[1];
    for(;;) {}
}
__attribute__((section(".vectors"),used)) const unsigned vectors[]={0x20008000u,(unsigned)_start};
