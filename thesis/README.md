# Thesis Materials

Date: 2026-06-23
Project: `isaac_acoustic_research`

This folder collects thesis-ready support material for the Isaac Sim RTX Acoustic + UR10 + CH201 project. It does not replace the root manuscript files. The root files remain the working project record; this folder is a curated thesis package.

## Contents

| File | Purpose |
|---|---|
| `ARS_SKILL_EVALUATION.md` | Evaluation of the local `academic-research-suite` / upstream `academic-research-skills` package for this thesis workflow. |
| `LITERATURE_SUPPLEMENT_2026-06-23.md` | Supplementary literature search and source-screening report. |
| `CLAIM_SOURCE_MAP.md` | Claim-by-claim mapping of thesis assertions to sources and local evidence. |
| `MANUSCRIPT_INSERTS.md` | Draft-ready paragraphs and section replacements for the current manuscript. |
| `EXPERIMENT_4_RTX_PRA_INTEGRATION_PLAN.md` | Formal plan for integrating the external PyRoomAcoustics app into Experiment 4 cross-model characterization. |
| `references_candidate.bib` | Candidate BibTeX entries for verified official sources and arXiv/candidate academic sources. |

## How To Use

1. Start with `CLAIM_SOURCE_MAP.md` before editing the manuscript. It tells which claims are safe, which are only candidate-supported, and which remain blocked.
2. Use `MANUSCRIPT_INSERTS.md` as a source of replacement paragraphs for `THESIS_MANUSCRIPT_DRAFT.md`.
3. Use `references_candidate.bib` only as a working bibliography. Do not treat every entry as final submission-ready.
4. Before final submission, run a full citation integrity pass: verify DOI/arXiv/venue metadata, check each citation context, and remove candidate sources that cannot support the exact claim.

## Current Evidence Boundary

The current thesis is still simulation-only. The strongest defensible contribution is a reproducible RTX Acoustic raw GMO pipeline, UR10 fixed-pose geometry recording, CH201-oriented task-level comparison schema, and a future CH201/UR10 validation protocol. Physical CH201 validation, waveform equivalence, and physical time-of-arrival from GMO sample indices remain unsupported.
