# Research log

## 2026-12-12 — GitHub and embedded-systems continuation

User requested a new GitHub repository containing the prior project and a stronger embedded-systems paper. Connected GitHub account verified as aryaaupa. Selected a private repository for the unpublished work. The current cloud workspace is fresh; prior project files and ZIP are absent. Recovery status is documented rather than presenting a reconstruction as the original archive.

New work is scoped to an auditable embedded firmware/verification extension and a concrete evidence protocol. The old manuscript's claims and numerical results are not silently copied into new evidence. Mathematical and physical validation gates remain relevant. No clinical injury prediction, measured device energy, or publication-readiness claim is made.

## 2026-12-12 — executed embedded extension

Implemented a freestanding integer tilt-difference core with a conditional Gaussian interval and accept/abstain flag. Documented that it requires pre-estimated tilt and externally supplied calibration/noise variances. Eight host unit tests and 1,400 randomized sequence checks pass. An independent integer oracle verifies means/interval arithmetic; input quantization and mean truncation allowances are explicit. No simulated participants or clinical outcomes are implied.

Acquired xPack ARM GNU Toolchain 14.2.1-1.1 and verified its upstream SHA256. Cross-compiled and linked four freestanding ELF harnesses with no unresolved symbols. Cortex-M0+ text sections: mean-only 1088 bytes, interval 1908 bytes. Cortex-M4: mean-only 1188 bytes, interval 1504 bytes. Each build has 40 bytes BSS. These are compiler-derived synthetic-harness results, not peak system RAM, board firmware budgets, execution, timing or energy. Full commands, stack frames, ELF checksums and limitations recorded.

GitHub creation attempt failed with `Resource not accessible by integration (createRepository)`. Asked the user for an empty private repository URL. No successful remote upload is claimed. The previous archive remains unavailable; checksum-validated import is prepared. Local source, new results and CI are ready, with a paper-evidence protocol emphasizing real board measurements, complete-system costs, strong simple baselines and independent orthopedic references.

## 2026-12-13 — user-supplied upload destination

User supplied https://github.com/aryaaupa/wearable-knee-embedded-research . Confirmed repository is public and grants push permission. Existing local source/checkpoint is intact. The prior requested private default is superseded by this specific user-supplied repository; its visibility is preserved. Prepared initial main-branch upload of the available embedded extension, with explicit archive-recovery and paper-status boundaries. The original manuscript archive has not been recovered. Remote commit verification and hosted CI results must be checked before reporting upload/check success.

Automatic approval review initially blocked public disclosure before the push command ran. The user was asked to choose private upload or approve public upload and explicitly answered **Approve public upload**. This resolves the visibility authorization; the repository remains public. No data or original-archive recovery claim is changed by that approval.

## 2026-12-13 — verified GitHub delivery

Pushed initial upload commit d97519692f8cec6f6cc171fc553778af6c487fe5 to main and verified the remote ref and README contents. GitHub Actions run 49175618727 completed successfully for both host verification and ARM compilation/artifact upload. Added a CI badge and corrected the upload status report. This verifies delivery and hosted software checks; no original manuscript archive, physical hardware performance or additional scientific finding is claimed. Existing eight host tests, 1,400 randomized sequences and four target builds remain the executed extension's evidence.

## 2026-12-14 — Nature Biotechnology target and submission audit

User changed intended journal to Nature Biotechnology and attached a 19,927-byte research-protocol text. Downloaded/read the exact attachment; it is not the missing manuscript or checkpoint archive. Preserved original integrity/no-new-participant/no-agent-submission boundaries. No arbitrary molecular-biology pivot or invented findings were introduced to match the journal.

Retrieved official scope, content types, initial/accepted formatting, preparation, editorial process/policies, AI guidance and reporting-summary information. The journal explicitly does not accept presubmission enquiries. Verified prospective Article limits (3,000 main-text words; 150-word abstract; six main display items) and distinguished initial formatting from later production rules. Initial guessed historical routes returned errors; discovered/retrieved canonical routes and preserved the discovery failures. Fixed the HTML extractor to recognize role=main divs as well as main tags, rather than treating empty extraction as successful interpretation.

Checked current artifact source hashes against the recorded host/ARM verification manifest: all matched. Generated a claim/evidence CSV and an automated not-ready assessment. No independent biological/biomechanical validation or original biotechnology advance is established. Rechecked a public CC BY 4.0 walking/running IMU/optical/force metadata/README candidate; did not treat it as an executed validation. Reverified three selected comparator DOIs and an authoritative author repository for the observability paper. One Crossref query was rate-limited; recorded it and used the independent author-repository identity check. A patents feature was correctly excluded as an original-research comparator.

