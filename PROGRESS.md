# Progress Log

## 2026-06-23 CH201 Real Logger Spec

- Added `CH201_REAL_LOGGER_SPEC.md` as the formal contract for the future
  UR10-mounted CH201 real-data logger.
- Kept the CH201 role bounded to a processed ultrasonic ToF baseline, not raw
  waveform ground truth for RTX Acoustic GMO.
- Recorded current official product-page support: CH201/EV_MOD_CH201-00-01
  product path, I2C planning interface, 0-5 m product-page range framing,
  1.26 x 3.50 x 3.50 mm package listing, 45 deg EV_MOD module framing, a
  datasheet link, and a login-gated SmartSonic CH201 software download.
- Marked datasheet wording, SDK API fields, signal strength/confidence
  availability, timestamp semantics, and raw waveform availability as
  unverified until the official documents or hardware stack are inspected.
- Linked `CH201_SIMULATION_ALIGNMENT.md` to the new detailed logger contract.

## 2026-06-20 Phase 1-2 Audit And Recorder Hardening

- Read `README.md`, `PILOT_REPORT.md`, `RUNBOOK.md`, `/home/lab109/下載/DGX_CODEX_HANDOFF.md`, current scripts, and existing CSV/correlation outputs.
- Located official Isaac Sim example in the container:
  `/isaac-sim/standalone_examples/api/isaacsim.sensors.experimental.rtx/inspect_acoustic_gmo.py`.
- Confirmed official acoustic GMO field meanings:
  - `x`: transmitter sensor mount ID
  - `y`: receiver sensor mount ID
  - `z`: channel ID
  - `scalar`: amplitude sample value
- Confirmed official acoustic auxiliary data fields from docs/tests:
  - `numSgws`
  - `numSamplesPerSgw`
  - `timeOffsetNs`
  - `frameStart.timestampNs`
  - `frameEnd.timestampNs`
- Important methodology finding:
  - Acoustic GMO must be segmented by `numSamplesPerSgw`.
  - Grouping every sample by its own `x/y/z` produced an invalid 639/1 split in the first smoke test.
  - Recorder was corrected to use signal-way boundaries and the boundary element `x/y/z` as signal-way metadata.
- Added formal repeatability scripts:
  - `scripts/experiment_1_repeatability_capture.py`
  - `scripts/analyze_repeatability.py`
  - `scripts/run_repeatability_pipeline.sh`
  - `Makefile`
- Smoke tests:
  - `repeatability_smoke` exposed the invalid 639/1 grouping issue.
  - `repeatability_smoke_v2` passed after fixing signal-way segmentation.
- `repeatability_smoke_v2` verified output:
  - `numElements = 640`
  - `numSgws = 2`
  - `numSamplesPerSgw = 320`
  - two signal ways, each with 320 samples
  - no verified `sample_duration_ns`; `sample_index` remains an array index, not physical time-of-arrival.
- Analysis smoke test passed:
  - `feature_rows = 2`
  - `stats_rows = 16`
  - validation issues = 0 for the single smoke run.

Next: run the formal 6 distances x 5 repeats pipeline into `outputs/repeatability_raw_gmo`.

## 2026-06-20 Formal 6x5 Repeatability Run

- Ran the single-entry pipeline:
  - `./scripts/run_repeatability_pipeline.sh`
- Formal capture completed in fresh Isaac Sim 6.0 containers for every planned distance/run pair:
  - distances: `0.5`, `1.0`, `1.5`, `2.0`, `2.5`, `3.0` m
  - repeats: `repeat_001` through `repeat_005`
- Final output counts:
  - raw CSV files: 30
  - per-run summary CSV files: 30
  - saved scene files: 30
  - feature rows: 60 plus header
  - repeatability statistics rows: 96 plus header
  - validation issues: 0
