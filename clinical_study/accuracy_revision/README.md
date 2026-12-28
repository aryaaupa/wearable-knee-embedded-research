# Independent optical-reference accuracy revision

**Expert-review manuscript, not clinical validation or a submission-ready Nature Biotechnology claim.**

- [Manuscript PDF](manuscript.pdf), [Word](manuscript.docx), [source](manuscript.md).
- [Supplement PDF](supplementary.pdf), [Word](supplementary.docx), [source](supplementary.md).
- [Exploratory protocol](PROTOCOL.md), [primary held-out results](tuk_accuracy.json), [paired secondary comparisons](secondary_summary.json), [participant errors](tuk_heldout_participant_rmse.csv), [source audit](original_source_audit.csv), [embedded host verification](embedded/dual_ridge_receipt.json).

The original 22–23° result is **not corrected**. All 90 original source IK tables match uniquely, nominal left/right overlap matches exactly, and optical marker/IK angular speeds agree (participant-average r=0.987); recorded gyro speed does not. The absolute cause is unresolved. On the separate TUK dataset, identical-support 12-person held-out tests favor calibrated dual-sensor architecture; hybrid mean participant RMSE 4.645° (95% interval 3.842–5.775°). Hybrid advantage over calibrated dual boosting is uncertain. The compact affine C comparator achieves 6.03°; host arithmetic verification is not measured MCU latency or power.

## Reproduce

Follow [the prior source instructions](../README.md) for the original public locomotion data in `data/locomotion/P01.zip` etc. and extracted participant directories. Acquire the independent [TUK dataset (CC BY 4.0)](https://doi.org/10.5281/zenodo.10253111) from its [documented HDF5 archive URL](https://zenodo.org/api/records/10253111/files/HDF5_6_min_walking_test.zip/content). Place the archive at `data/tuk/HDF5_6_min_walking_test.zip` without extracting it. Verified 1,335,473,894 bytes, MD5 `f086c39d38bce8bd165b7c19cd7f9e95` and SHA-256 `5ad7f54d286a5ddd2bc875454b9959a15e9affa027a0acb30763b06704722919`. Original archives are excluded from Git. All source credits are in the manuscript. Derived metrics are not additional subjects or new data collection.

From the repository root with the study requirements installed (including h5py and OpenSim; GCC for the host C check; Pandoc, python-docx and LibreOffice for review documents):

```sh
python clinical_study/tests/test_dual_imu_accuracy.py
python clinical_study/scripts/source_accuracy_audit.py
python clinical_study/scripts/dual_imu_accuracy.py
python clinical_study/scripts/dual_ridge_export.py
python clinical_study/scripts/accuracy_revision_figures.py
python clinical_study/scripts/build_accuracy_revision.py
```

The reference is a signed sagittal projection from optical segment poses, not full 3D joint kinematics. The optical calibration comparators are explicitly oracle diagnostics. All tested methods are reported, with 13 development and 12 held-out people and no claims that the 4.645° value falsifies the original error or demonstrates clinical efficacy. The analysis plan was locked in the local history before held-out evaluation; it is not a prospectively registered clinical protocol.
