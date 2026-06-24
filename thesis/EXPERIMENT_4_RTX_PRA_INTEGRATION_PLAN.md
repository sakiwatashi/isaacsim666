# Experiment 4: RTX Acoustic x PyRoomAcoustics Integration Plan

## Material Passport

- Origin Skill: academic-research-suite / experiment-agent
- Origin Mode: plan
- Origin Date: 2026-06-23
- Verification Status: UNVERIFIED
- Version Label: code_plan_v1
- External PRA Source: `/home/lab109/下載/ai-pyroomacoustics-main`
- Isaac Project: `/home/lab109/song/isaac_acoustic_research`

## Research Question

RQ3: In a shared shoebox-room geometry, how do Isaac Sim RTX Acoustic GenericModelOutput features compare with PyRoomAcoustics RIR-derived reference features under distance and absorption changes?

This is a cross-model characterization question, not a validation question. PyRoomAcoustics is an interpretable room-acoustics reference model, not ground truth for RTX Acoustic. RTX Acoustic GMO amplitudes and indices are simulation feature responses, not calibrated acoustic pressure or physical time-of-flight.

## Role Of The External PyRoomAcoustics Project

The external project is useful as a deterministic PyRoomAcoustics backend, not as a formal thesis UI artifact.

Use:

- `backend/server.py::RoomConfig`
- `backend/server.py::compute_rir`
- `backend/server.py::create_shoebox_room`
- `backend/server.py::compute_spectrum`
- `backend/server.py::compute_energy_decay`
- material alias mapping and directivity configuration

Do not use as formal evidence:

- GPT room recommendation
- browser UI drag events
- audio playback quality
- AudioWorklet convolution output
- subjective listening impressions

## Integration Architecture

Recommended data path:

```text
ai-pyroomacoustics-main/backend/server.py
        |
        | pure PRA kernel import or extraction
        v
scripts/experiment_4_pra_reference.py
        |
        v
outputs/experiment_4_pra_reference/pra_reference_features.csv
        |
        | join with formal RTX UR10 features
        v
scripts/analyze_experiment_4_rtx_pra.py
        |
        v
outputs/experiment_4_rtx_pra_comparison/
```

The web server and frontend should not be required for the formal batch experiment. The batch script should either import a pure extracted acoustic kernel or import the backend through:

```bash
AI_PYROOMACOUSTICS_ROOT=/home/lab109/下載/ai-pyroomacoustics-main
```

## Inputs

| Input | Path | Use |
|---|---|---|
| Formal RTX feature rows | `outputs/ur10_ee_raw_gmo/features/ur10_ee_repeatability_features.csv` | RTX distance, signal-way, repeatability, amplitude, energy, and index features. |
| Formal CH201 proxy rows | `outputs/ch201_sim_proxy/features/ch201_sim_proxy_features.csv` | Optional task-level schema source. |
| External PRA backend | `/home/lab109/下載/ai-pyroomacoustics-main/backend/server.py` | Reference implementation for RIR/RT60/spectrum/EDC computation. |
| Existing dense PRA pilot | `outputs/experiment_2b_pyroom_dense/experiment_2_pyroom_baseline_summary.csv` | Pilot reference only; useful for expected trends. |

## Geometry Policy

There are two possible shared-geometry definitions. Use Policy A for the formal Experiment 4 design unless you intentionally want continuity with the old PRA pilot.

### Policy A: Match Formal UR10 Sensor Geometry

- room: `4.0 m x 3.0 m x 2.8 m` or documented expanded reference room
- receiver/mic: formal RTX sensor position from CSV, usually `[1.08, 1.5, 1.0]`
- source/target: `[sensor_x + distance, sensor_y, sensor_z]`
- distances: `0.5, 1.0, 1.5, 2.0, 2.5, 3.0` m

Issue: at `3.0 m`, `1.08 + 3.0 = 4.08`, which slightly exceeds the nominal `4.0 m` room length. Therefore the formal batch script must either:

1. expand the PRA room length to `4.2 m` or `4.5 m` and document this as `shared_exp4_reference_room`, or
2. use the original PRA receiver position `[1.0, 1.5, 1.0]` and label the comparison as room-reference geometry rather than exact UR10 sensor geometry.

Recommendation: use `4.5 m x 3.0 m x 2.8 m` for formal Experiment 4 if all six targets must remain inside the room.

### Policy B: Match Existing PRA Pilot Geometry

- room: `4.0 m x 3.0 m x 2.8 m`
- receiver/mic: `[1.0, 1.5, 1.0]`
- source/target: `[1.0 + distance, 1.5, 1.0]`

This preserves continuity with existing PRA pilot outputs but does not exactly match the formal UR10 RTX sensor position. Use as pilot/audit continuity evidence only.

## Experiment Factors

Primary distance sweep:

- `target_distance_m`: `0.5, 1.0, 1.5, 2.0, 2.5, 3.0`

RTX features:

- `peak_value`
- `abs_peak_value`
- `amp_mean`
- `amp_std`
- `energy_total`
- `energy_first_100_samples`
- `peak_index`
- `first_threshold_index`
- `signal_way_index`
- repeatability `cv`

PRA features:

- `rir_peak_value`
- `rir_peak_abs_value`
- `rir_peak_index`
- `direct_delay_samples`
- `direct_delay_ms`
- `rt60_measured`
- `early_energy_50ms`
- `early_energy_100ms`
- `early_late_energy_ratio`

Secondary absorption sweep:

- `absorption_label`: `low`, `medium`, `high`
- fixed distance first: `2.0 m`
- extend to all six distances only after the distance sweep is clean