Built a seven-page journal-readiness PDF and editable DOCX, current checklist, conditional cover-letter working text, manuscript structure, evidence-gap protocol and human-declaration record. These are submission-preparation materials, not a completed paper or claim of journal acceptance/readiness. Cached publisher bodies and raw comparator records remain local and excluded from public Git. No editor message, journal account or submission was created. Scientific novelty, relevant capability, independent reference validity and human accountability remain unresolved prerequisites.

## 2026-12-16 — executed clinical literature and independent-data acquisition

Resumed substantive secondary research. Retrieved PubMed records on ACL/wearables (61 search hits, top 50 records) and eight foundational orthopedic papers, plus independently verified public paired-sensor datasets. Zenodo 11522050 returned HTTP 403 for documented access paths; no numerical data obtained or access controls bypassed. Switched to legally downloadable Figshare data. Downloaded and checksum-verified P01 locomotion archive (252,108,693 bytes) and initial bone-mounted dataset files; CC BY 4.0 verified through DataCite. Decoded MATLAB MCOS table storage with SciPy, checked the first right-foot cycle exactly against its raw IK/ID files, confirmed the moment is not mass-normalized and the supplied knee coordinate is negative for flexion. Locked clinical_study/PROTOCOL.md before estimator fitting or held-out outcome inspection. No new participants or injury outcomes.

## 2026-12-16 — completed secondary-analysis checkpoint and critical falsification

All ten locomotion archives and 53 bone-mounted movement files acquired/verified. Primary dataset: 444 right-foot cycles, no numerical exclusions; all ten first-cycle IK/ID targets matched original raw outputs. Executed nested participant-held-out regression/boosting, full nine-design sensing grid, unseen-stair and fixed rotation tests, and participant-max conformal illustration. Large errors and very broad intervals retained; no clinical threshold or favorable-model selection was invented.

Installed OpenSim 4.6 and executed supplied model/virtual sensing: 23 coordinates, 92 muscles, one independent knee coordinate, no ligament element. Restricted mathematical ambiguity and calibration-information computations passed numerical verification. Bone derivative spikes were diagnosed and retained, preventing an ordinary-noise interpretation.

Post-analysis physical consistency check found low fixed-cycle gyro/reference speed-norm correlation. Acquired a second independent public dataset (1.523 GB archive, checksum verified) as a diagnostic control: 491/499 discovered pairs usable, all 25 participants retained, eight length mismatches excluded, mean participant correlation 0.905. The discrepancy's cause remains unresolved. The primary benchmark is explicitly provisional; it is not evidence of physiological sensing limits or clinical estimator accuracy. No test-derived lag correction was applied. Download cache was reclaimed after verification to conserve disk; participant MATs/models, checksums and source scripts remain.

Retrieved 70 DOI-bearing PubMed identities and five exact engineering Crossref identities; created a 22-study comparison matrix and targeted clinical review. Full-text review remains incomplete. Corrected two draft literature attributions during source checking. No new general theorem or biotechnology novelty is claimed.

Exported one fixed held-out ridge fold to a 62-parameter float32 affine C map; 2,000 real held-out input checks passed. Cross-compiled Cortex-M0+ (2180 text/constants bytes) and Cortex-M4 (1304), BSS 128 bytes each; software floating point, synthetic harness only. No board timing, peak RAM, radio or energy measurement. Eight new numerical tests, eight earlier firmware tests and 1,400 sequence checks passed. Added an independent virtual-gyro analytical expectation check.

Generated six main/two supplementary figures in PDF/SVG/450-dpi PNG and working manuscript/supplement in PDF, editable DOCX/LaTeX. Journal-format counts checked. Internal AI-assisted disciplinary review revised the claims; it is not independent human review. Nature Biotechnology scientific readiness is still not established; orthopedic interpretation, reference consistency and an original advance remain critical gates. Prepared substantive ORTHOPEDIC_REVIEW.md and human declaration placeholders. No editor contact, new participants, clinical trial, journal submission or human declarations occurred. Final upload/hash verification is recorded separately after successful delivery.

## 2026-12-16 — verified public delivery

Uploaded scientific payload commit `74ba17ad9388e6584297746c6be0314484f8b249` to the approved public repository. Verified the remote main ref and exact bytes of four key remote artifacts. Both original embedded and new research-artifact GitHub workflows completed successfully; run links and scope are in reports/DELIVERY_RECEIPT.md. Created and corruption-tested a new 7,532,083-byte recovery ZIP with SHA256 `a6df89980c67dcde0e8661507cac4605bca45ed0864cebed10746d52b2a6855b`. Raw data, full texts, credentials and toolchains were excluded. Delivery does not change the not-ready scientific decision or imply a clinical trial, editor contact or submission.
