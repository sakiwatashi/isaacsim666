# ARS Thesis Pipeline For Isaac RTX Acoustic + UR10 + CH201

## Material Passport

- project_id: `isaac_acoustic_research`
- pipeline_source: Academic Research Suite for Codex, applied manually in this
  repository
- current_stage: Stage 2 revision, manuscript draft exists and is undergoing
  major-revision tightening after external-style review
- thesis_topic: UR10-mounted ultrasonic sensing with Isaac Sim 6.0 RTX Acoustic
  simulation and CH201 real ToF baseline
- primary_data_roots:
  - `outputs/repeatability_raw_gmo`
  - `outputs/ur10_ee_raw_gmo`
  - `outputs/ch201_sim_proxy`
- audit_roots:
  - `METHODOLOGY_AUDIT.md`
  - `outputs/analysis_audit_legacy_selection`
  - `outputs/analysis_2b_dense_audit_legacy_selection`
- claim_policy:
  - distinguish verified facts, observations, inferences, and unverified items
  - do not claim physical time-of-arrival from sample indices
  - do not treat CH201 as raw waveform ground truth
  - do not treat PyRoomAcoustics as RTX Acoustic ground truth

## Candidate Research Question

How can Isaac Sim 6.0 RTX Acoustic GenericModelOutput be used to build a
reproducible simulation pipeline for UR10 end-effector ultrasonic sensing, and
how should its feature-level outputs be compared with a real CH201 ToF
ultrasonic baseline without making unsupported waveform-equivalence claims?

## Sub-Questions

1. What is the actual structure of RTX Acoustic GenericModelOutput for the
   tested ultrasonic setup, including signal-way segmentation and metadata?
2. How repeatable are raw GMO-derived features across six controlled target
   distances when each run uses a fresh Isaac Sim process?
3. Can a UR10 end-effector sensor scene produce the same kind of raw GMO data
   while recording robot/sensor/target geometry needed for sim-to-real work?
4. What task-level comparison schema is appropriate for CH201 real ToF outputs
   given that CH201 is not a raw waveform sensor?
5. Which claims are supported by the current simulation data, and which require
   the future physical CH201/UR10 experiment?

## FINER Assessment

- feasible: 8/10
- interesting: 8/10
- novel: 7/10
- ethical: 9/10
- relevant: 8/10

Main feasibility risk: physical CH201 acquisition and UR10 mounting are not yet
completed. The simulation and analysis pipeline is already in a reproducible
state.

## Thesis Contribution Boundary

Supported contribution:

- a reproducible RTX Acoustic raw GMO capture and repeatability pipeline
- a fixed-pose UR10-context simulation protocol for ultrasonic sensing
- a CH201-aligned ToF comparison schema and simulation-derived proxy table
- a methodology audit that prevents unsupported timing and waveform claims

Not supported:

- physical validation of RTX Acoustic as ground truth
- waveform-level equivalence between RTX Acoustic and CH201
- physical time-of-arrival from `peak_index`, `first_threshold_index`, or
  `sample_index`
- general audible room-acoustics claims

## Evidence Ledger

| Claim class | Claim | Current support | Status |
|---|---|---|---|
| Verified fact | Formal raw GMO repeatability data exists for 6 distances x 5 repeats. | `outputs/repeatability_raw_gmo`, validation `issues=0` | supported |
| Verified fact | Formal repeatability features include two signal ways and 60 feature rows. | `REPEATABILITY_REPORT.md`, `repeatability_summary.csv` | supported |
| Verified fact | UR10 end-effector formal repeatability data exists for 6 distances x 5 repeats. | `outputs/ur10_ee_raw_gmo`, `UR10_EE_REPEATABILITY_REPORT.md` | supported |
| Verified fact | CH201-oriented proxy outputs exist with 60 feature rows after regeneration from formal UR10 outputs. | `outputs/ch201_sim_proxy` | supported as schema/integrity evidence |
| Implemented protocol | UR10-context repeatability pipeline completed for 6 distances x 5 fresh-process repeated executions. | `scripts/run_ur10_ee_acoustic_pipeline.sh`, `scripts/analyze_ur10_ee_repeatability.py`, project validator `issues=0` | supported as software repeatability |
| Observation | Some signal ways show different distance-feature trends. | CH201 proxy and repeatability figures after audit | supported |
| Inference | RTX Acoustic features are geometry- and scene-dependent in this setup. | repeatability and pilot outputs | cautious |
| Unverified | Real CH201 distance error and valid echo rate on UR10. | physical experiment not yet run | pending |
| Unverified | Sensor-to-flange transform of the physical CH201 mount. | not measured yet | pending |
| Rejected claim | CH201 raw waveform validates RTX Acoustic GMO waveform. | CH201 is ToF baseline | not allowed |
| Rejected claim | GMO peak index is physical time-of-arrival. | sample duration unavailable/unverified | not allowed |