If RTX material/absorption configuration is not stable and documented, keep absorption as PRA-only interpretability context.

## Output Contract

PRA batch output:

```text
outputs/experiment_4_pra_reference/pra_reference_features.csv
```

Required columns:

```text
experiment_id
model_name
room_dim
geometry_policy
target_distance_m
absorption_label
absorption_value
source_position
mic_position
fs
max_order
ray_tracing
air_absorption
rir_peak_index
rir_peak_value
rir_peak_abs_value
direct_delay_samples
direct_delay_ms
rt60_measured
early_energy_50ms
early_energy_100ms
early_late_energy_ratio
runtime_s
method_note
```

Cross-model outputs:

```text
outputs/experiment_4_rtx_pra_comparison/feature_comparison.csv
outputs/experiment_4_rtx_pra_comparison/correlation_summary.csv
outputs/experiment_4_rtx_pra_comparison/trend_label_summary.csv
outputs/experiment_4_rtx_pra_comparison/EXPERIMENT_4_RTX_PRA_REPORT.md
```

Join keys:

- `target_distance_m`
- optionally `absorption_label`
- RTX `signal_way_index` must be preserved

## Analysis Plan

Use Spearman correlation for monotonic trend comparison because `n=6` is small and feature scales are not directly comparable.

Minimum comparisons:

| Comparison | Interpretation |
|---|---|
| distance vs RTX `peak_value` by signal way | RTX distance sensitivity. |
| distance vs RTX `energy_total` by signal way | RTX energy-like feature trend. |
| distance vs PRA `rir_peak_abs_value` | Interpretable RIR peak trend. |
| distance vs PRA `early_energy_50ms` | Early reflection trend. |
| RTX `peak_value` vs PRA `rir_peak_abs_value` | Cross-model trend agreement or disagreement. |
| RTX `energy_total` vs PRA `early_energy_50ms` | Coarser energy-style comparison. |
| RTX `first_threshold_index` vs PRA `direct_delay_samples` | Timing-proxy comparison; index-only and not physical ToF. |

Trend labels:

- `trend_agreement`: same monotonic direction and `abs(rho) >= 0.7`
- `trend_disagreement`: opposite monotonic direction and `abs(rho) >= 0.7`
- `no_clear_monotonic_relation`: weak rho or unstable p-value
- `not_comparable`: timing/amplitude semantics are too different for a claim

P-values are descriptive only. Do not overstate significance with six distance points.

## Implementation Steps

1. Add `scripts/experiment_4_pra_reference.py`.
   - Load external PRA backend through `AI_PYROOMACOUSTICS_ROOT`.
   - Run the six-distance PRA reference batch.
   - Write `pra_reference_features.csv`.

2. Add `scripts/analyze_experiment_4_rtx_pra.py`.
   - Read formal RTX UR10 feature CSV.
   - Read PRA reference feature CSV.
   - Aggregate RTX repeats by distance and signal way.
   - Preserve RTX signal-way differences.
   - Compute Spearman correlations and trend labels.
   - Write comparison CSVs, figures, and Markdown report.

3. Add Makefile targets.

```make
experiment-4-pra-reference:
	python3 scripts/experiment_4_pra_reference.py

experiment-4-rtx-pra:
	python3 scripts/analyze_experiment_4_rtx_pra.py
```

4. Update figure manifest.
   - Keep old `outputs/analysis_2b_dense_comparison/*` as pilot/legacy only.
   - Add new `outputs/experiment_4_rtx_pra_comparison/*` as formal Experiment 4 evidence after validation.

5. Update manuscript.
   - Add RQ3.
   - Add `Experiment 4: Cross-Model Feature Characterization`.
   - Move PyRoomAcoustics from project-history-only language to interpretable reference model language.
   - Keep claim boundaries explicit.

## Success Criteria

Experiment 4 can be treated as formal thesis evidence only if:

- all six distances produce one PRA row each for the selected geometry policy
- formal RTX rows come from `repeat_001` through `repeat_005`, not pilot rows
- both RTX signal ways are preserved
- every figure/table lists its source CSV
- old legacy 639/1 PRA comparison outputs are not used as formal evidence
- report text avoids validation/ground-truth wording

## Allowed Claims

- PyRoomAcoustics provides an interpretable RIR/RT60/early-reflection reference under a documented room geometry.
- RTX Acoustic and PyRoomAcoustics can be compared at the feature-trend level.
- Agreement or disagreement between feature trends characterizes model behavior.
- Disagreement is informative because RTX Acoustic and PyRoomAcoustics expose different acoustic/sensing abstractions.

## Blocked Claims

- PyRoomAcoustics validates RTX Acoustic.
- PyRoomAcoustics is ground truth for RTX Acoustic.
- RTX `peak_value` equals physical acoustic pressure.
- RTX `peak_index` or `first_threshold_index` equals physical time-of-flight.
- PRA RIR waveform and RTX GMO waveform are waveform-equivalent.
- RTX Acoustic simulates full audible room acoustics in the same sense as PyRoomAcoustics.

## Recommended Manuscript Paragraph

Experiment 4 characterizes the relationship between two complementary simulation models under a shared room geometry. Isaac Sim RTX Acoustic is used as a robot-oriented ultrasonic sensing simulator that exposes GenericModelOutput feature streams. PyRoomAcoustics is used as an interpretable room-acoustics reference that exposes RIR, RT60, and early-reflection features. The comparison is performed at the feature-trend level rather than at the waveform level. Therefore, agreement between trends is interpreted as shared geometry sensitivity, while disagreement is interpreted as evidence that the two models represent different sensing abstractions rather than as a failure of either model.
