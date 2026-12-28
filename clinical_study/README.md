# Executed public-data research checkpoint

**Scientific status: working draft, not approved or ready for Nature Biotechnology submission.** No new clinical study or patient data were collected. Three public datasets were acquired and analyzed. The primary pairing's physical consistency is unresolved, so its estimator errors cannot be interpreted as physiological sensing limits or validated knee/ACL accuracy. Originality and substantive human orthopedic interpretation remain open.

For the latest independent optical-reference accuracy revision, see [new manuscript and reproducible results](accuracy_revision/README.md). For the earlier Article-style revision, see [Nature Biotechnology reference-integrity revision](nbt_revision/README.md), [submission gates](nbt_revision/SUBMISSION_GATE.md) and [manuscript](nbt_revision/manuscript.md). The original checkpoint remains below.

Start with the [manuscript PDF](manuscript/main.pdf), [editable Word file](manuscript/main.docx), [LaTeX](manuscript/main.tex), [supplement PDF](manuscript/supplementary.pdf), [clinical review](CLINICAL_EVIDENCE_REVIEW.md), [frozen protocol](PROTOCOL.md) and [internal review](INTERNAL_PEER_REVIEW.md). The [journal strategy](JOURNAL_STRATEGY.md) evaluates the requested target candidly. Full checksums, exclusions, tuning, predictions, all participant metrics and source capability results are in `results/`. The data-free CI checks exported artifact hashes and portable C arithmetic, not clinical validation.

Executed evidence:

- Ten healthy adults / 444 right-foot cycles: nested participant-held-out mean/ridge/boosting benchmark, all nine channel/rate designs, unseen-stair and fixed sensor-rotation tests. Results are provisional because the physical pairing concern is unresolved.
- One cadaveric limb / 53 trials: calibration information and same 50-trial held-out comparisons; all optical-derivative outliers retained.
- Independently collected data: 25 healthy adults / 491 valid marker–gyro trials, used as a positive control for a physical-consistency diagnostic, **not external knee-estimator validation**.
- Actual OpenSim 4.6 forward model/virtual sensor execution; restricted analytical/numerical measurement ambiguity checks.
- Fitted 62-parameter C affine map: 2,000 real held-out input checks, two ARM compiler builds. No board timing/power/energy or whole-system memory measurements.
- Six main/two supplementary figures, PDF/SVG/450-dpi PNG; verified 70 DOI-bearing PubMed identities plus five engineering DOI records; 22-paper detailed comparison matrix. Most clinical literature appraisal is abstract-level.

Reproduce with `bash clinical_study/reproduce.sh` from a Linux environment. It requires Python 3.12, pinned packages, host GCC/Make, xPack ARM GNU 14.2.1-1.1 at the documented `.toolchains` path, pandoc and XeLaTeX. Allow roughly 8 GB free for downloads/extraction and build products. First use requires legal public network access; links may change. Original archives are ignored and can be re-downloaded after checksum validation; metadata identities are frozen locally. No original archive or full text is uploaded here. Figure-only rebuild: `MPLCONFIGDIR=/tmp/knee-mpl-cache .venv/bin/python clinical_study/scripts/figures.py`.

Seeds are 20261216; model settings/splits are in `PROTOCOL.md` and executable scripts. Data rights/attribution: [provenance](../DATA_PROVENANCE.md) and [ethics/licensing](../ETHICS_AND_LICENSING.md). Full-text caches and raw abstracts stay local. Source-code licence assignment and human author declarations remain pending rather than silently assigning rights. No clinical clearance, ACL-force, measured low-energy system or journal acceptance claim is made.

## 2026-12-28 engineering and evidence extension

- [Streaming estimator API and verification](embedded/STREAMING.md): exact 50 Hz lag extraction, discontinuity/fault handling and independent batch-oracle checks.
- [Derived output audit](DERIVED_AUDIT.md): all primary prediction rows and participant-level metrics cross-checked; descriptive paired baselines and reference consistency reproduced.
- [Prospective synchronized bench protocol](BENCH_VALIDATION_PROTOCOL.md): physical reference and real-board evidence still required.

Run `make test-stream audit-derived` from the root with GCC and pinned NumPy, pandas and PyArrow dependencies. Original benchmark, model export and manuscript artifacts are preserved.

- [Raw-data timing rerun](TIMING_CHECK.md): all 90 walking cycles, two lag criteria, within-participant permutation, fixed-search-range sensitivity and separately calibrated held-out ridge comparisons. Full source and result receipt provided; physical cause remains unresolved.