- Generated outputs:
  - `outputs/repeatability_raw_gmo/features/repeatability_features.csv`
  - `outputs/repeatability_raw_gmo/repeatability_summary.csv`
  - `outputs/repeatability_raw_gmo/validation/validation_report.txt`
  - `outputs/repeatability_raw_gmo/figures/peak_amplitude_by_distance.png`
  - `outputs/repeatability_raw_gmo/figures/amp_mean_by_distance.png`
  - `outputs/repeatability_raw_gmo/figures/first_threshold_index_by_distance.png`
  - `outputs/repeatability_raw_gmo/figures/cv_by_feature_distance.png`
  - `REPEATABILITY_REPORT.md`
- Validation report contents:
  - `issues=0`
  - `feature_rows=60`
  - `stats_rows=96`
- Methodology status:
  - `sample_index`, `peak_index`, and `first_threshold_index` remain array indices.
  - `sample_duration_ns` and physical sample time remain unavailable/unverified in the captured metadata.
  - `timeOffsetNs` is recorded as the available signal-way offset metadata.
  - Acoustic GMO `scalar` is treated as amplitude sample value; `x/y/z` are treated as transmitter ID, receiver ID, and channel ID per Isaac Sim acoustic GMO documentation/example.
- Result observation:
  - all runs produced non-empty 640-element GMO output with two 320-sample signal ways.
  - repeated runs are extremely stable but not byte-identical; checksum counts are 5 for each distance/signal-way group inspected by the analyzer.
  - first threshold indices are stable across repeats for each distance/signal-way group in the generated statistics.
- Claim audit:
  - no physical time-of-arrival claim is made from `peak_index` or threshold index.
  - RTX Acoustic is described as an ultrasonic robot sensing simulator in this context, not a general audible room-acoustics engine.
  - PyRoomAcoustics is not used as RTX Acoustic ground truth.
  - no waveform-level equivalence claim is made.

## 2026-06-21 UR10 End-Effector Acoustic Pilot

- User confirmed the real robot is a UR10 and that the ultrasonic sensor should be mounted at the end effector.
- Added Isaac Sim UR10 asset preparation:
  - converted the built-in Isaac Sim 6.0 UR10 URDF to project-local USD
  - generated `assets/ur10/ur10/ur10.usda`
  - asset payload size: about 6.7 MB
- Added UR10 end-effector acoustic capture pipeline:
  - `scripts/experiment_4_ur10_ee_acoustic_capture.py`
  - `scripts/run_ur10_ee_acoustic_pipeline.sh`
  - `Makefile` target `ur10-ee-acoustic`
- Method design:
  - UR10 is treated as a repeatable sensor positioning platform, not as a control-theory contribution.
  - First pilot uses a fixed flange/sensor pose and records the pose metadata required for later real UR10 alignment.
  - The acoustic sensor mount is modeled at the end effector with `sensor_mount_offset = (0.08, 0.0, 0.0)` m.
  - Sensor forward axis is `+X`; target is placed along that axis.
  - Joint positions are recorded as protocol metadata, but this first pilot does not yet solve IK or drive the articulation.
- Smoke test:
  - command: `env DISTANCES=1.0 RUN_IDS=smoke_001 BATCH_ID=ur10_ee_smoke_v1 ./scripts/run_ur10_ee_acoustic_pipeline.sh`
  - result: valid GMO at frame 0
  - `numElements = 640`
  - `numSgws = 2`
  - `numSamplesPerSgw = 320`
  - output scene contains UR10 articulation, `ur10_ee_acoustic_mount`, and research metadata.
- Pilot sweep:
  - command: `env BATCH_ID=ur10_ee_pilot_v1 RUN_IDS=pilot_001 ./scripts/run_ur10_ee_acoustic_pipeline.sh`
  - distances: `0.5`, `1.0`, `1.5`, `2.0`, `2.5`, `3.0` m
  - each distance used a fresh Isaac Sim 6.0 container/process.
