# Recorded compiler evidence

Four target builds from actual stored outputs. Sizes are sections in a freestanding synthetic harness, not complete wearable memory or timing/energy measurements.

| CPU | Build | Text bytes | Data bytes | BSS bytes |
|---|---|---|---|---|
| cortex-m0plus | mean_only | 1088 | 0 | 40 |
| cortex-m0plus | conditional_interval | 1908 | 0 | 40 |
| cortex-m4 | mean_only | 1188 | 0 | 40 |
| cortex-m4 | conditional_interval | 1504 | 0 | 40 |

Recorded sources match their verification manifest: True. Host test count 8; randomized arithmetic sequences 1400. These are software units, not participants or biological validation.
