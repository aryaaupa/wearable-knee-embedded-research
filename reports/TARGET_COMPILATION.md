# Executed ARM compilation report

Toolchain: arm-none-eabi-gcc (xPack GNU Arm Embedded GCC x86_64) 14.2.1 20241119. All four freestanding ELF images linked without unresolved symbols. These are compiler-derived resource results, not device measurements.

| ISA | Build | Text (bytes) | Data | BSS | Flash sections | Static RAM sections |
|---|---|---|---|---|---|---|
| cortex-m0plus | mean_only | 1088 | 0 | 40 | 1088 | 40 |
| cortex-m0plus | conditional_interval | 1908 | 0 | 40 | 1908 | 40 |
| cortex-m4 | mean_only | 1188 | 0 | 40 | 1188 | 40 |
| cortex-m4 | conditional_interval | 1504 | 0 | 40 | 1504 | 40 |

The conditional-interval implementation includes integer uncertainty arithmetic and an accept/abstain flag. Mean-only uses the same arithmetic mean and calibration offset without the interval. This is a resource ablation, not evidence that the uncertainty rule is novel or clinically useful. Both use software floating-point ABI and integer code; this does not benchmark Cortex-M4F hardware floating-point performance.

A shared linker envelope is used to isolate compiler/ISA differences. The vector table and synthetic workload are not a vendor BSP. Application frame sizes omit compiler-runtime helper frames, interrupts, acquisition, radio, RTOS and fusion; do not call static data or these frames peak system RAM. Instruction listings are included locally, but static instructions are not dynamic cycle counts. Full command lines, source hashes/ELF hashes and frame listings are recorded in results/target_compilation.json.

No source of physical board performance was available. Latency and energy remain unmeasured; no analytical energy values are invented.