- Pilot output counts:
  - raw CSV files for pilot sweep: 6
  - summary CSV files for pilot sweep: 6
  - scene USDA files for pilot sweep: 6
  - each pilot raw CSV has 641 lines: header plus 640 samples.
  - each pilot summary CSV has 3 lines: header plus 2 signal-way rows.
  - `outputs/ur10_ee_raw_gmo` size: about 2.7 MB
  - `scenes/ur10_ee_raw_gmo` size including smoke plus pilot scenes: about 160 MB
- Representative pilot summary rows:
  - signal way 0:
    - 0.5 m peak: 109.67537689208984 at index 6
    - 1.0 m peak: 323.4268798828125 at index 192
    - 1.5 m peak: 323.4267578125 at index 192
    - 2.0 m peak: 323.4268798828125 at index 192
    - 2.5 m peak: 323.42669677734375 at index 192
    - 3.0 m peak: 323.4268798828125 at index 192
  - signal way 1:
    - 0.5 m peak: 17.436925888061523 at index 10
    - 1.0 m peak: 664.3264770507812 at index 190
    - 1.5 m peak: 1069.8265380859375 at index 190
    - 2.0 m peak: 1278.230224609375 at index 190
    - 2.5 m peak: 1381.5283203125 at index 190
    - 3.0 m peak: 1574.5374755859375 at index 190
- Methodology caveats:
  - This is not yet a physically calibrated UR10 TCP-to-sensor model.
  - This is not yet a real UR10 measurement comparison.
  - `peak_index` remains an array index, not physical time-of-arrival.
  - `sample_duration_ns` remains unavailable/unverified.
  - The next real-world step is to measure the physical end-effector sensor mount transform and define the real data acquisition schema.

## 2026-06-22 CH201 ToF Baseline Alignment

- Physical sensor direction selected:
  - TDK InvenSense `EV_MOD_CH201-00-01` / CH201 module
  - role: real UR10-mounted ultrasonic ToF baseline
  - not treated as raw waveform ground truth for RTX Acoustic GMO
- Added a CH201-oriented simulation proxy analysis layer:
  - `scripts/analyze_ch201_sim_proxy.py`
  - `Makefile` target: `make ch201-sim-proxy`
  - documentation: `CH201_SIMULATION_ALIGNMENT.md`
- Method design:
  - `sim_proxy_distance_m` is copied from known Isaac scene geometry.
  - `sim_proxy_distance_m` is not inferred from `peak_index`, `abs_peak_index`, or `first_threshold_index`.
  - GMO peak, threshold index, energy, and checksum are retained as simulation features only.
  - The proxy output is intended for later comparison with real CH201 distance error, valid echo rate, and repeatability.
- Planned outputs:
  - `outputs/ch201_sim_proxy/features/ch201_sim_proxy_features.csv`
  - `outputs/ch201_sim_proxy/ch201_sim_proxy_summary.csv`
  - `outputs/ch201_sim_proxy/schemas/ch201_real_measurement_template.csv`
  - `outputs/ch201_sim_proxy/CH201_SIM_PROXY_REPORT.md`
  - `outputs/ch201_sim_proxy/validation/validation_report.txt`
- Implementation/verification:
  - direct host `py_compile` failed because `scripts/__pycache__` is not writable by the host user; compile check was rerun inside the Isaac container as UID `1234:1234` and passed.
  - added `scripts/run_ch201_sim_proxy.sh` so the Makefile target runs with the same container-owned file model as the Isaac outputs.
  - ran `make ch201-sim-proxy`.
  - validation report:
    - `issues=0`
    - `feature_rows=12`
    - `stats_rows=84`
  - generated figures:
    - `sim_abs_peak_by_distance.png`
    - `sim_energy_by_distance.png`
    - `sim_first_threshold_index_by_distance.png`
  - checked CSV contents:
    - six UR10 pilot distances are represented.
    - two signal ways per distance are represented.
    - `sim_proxy_distance_m` equals the known scene distance by construction.
    - `physical_time_s_available=False` because sample duration remains unavailable/unverified.