## ARS Stage Plan

### Stage 1: Research And Method Framing

Deliverables:

- final research question and sub-questions
- related-work map for RTX sensors, ultrasonic ToF, robot active sensing, and
  sim-to-real validation
- methodology blueprint separating simulation, proxy, and physical experiment

Immediate tasks:

- search and verify current Isaac Sim RTX Acoustic documentation
- collect CH201 official datasheet/application references
- collect UR10/robot ultrasonic sensing references
- build a `LITERATURE_MATRIX.md` with citation status and relevance

### Stage 1.5: Experiment Provenance Gate

Deliverables:

- experiment provenance table
- figure/table traceability table
- claim-to-data ledger

Current files:

- `METHODOLOGY_AUDIT.md`
- this file

Required before drafting:

- every thesis figure must name the generating script and source CSV
- every quantitative claim must link to a CSV/report path
- legacy 639/1 pilot outputs must be labeled as pilot history

### Stage 2: Paper Architecture And Draft

Recommended thesis chapter structure:

1. Introduction
2. Background And Related Work
3. System And Methodology
4. RTX Acoustic Raw GMO Repeatability Experiment
5. UR10 End-Effector Simulation And CH201 Baseline Design
6. Results And Methodology Audit
7. Physical CH201/UR10 Experiment, once data exists
8. Discussion, Limitations, And Future Work
9. Conclusion

Do not draft final claims for Chapter 7 until physical CH201 data exists.

### Stage 2.5: Integrity Gate

Blocking checks:

- no unsupported physical ToF claims from GMO indices
- no waveform-equivalence claims
- no PyRoomAcoustics ground-truth framing
- no "independent sample" language for deterministic repeated simulator runs
- no "CH201 validation" language before real CH201 measurements exist
- all figures regenerated from corrected pipelines
- raw data, summaries, validation reports, and scripts are traceable
- physical experiment claims separated from simulation-only claims

### Stage 2.6: Major Revision Gate

External-style review on 2026-06-22 identified these required revisions:

- citation placeholders remain an academic-integrity gate
- title and abstract must not overstate UR10 or CH201 completion
- five repeated executions must be described as software repeatability, not
  independent statistical replication
- feasibility must be defined through explicit acceptance criteria
- GMO index/amplitude behavior must be described as simulation feature response,
  not ranging behavior
- PyRoomAcoustics must be either secondary interpretability baseline or removed
  from the main thesis story

Current revision decision: PyRoomAcoustics is retained only as a secondary
interpretability baseline and project-history artifact. The main manuscript
focus remains RTX Acoustic raw GMO repeatability plus the UR10-CH201 validation
protocol.

### Stage 3: Reviewer Simulation

Review perspectives to run before final thesis writing:

- methodology reviewer: signal-way segmentation, repeatability, CH201 proxy
- robotics reviewer: UR10 mount realism and physical protocol
- acoustics reviewer: ultrasonic sensing assumptions and ToF limitations
- statistics reviewer: repeatability, deterministic outputs, CV interpretation
- devil's advocate: whether the thesis overclaims sim-to-real validity

### Stage 4: Revision

Use reviewer findings to revise:

- claim language
- figure selection
- experiment scope
- physical CH201 protocol
- limitations section

### Stage 4.5: Final Integrity Gate

Before submission:

- verify citations
- verify every figure/table from source CSV
- verify no file path points to stale legacy outputs as formal evidence
- rerun validation reports
- record hardware/software versions and CH201 firmware/library version

## Next Concrete Work Package

1. Verify DOI/arXiv/venue metadata for A01-A11 before final citation use.
2. Obtain CH201 datasheet and SDK documentation to confirm range, interface,
   output fields, and whether confidence/signal-strength fields are available.
3. Add real CH201 acquisition schema and logger placeholder after hardware
   interface details are available.
4. Expand the literature matrix with peer-reviewed robotics simulation,
   ultrasonic ToF sensing, sim-to-real validation, and repeatability sources.
5. Draft the physical CH201/UR10 data acquisition plan and logger after
   hardware interface details are available.
