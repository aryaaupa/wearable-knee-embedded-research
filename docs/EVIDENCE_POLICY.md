# Evidence labels

- **Host correctness:** code executed on the cloud Linux CPU and matched a reference. This says nothing about target timing or hardware energy.
- **Compiler-derived:** actual cross-compiled instructions, linked sections and compiler stack frames for an exact version/flags. Static RAM is not peak system RAM; per-function frames omit call chains, runtime helpers and interrupts.
- **Emulated:** executed under a named emulator with disclosed peripheral/timing limits. No such result currently exists.
- **Analytical estimate:** a calculation conditional on a documented model. An energy estimate requires validated device/system parameters; generic operations or bytes are insufficient.
- **Measured hardware:** obtained on a named physical target with documented instruments, stimulus, software/configuration and uncertainty. No such result currently exists.
- **Biomechanical validation:** compared with an independently justified reference for the exact target/outcome. Arithmetic tests, model-generated labels and reused motion priors are not substitutes.

Do not promote a result from one category to another in the abstract or figure captions. Archive recovery, checksum verification, test passing and a successful GitHub upload do not establish scientific novelty or orthopedic validity.