- Plot audit:
  - The first CH201 proxy figures plotted only `signal_way_index=0`.
  - Signal way 0 has a near-step profile: 0.5 m differs, while 1.0-3.0 m is almost flat for the plotted features.
  - This made the three figures visually similar even though they used different metrics.
  - Updated `scripts/analyze_ch201_sim_proxy.py` so each figure plots both signal way 0 and signal way 1 with a legend.
  - Regenerated `outputs/ch201_sim_proxy`; validation remains `issues=0`, `feature_rows=12`, `stats_rows=84`.

## 2026-06-22 Methodology And Plot Audit

- Per user observation, audited the project for errors similar to the CH201
  figures originally showing only one signal way.
- Added `METHODOLOGY_AUDIT.md`.
- Fixed formal repeatability analysis:
  - `scripts/analyze_repeatability.py` no longer filters figures/report rows to
    only `receiver_id=0`, `channel_id=0`, `signal_way_index=0`.
  - regenerated `outputs/repeatability_raw_gmo` analysis outputs.
  - regenerated `REPEATABILITY_REPORT.md`.
  - validation remains `issues=0`, `feature_rows=60`, `stats_rows=96`.
  - report now includes `Signal-Way Statistics` with transmitter, receiver,
    channel, and signal-way columns.
- Fixed legacy RTX/PyRoom comparison script:
  - `scripts/analysis_compare_features.py` now selects the largest
    `num_elements` RTX row per distance and records the selection rule.
  - generated non-overwriting audit outputs:
    - `outputs/analysis_audit_legacy_selection`
    - `outputs/analysis_2b_dense_audit_legacy_selection`
  - both audit summaries warn that the early `639/1` split is a legacy pilot
    artifact, not formal signal-way segmentation.
- Updated documentation:
  - `README.md`
  - `PILOT_REPORT.md`
- Methodology status after audit:
  - corrected formal pipelines should be used for thesis figures.
  - early Experiment 1/1B room-geometry outputs are retained as pilot history.
  - no physical time-of-arrival claim is made from `peak_index` or threshold
    index.
  - CH201 remains a real ToF baseline candidate, not raw waveform ground truth.

## 2026-06-22 Academic Research Suite Integration

- Reviewed the user-provided `Imbad0202/academic-research-skills` repository.
- Confirmed the linked repository is the Claude Code distribution and that the
  repository itself points Codex users to the sibling Codex-native package:
  `Imbad0202/academic-research-skills-codex`.
- Installed Codex-native skill:
  - source: `Imbad0202/academic-research-skills-codex`
  - path: `skills/academic-research-suite`
  - destination: `/home/lab109/.codex/skills/academic-research-suite`
- Read the installed ARS router plus relevant workflow files:
  - `ars/academic-pipeline/WORKFLOW.md`
  - `ars/experiment-agent/WORKFLOW.md`
  - `ars/shared/handoff_schemas.md`
- Added thesis workflow artifacts:
  - `ARS_THESIS_PIPELINE.md`
  - `THESIS_FIGURE_MANIFEST.md`
- ARS-derived working decisions:
  - treat current project as Stage 1.5: experiment-backed research framing and
    evidence audit before thesis drafting.
  - use `outputs/repeatability_raw_gmo`, `outputs/ur10_ee_raw_gmo`, and
    `outputs/ch201_sim_proxy` as the formal data roots.
  - use `METHODOLOGY_AUDIT.md` and figure manifest as the integrity gate before
    writing thesis claims.
  - create literature matrix and thesis outline only after source/citation
    verification.
- Added `LITERATURE_MATRIX.md` seed version:
  - verified official source entries for NVIDIA RTX Acoustic documentation,
    TDK CH201, and ARS/Codex workflow sources.
  - added local project evidence IDs for repeatability, UR10 pilot, CH201
    proxy, methodology audit, and figure manifest.
  - added candidate literature search topics and citation rules.
