# Scientific work still needed

This is an outcome-specific research decision record, not a promise that additional work will secure Nature Biotechnology publication. Current status: **not ready**. The uploaded protocol explicitly prioritizes genuine novelty over journal prestige and permits stopping at an unmet scientific prerequisite.

## 1. Define a real biotechnology capability

Required result: a supported explanation of which biological/biomedical measurement or inference becomes possible, or substantially more reliable, through the method. A smaller arithmetic routine or a renamed injury-risk score does not establish that capability. The current scalar mean and conditional threshold offer no demonstrated novelty over simple analytic formulas.

Computable prerequisite: compare full methods against formal inertial observability, sparse physics-aware reconstruction and sparse kinematic/kinetic studies. Identify a precise assumption, target or operating condition that prior work does not resolve. A novelty table must state their validation and ours, not just different keywords. Failure criterion: if the proposed method is equivalent to a simple threshold or reproduces known calibration ambiguity without a new validated consequence, do not claim an original Nature Biotechnology advance.

Human scientific judgement: whether the new capability is significant for biotechnology and orthopedic research. The assistant's assessment cannot substitute for accountable expert interpretation or invent significance from journal wording.

## 2. Choose an observable, independently referenced orthopedic outcome

Candidate starting point: sagittal knee-angle change under explicit anatomical alignment, with independently obtained optical segment reference. This could validate movement measurement, not ACL force or prospective injury prediction.

External knee moments require external-load references and audited inverse dynamics; anterior tibial shear and ligament strain require a model capable of representing those quantities and validation for that use. Independent frontal-plane and axial knee motion cannot be validated using a one-coordinate hinge knee. No statement that a conventional gait model directly measures ACL force is acceptable.

Available public-data candidate: [Lower-body Inertial Sensor and Optical Motion Capture Recordings of Walking and Running](https://zenodo.org/records/11522050), DOI 10.5281/zenodo.11522050. Its metadata and README were retrieved in this assessment; licence CC BY 4.0. The description identifies ten participants, seven lower-body IMUs, optical capture and one right-foot force plate. This is a credible walking/running reference lead, not an executed validation or athletic cutting/landing/skiing tissue-loading dataset.

Its IMU signals are already calibrated/aligned to segment frames. Readme-described trigger differences, incomplete marker boundaries and omitted trials require prespecified handling. Artificially rotating those calibrated signals is a **synthetic mounting perturbation**, not an independent measurement of real mounting error. Averaged trajectories and 2D inverse-dynamics outputs must not become an independent 3D ligament-force reference. Actual numerical files were not downloaded in this preflight; dataset schema/missingness counts and intended-use eligibility remain to be audited before analysis.

## 3. Freeze fair comparisons before final results

Use whole-participant separation, keeping all trials/visits together. Define development, hyperparameter selection, interval calibration and final test roles before observing test labels. Use an independent second dataset where outputs, coordinate frames and reference methodology genuinely match; do not call a new condition in one dataset external validation.

Compare a conventional lightweight estimator, identical fixed-sample policies, the current conditional rule, and a direct analytic lookup/sample-budget rule. Include all acquisition, calibration and fusion costs for each. Use physics-informed/ML complexity only if a valid target and sample size justify it. A complicated policy that matches a simple rule is a negative result, not a discovery to hide.

Statistical unit: participant for human generalization; independent session for genuinely separate mounting episodes; firmware/instrument runs for device timing. Overlapping windows are not independent people. Bootstrap/uncertainty estimates must reflect these units, with multiplicity handled if many methods/configurations are compared. Missing/invalid data exclusions require counts and reasons.

## 4. Test uncertainty rather than assume it

The firmware accepts externally specified noise and calibration variances. Its width arithmetic cannot identify an incorrect variance model. Test drift, correlation, changed mounting, soft tissue motion, unseen participants/tasks and missing samples against actual reference error. Evaluate coverage and interval width together, plus error versus retained coverage under abstention. A supplied nominal 95% model is not demonstrated real-world 95% coverage or a distribution-free guarantee.

Any conformal or sequential claim must state its exchangeability/dependence/stopping assumptions and appropriate calibration unit. Do not label every unreliable signal observable through a neural prior. Learned prior information and measurement information must remain distinct.

## 5. Support retained embedded claims

Current compilation evidence is genuine and reproducible: M0+/M4 ELF sections, per-application stack frames and hashes. It establishes neither complete peak RAM nor device energy/latency. Include raw sensor acquisition/fusion, buffering, radio and target startup/BSP before claiming a complete wearable implementation.

For an energy/latency claim, provide physical target execution or an explicitly validated computational model with documented uncertainty and intended-use limits. The original constraints allow public hardware specifications and validated analytical models; this assessment does not introduce a universal demand for a new laboratory or clinical trial. Omit unsupported performance claims if that evidence cannot be obtained, while acknowledging the resulting reduction in engineering scope.

## 6. Recover and write the evidence-linked paper

Recover the original checkpoint if it exists. It is a preliminary report, so recovery alone does not complete this study. If the original files cannot be recovered, rebuild only from traceable source/data and re-executed analyses; do not recreate earlier numbers as if they were recovered measurements.

Write the Article around verified results, with no more than six main figures/tables and a 150-word abstract. Provide quantitative source data, numerical verification, statistical units, data/code access and explicit model/clinical limits. Author statements and clinical interpretation remain human responsibilities. Follow the current AI disclosure rules and describe substantive assistance accurately.

## Decision rule

Proceed toward a Nature Biotechnology Article only when a genuinely new relevant capability and adequate independent supporting evidence exist. That condition is currently false. No quantity of additional format conversion, compilation repetitions or speculative clinical wording can establish it. A negative methodological study may still have value for an appropriate engineering/biomechanics venue; changing venues is a later user decision, not silently substituted for the requested target.
