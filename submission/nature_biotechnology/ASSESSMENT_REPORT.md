---
title: "Nature Biotechnology readiness assessment"
subtitle: "Not a submission-ready manuscript"
date: "14 December 2026"
---


Assessment date: 14 December 2026. Status: **scientific and manuscript prerequisites unresolved; not ready to submit**. This is an assistant-prepared assessment for human review, not an editorial decision by the journal.

## What the journal actually covers

Nature Biotechnology seeks technology and methodology advances relevant to biological and biomedical science, alongside other biotechnology areas. Computational biology is explicitly within its scope. Its listed biosensor interests emphasize biological detection capabilities. A motion-sensing system is not categorically excluded, but describing a device as wearable or biomedical does not by itself establish biotechnology significance. The present project has not demonstrated the broader capability needed to argue this fit. Source: [official aims and scope](https://www.nature.com/nbt/aims).

The journal describes initial editorial assessment in terms of advance, soundness, supporting data/analysis and relevance to its readership. These criteria require a coherent, supported research result; software correctness is only one part of that evidence. Our assessment is that the current code-only extension does not meet those scientific needs. This is not a predicted rejection rate. Source: [editorial process](https://www.nature.com/nbt/submission-guidelines/editorial-process).

The journal's scope includes computational work. Its policies do not establish a universal requirement for a new wet-laboratory experiment, human trial or tissue-force measurement. Public-data-only research could be appropriate if it demonstrates an original, sufficiently relevant capability with the right validation. No claim is made that complying with the user's no-new-participant constraint makes acceptance impossible. Equally, no computational benchmark is assumed to qualify merely because it uses a biological application.

## What is actually available

The current repository contains a small integer core operating on already estimated, unwrapped segment tilts, conditional uncertainty arithmetic and an accept/abstain flag. Available evidence includes eight host unit tests, 1,400 randomized arithmetic-reference sequences and four freestanding ARM compilation builds. The recorded Cortex-M0+ text sections are 1,088 bytes for mean-only and 1,908 bytes for the interval version; Cortex-M4 sections are 1,188 and 1,504 bytes respectively. Each harness has 40 bytes BSS. These are linked section measurements from a compiler, not target execution, complete system RAM or energy measurements.

The code requires external noise/calibration assumptions. It does not estimate anatomical calibration from raw IMUs, derive knee loading, measure ACL forces or validate a clinical risk predictor. Host arithmetic sequences are not human participants or independently labelled biomechanical movements. GitHub CI verifies software checks and compilation, not biological or clinical performance. Evidence: results/host_validation.json, results/target_compilation.json, reports/TARGET_COMPILATION.md and the linked source hashes in the generated readiness audit.

The original feasibility manuscript PDF/DOCX/LaTeX, its supplement and previous bibliography/results are not present in this workspace or repository. The attached Pasted text.txt is a 19,927-byte project protocol; its identity and classification are recorded in input_audit.json. It retains the instruction against submitting or making human declarations. The newest journal request supersedes its earlier Communications Engineering target but does not supply the missing manuscript or experimental evidence.

## Originality and comparison

Sparse physics-aware reconstruction already has direct precedents: Physical Inertial Poser (PIP), DOI [10.1109/CVPR52688.2022.01282](https://doi.org/10.1109/CVPR52688.2022.01282), and sparse gait configuration/kinetics comparisons, DOI [10.3389/fbioe.2025.1507162](https://doi.org/10.3389/fbioe.2025.1507162). Formal inertial kinematic-chain observability also precedes this project; the author repository verifies the paper and published DOI [10.1016/j.conengprac.2022.105206](https://arxiv.org/abs/2102.02675). These are targeted comparisons, not a completed systematic review or proof that no new gap can exist. A general combination of sparse sensors, physics, calibration and embedded code cannot be claimed new without a deeper distinction.

An illustrative Nature Biotechnology Article, [Wearable materials with embedded synthetic biology sensors for biomolecule detection](https://doi.org/10.1038/s41587-021-00950-3), develops an experimentally supported biological detection capability. It is a scope illustration, not the closest methodological competitor or a mandatory experimental recipe for this project. Its existence does not prove that molecular sensing is the only acceptable route. Crossref discovery also returned a patents feature on wearable healthcare; the publisher identifies it as Patents, so it is not used as an original-research benchmark. Bibliographic identity and publication type were checked rather than inferred from search ranking.

The current mean/variance arithmetic and conditional threshold are established techniques. We have not demonstrated an original estimator, a new biological insight, broad validated resource utility or superiority over a simple analytic baseline. An error floor under a supplied random-calibration model is conditional on that model; it is not automatically a universal fundamental limit.

## Submission route and format

An Article would be the prospective primary-research format if a substantial result is established. Current guidance gives up to 3,000 main-text words, a maximum 150-word unreferenced abstract and up to six main figures/tables, with around 50 references as a recommendation. The introduction has no section heading; Results and Online Methods use topical subheadings; Discussion has no subheadings. A Resource requires a broadly useful large dataset, which the current package does not provide. A Brief Communication is shorter but still requires high quality and broad interest; it is not a route around missing scientific evidence. Source: [content types](https://www.nature.com/nbt/content).

Initial submissions need not have specialized journal styling and may be PDF, Word or TeX/LaTeX; TeX submissions should include a compiled PDF. Manuscript, Methods, relevant figures and a cover letter are the core files; supplementary information is optional. Accepted-paper production requirements are a later stage and should not be confused with the initial upload rules. Formatting is therefore not the principal barrier. Sources: [initial formatting](https://www.nature.com/nbt/submission-guidelines/initial-formatting), [preparing materials](https://www.nature.com/nbt/submission-guidelines/preparing-your-submission), [accepted-paper formatting](https://www.nature.com/nbt/submission-guidelines/aip-and-formatting).

Nature Biotechnology explicitly does not accept presubmission enquiries. We have not prepared or sent an enquiry as an alternate submission route. Source: [presubmission policy](https://www.nature.com/nbt/submission-guidelines/presubmission-enquiries).

## Work that must precede a defensible manuscript

First, recover or rebuild a complete evidence-linked manuscript from actual outputs. Second, establish a specific original biotechnology/biomedical method claim and distinguish it from the closest prior work. Third, execute independent validation for the selected biomechanical outputs with legally accessible public data and a model that actually represents those outputs. Fourth, test conventional and calibration-aware baselines fairly, with participant-level separation and robust uncertainty evaluation. Fifth, add target execution or an explicitly validated computational resource model for any device-performance claim retained. Direct tissue-load or clinical-outcome claims require their own reference evidence; they cannot be manufactured from joint-angle estimates.

These steps are substantive scientific work, not missing cover-letter phrasing. Additional simulations should be launched only after an outcome/reference/novelty question passes a documented gate. The present assessment stops short of inventing an Article to satisfy a journal name. The evidence-gaps file identifies a bounded public-data route, its falsification tests and the point at which human scientific judgement is required.

## Human accountability and final boundary

Human authors must verify interpretation, authorship and actual CRediT roles, affiliations, data rights, ethics/secondary-use status, related submissions, funding and conflicts. No names, approvals, no-conflict declarations or originality attestations are inferred. AI assistance must be described accurately; language-only disclosure would understate the assistant's coding, analytical and drafting roles. The journal's author guidance and current Nature Portfolio AI policy retain human accountability and do not permit an LLM author. Sources: [preparing materials](https://www.nature.com/nbt/submission-guidelines/preparing-your-submission), [AI policy](https://www.nature.com/nature-portfolio/editorial-policies/ai).

No submission-ready status, journal account, editor contact, presubmission enquiry or formal submission has been made. The attached research instructions explicitly reserve submission and human declarations. A complete-looking document would not resolve the missing evidence; this package records what is ready, what is absent and what would have to change.

\newpage

# Recorded compiler evidence

Four target builds from actual stored outputs. Sizes are sections in a freestanding synthetic harness, not complete wearable memory or timing/energy measurements.

| CPU | Build | Text bytes | Data bytes | BSS bytes |
|---|---|---|---|---|
| cortex-m0plus | mean_only | 1088 | 0 | 40 |
| cortex-m0plus | conditional_interval | 1908 | 0 | 40 |
| cortex-m4 | mean_only | 1188 | 0 | 40 |
| cortex-m4 | conditional_interval | 1504 | 0 | 40 |

Recorded sources match their verification manifest: True. Host test count 8; randomized arithmetic sequences 1400. These are software units, not participants or biological validation.

\newpage

# Verified Nature Biotechnology checklist

Verified against official pages retrieved 14 December 2026. Recheck at actual submission because journal requirements can change. [Content types](https://www.nature.com/nbt/content), [initial formatting](https://www.nature.com/nbt/submission-guidelines/initial-formatting), [required materials](https://www.nature.com/nbt/submission-guidelines/preparing-your-submission), [editorial policies](https://www.nature.com/nbt/editorial-policies).

## Scientific prerequisites — presently open

- [ ] A complete manuscript and underlying evidence available for review.
- [ ] Substantial original biotechnology-relevant advance with a defensible readership case.
- [ ] Closest competing methods reviewed; specific contribution demonstrated rather than assumed.
- [ ] Independent reference validation for every biomechanical output claimed.
- [ ] Appropriate anatomical/loading model and explicit uncertainty/identifiability assumptions.
- [ ] Fair conventional baselines, participant-separated tuning/testing and unit-correct statistics.
- [ ] Actual target execution/validated resource evidence for hardware performance claims retained.
- [ ] No unsupported ACL-force, injury prediction, diagnosis or return-to-sport assertion.
- [ ] Human scientific and orthopedic review of methods/results/interpretation.

## Prospective Article format

- [ ] Main text at or below 3,000 words excluding abstract, Methods, references and legends.
- [ ] Unreferenced abstract at or below 150 words.
- [ ] At most six main display items (figures plus tables).
- [ ] Introduction without a heading; Results, Discussion, Online Methods.
- [ ] Results and Online Methods use topical subheadings; Discussion has no subheadings.
- [ ] Reference recommendation approximately 50; all cited works verified.
- [ ] Every quantitative figure derived from shared verified outputs, with units, sample units and uncertainty definitions.
- [ ] Data/source/code records and relevant supplementary content linked to claims.

These format numbers describe Article guidance, not evidence that this study qualifies. Brief Communication has a three-sentence abstract of up to 70 words, a title limit of 10 words/90 characters, 1,000–1,500 total words including references/legends, up to two display items and roughly 20 references. It still needs high quality and broad interest. A Resource requires broadly useful substantial data; a small firmware archive is not such a dataset.

## Initial upload files

- [ ] Manuscript file with Methods and relevant figures/Extended Data.
- [ ] Names/affiliations of co-authors, with double-anonymized placement handled if chosen.
- [ ] Cover letter: supported significance, journal fit, related manuscripts and any actual prior editor discussions.
- [ ] Optional relevant supplementary information; do not pad with unrelated material.
- [ ] Compiled PDF accompanying TeX/LaTeX if used. PDF/Word/TeX accepted initially; special house styling is not required at this stage.
- [ ] If Extended Data are used, no more than ten display items, each relevant and cited.

## Policy and human declarations

- [ ] Actual authors, affiliations and contributions approved by the people concerned.
- [ ] Data permissions/licences and institutional secondary-use ethics determination checked.
- [ ] Accurate funding and competing-interest statements from human authors.
- [ ] Related manuscripts/preprints/submissions disclosed accurately; no false exclusivity declaration.
- [ ] AI assistance described in Methods or an appropriate section; no AI author.
- [ ] Data/code availability statements match actual archival access and permissions.
- [ ] Reporting Summary and central-software submission information prepared as applicable. The editorial office states it requests relevant forms before peer review; do not confuse these with a universal initial-upload checklist.
- [ ] ORCID requirements addressed at the requested stage; corresponding-author linking is requested before final acceptance.
- [ ] Final human approval of all submission statements and intended publication route/costs.

## After acceptance in principle — later, not an initial barrier

- [ ] Production Word/TeX files (final PDF-only submissions are not accepted).
- [ ] Numbered, in-order references; final TeX contains reference text as requested.
- [ ] Figures meet final image/size/accessibility/source-data requirements (minimum 300 dpi for appropriate panels, maximum 180 mm width under current guidance).
- [ ] Relevant supplementary text/figures/data assembled in accepted formats.

## Route boundary

- [x] Official journal guidance retrieved and source hashes recorded.
- [x] No presubmission-enquiry draft or editor contact: the journal does not accept presubmission enquiries.
- [x] No agent-side submission or human declarations made.
- [ ] Scientific and manuscript readiness established. **Not currently checked.**
