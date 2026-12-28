# Nature Biotechnology Article-style revision

**For expert and author review; not scientifically submission-ready.** The prior manuscript and numerical checkpoints are preserved.

- [Manuscript (Markdown)](manuscript.md), [TeX](manuscript.tex), [supplement](supplementary.md), [conditional cover letter](COVER_LETTER_DRAFT.md), [submission gates](SUBMISSION_GATE.md).
- [Locked exploratory protocol](REFERENCE_STRESS_PROTOCOL.md), [result receipt](reference_stress.json), [participant outcomes](reference_stress_participants.csv), [new figures](figures/).
- [Stress-test code](../scripts/reference_stress.py), [plot and post-hoc ablation source](../scripts/nbt_revision_figures.py), [synthetic tests](../tests/test_reference_stress.py), [manuscript build script](../scripts/build_nbt_revision.py).

Reproduce from the root after Python scientific dependencies and original public data are acquired, checksum-verified and extracted according to the [study instructions](../README.md) and source receipts. The independent original archive is documented in `clinical_study/results/multisensor_download.json`. Raw archives and original recordings are not redistributed.

```sh
python clinical_study/tests/test_reference_stress.py
python clinical_study/scripts/reference_stress.py
python clinical_study/scripts/nbt_revision_figures.py
# Requires Pandoc with citeproc, python-docx and LibreOffice.
python clinical_study/scripts/build_nbt_revision.py
```

The stress-test script generates case-level results in the ignored build directory. Every perturbation is derived from a real recording; cases are not independent participants. The peak-only comparison and participant bootstrap are explicitly post-hoc. The manuscript does not claim a confirmed physical timing problem or validated clinical estimator.
