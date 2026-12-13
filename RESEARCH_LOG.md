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
