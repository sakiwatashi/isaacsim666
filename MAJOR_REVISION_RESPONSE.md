# Major Revision Response

Date: 2026-06-22

Manuscript: `THESIS_MANUSCRIPT_DRAFT.md`

Review decision treated as: Major Revision

## Revision Summary

This revision tightens the thesis from a broad RTX Acoustic / UR10 / CH201
story into a defensible simulation-stage methodology paper. The revised framing
is:

> A reproducible RTX Acoustic raw GMO pipeline for robot-mounted ultrasonic
> sensing, with software repeatability evidence and a UR10-CH201 validation
> protocol for future physical work.

The current evidence supports simulation pipeline feasibility. It does not yet
support physical CH201 validation, UR10 articulation accuracy, or waveform-level
equivalence.

## Reviewer Concern To Revision Map

| Reviewer concern | Revision action | Status |
|---|---|---|
| Citation placeholders are not final references | Kept A01-A11 and S01-S02 as candidate/verified-source IDs; manuscript now states final citation verification is still required | partially addressed; citation gate remains |
| Title overstated UR10 and CH201 completion | Changed title to emphasize raw GMO repeatability and UR10-CH201 validation protocol | addressed |
| "Five independent runs" overclaims statistical independence | Replaced with "five fresh-process repeated executions"; added explanation that these are software repeatability checks, not independent physical samples | addressed |
| Feasibility was not predefined | Added explicit feasibility acceptance criteria table in Methodology | addressed |
| GMO feature semantics remain nonphysical | Preserved index-only interpretation and changed language toward "simulation feature response" | addressed |
| CH201 proxy was called validation | Renamed section to "CH201-Oriented Comparison Schema Integrity Check" and clarified it is not CH201 physics validation | addressed |
| PyRoomAcoustics story drifted away from current thesis | Added role statement: PyRoomAcoustics is only a secondary interpretability baseline/project-history artifact | addressed |
| Results need full mean/SD/CV table | Added six-distance, two-signal-way peak value mean/SD/CV table | addressed for peak value; broader feature tables remain optional |
| `validation issues=0` could imply physical validity | Rephrased as "project validator issues=0" and defined it as schema/completeness/segmentation integrity | addressed |
| Method details still missing | Added checklist items for target geometry/material, RTX pulse/ray parameters, warm-up/capture frame, threshold definition, Docker digest, script revision, and CH201 range justification | acknowledged as next work |

## Current Manuscript Status

The manuscript is stronger as a master's thesis draft after this revision, but
it is still not submission-ready for a journal or conference. The remaining
blocking gates are:

1. DOI/arXiv/venue verification for A01-A11.
2. CH201 datasheet and SDK verification.
3. Completion of missing method metadata.
4. Either real CH201/UR10 data or a broader simulation-only factor experiment
   involving material, angle, or occlusion.

## PyRoomAcoustics Decision

Decision: retain as secondary context only.

Rationale: the external `ai-pyroomacoustics-main` project is an interactive
PyRoomAcoustics RIR/RT60/AudioWorklet room-acoustics simulator. It does not
contain UR10, CH201, RTX Acoustic GMO, or ultrasonic ToF measurement evidence.
It can help explain acoustic intuition and project history, but it cannot serve
as ground truth for RTX Acoustic or replace physical CH201 validation.

## Next Recommended Work Package

1. Verify CH201 datasheet and SDK fields.
2. Add a `CH201_REAL_LOGGER_SPEC.md` describing the future hardware logger.
3. Add a method metadata table for target dimensions, materials, sensor config,
   warm-up frames, capture frames, threshold definition, Docker image digest,
   and script revision.
4. Run citation verification for A01-A11 and convert verified sources to
   BibTeX.
