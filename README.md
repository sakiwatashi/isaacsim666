# Isaac Acoustic Research

This project contains the first-stage experiments for evaluating NVIDIA Isaac Sim
6.0 RTX Acoustic Sensor as a robot ultrasonic acoustic sensing simulator, with
PyRoomAcoustics as an interpretable room-acoustics baseline.

## Platform

- Device: NVIDIA DGX Spark
- Architecture: aarch64
- OS: Ubuntu 24.04.3 LTS
- GPU: NVIDIA GB10
- Driver: 580.126.09
- Docker image: nvcr.io/nvidia/isaac-sim:6.0.0

## Completed: Experiment 0

- Script: `scripts/rtx_acoustic_smoke_test.py`
- Result: PASSED
- First data received at frame 0
- Number of elements: 640 signal way samples
- Unique transmitter IDs: [0.0]
- Unique receiver IDs: [0.0, 1.0]
- Unique channel IDs: [0.0]
- Amplitude range: [0.305954, 4739.156250]

## Experiment Scripts

- `scripts/experiment_1_room_geometry.py`
  - Runs RTX Acoustic in a 4 m x 3 m x 2.8 m room-like scene.
  - Sweeps target distances of 1 m, 2 m, and 3 m by default.
  - Writes per-distance CSV summaries and exports USDA scenes.

- `scripts/experiment_2_pyroom_baseline.py`
  - Builds the matching PyRoomAcoustics shoebox baseline.
  - Computes RIR peak timing, measured RT60, and early reflection energy.

- `scripts/experiment_3_pyroom_absorption_sensitivity.py`
  - Runs low/medium/high absorption sensitivity checks in PyRoomAcoustics.
  - Produces RT60 and early-energy trend data for the material-sensitivity section.

- `scripts/analysis_compare_features.py`
  - Merges RTX and PRA CSV outputs.
  - Produces comparison tables and plots for the thesis report.

## Recommended Run Order

Run inside the Isaac Sim 6.0 container for RTX experiments:

```bash
cd /isaac-sim
./python.sh /workspace/isaac_acoustic_research/scripts/experiment_1_room_geometry.py
```

Run PyRoomAcoustics and analysis either in a normal Python environment with the
required packages or inside a prepared research container:

```bash
python scripts/experiment_2_pyroom_baseline.py
python scripts/experiment_3_pyroom_absorption_sensitivity.py
python scripts/analysis_compare_features.py
```

## Research Boundary

RTX Acoustic is treated as an ultrasonic robot sensing simulator, not as a
general-purpose audible room-acoustics engine. PyRoomAcoustics is treated as an
interpretable baseline for RIR/RT60/early-reflection analysis, not as ground
truth for RTX Acoustic.

## Current Methodology Caveat

The early Experiment 1/1B room-geometry outputs are retained as pilot history.
They were generated before the corrected GMO signal-way segmentation and contain
a legacy `639/1` receiver split. They should not be used as formal signal-way
evidence in the thesis.

Formal figures and claims should be regenerated from the corrected pipelines:

- `outputs/repeatability_raw_gmo`
- `outputs/ur10_ee_raw_gmo`
- `outputs/ch201_sim_proxy`

See `METHODOLOGY_AUDIT.md` for the plot and signal-way audit.

## Current Formal Pipeline Entry Points

- `make repeatability`
  - Runs the formal RTX Acoustic raw GMO repeatability pipeline.
  - Default design: 6 distances x 5 repeats.
- `make ur10-ee-acoustic`
  - Runs the UR10-context end-effector acoustic pipeline and then analyzes it.
  - Default design: 6 distances x 5 repeats using `repeat_001` through
    `repeat_005`.
  - The scene still uses a fixed flange/sensor pose. It does not yet solve IK
    or derive the sensor pose from a driven UR10 articulation.
- `make ur10-ee-analyze`
  - Re-runs only the UR10 repeatability analyzer on existing UR10 raw outputs.
- `make ch201-sim-proxy`
  - Generates the CH201-compatible planning proxy from UR10 raw GMO outputs.
  - Default design expects the formal UR10 repeat IDs. To regenerate the old
    pilot proxy, run with `RUN_IDS=pilot_001`.

## Experiment 1: RTX Acoustic Room Geometry Benchmark

Status: PASSED

Outputs:

- outputs/experiment_1_room_geometry/exp1_distance_1m.csv
- outputs/experiment_1_room_geometry/exp1_distance_2m.csv
- outputs/experiment_1_room_geometry/exp1_distance_3m.csv
- outputs/experiment_1_room_geometry/experiment_1_room_geometry_summary.csv
- scenes/experiment_1_room_geometry/exp1_distance_1m.usda
- scenes/experiment_1_room_geometry/exp1_distance_2m.usda
- scenes/experiment_1_room_geometry/exp1_distance_3m.usda

Main receiver channel rx_id=0.0:

- 1 m: peak_value = 1939.8359375, peak_index = 187
- 2 m: peak_value = 4188.23095703125, peak_index = 176
- 3 m: peak_value = 4758.1435546875, peak_index = 169

Observation:

The RTX Acoustic output produced distinguishable signal-way features across target distances. Peak value increased from 1 m to 3 m in this room-like scene, indicating that the measured feature is affected by scene geometry and multipath, not simply inverse distance.

## Experiment 2: PyRoomAcoustics Baseline

Status: PASSED

Output:

- outputs/experiment_2_pyroom_baseline/experiment_2_pyroom_baseline_summary.csv

Results:

- 1 m: rt60_measured = 0.47212219000329264, rir_peak_value = 0.9548937188224955, early_energy_50ms = 5.404832604081724
- 2 m: rt60_measured = 0.4928434468715107, rir_peak_value = 0.6132486411955372, early_energy_50ms = 5.945868031536169
- 3 m: rt60_measured = 0.4975438508573887, rir_peak_value = 0.5784709972970605, early_energy_50ms = 7.8225426446038675

Observation:

The direct RIR peak decreases with distance, while early reflection energy increases in this bounded room configuration. This supports using PyRoomAcoustics as an interpretable RIR/RT60 baseline rather than a direct waveform-level ground truth for RTX Acoustic.

## Experiment 3: PyRoomAcoustics Absorption Sensitivity

Status: PASSED

Output:

- outputs/experiment_3_absorption_sensitivity/experiment_3_absorption_sensitivity_summary.csv

Results:

- low absorption: rt60_measured = 0.8264252165488846, early_energy_50ms = 8.318941398328636
- medium absorption: rt60_measured = 0.2129552405956596, early_energy_50ms = 2.6186792173724998
- high absorption: rt60_measured = 0.10710783362720228, early_energy_50ms = 0.6120624201163793

Observation:

Higher absorption produces shorter RT60 and lower early energy, giving a clear interpretable baseline for the material/absorption part of the thesis.

## Shared Feature Analysis

Status: PASSED

Outputs:

- outputs/analysis/feature_comparison.csv
- outputs/analysis/correlation_summary.txt
- outputs/analysis/rtx_distance_vs_peak.png
- outputs/analysis/pra_distance_vs_early_energy.png
- outputs/analysis/rtx_pra_feature_scatter.png

Pilot result:

- Spearman correlation between RTX peak value and PRA early energy 50 ms: rho = 1.0, n = 3

Interpretation note:

Because n = 3, this should be reported as a pilot monotonic trend agreement, not as conclusive statistical evidence.

## Experiment 1B: Dense RTX Acoustic Room Geometry Benchmark

Status: PASSED

Outputs:

- outputs/experiment_1b_room_geometry_dense/experiment_1b_room_geometry_dense_summary.csv
- scenes/experiment_1b_room_geometry_dense/exp1_distance_0.5m.usda
- scenes/experiment_1b_room_geometry_dense/exp1_distance_1m.usda
- scenes/experiment_1b_room_geometry_dense/exp1_distance_1.5m.usda
- scenes/experiment_1b_room_geometry_dense/exp1_distance_2m.usda
- scenes/experiment_1b_room_geometry_dense/exp1_distance_2.5m.usda
- scenes/experiment_1b_room_geometry_dense/exp1_distance_3m.usda

Main receiver channel rx_id=0.0:

- 0.5 m: peak_value = 160.68551635742188, peak_index = 10
- 1.0 m: peak_value = 1939.8369140625, peak_index = 187
- 1.5 m: peak_value = 3771.89892578125, peak_index = 176
- 2.0 m: peak_value = 4188.22900390625, peak_index = 176
- 2.5 m: peak_value = 4335.41748046875, peak_index = 171
- 3.0 m: peak_value = 4758.1435546875, peak_index = 169

Observation:

The dense geometry sweep confirms that RTX Acoustic signal-way features are distinguishable across six target distances. The peak value increases strongly from 0.5 m to 3.0 m in this bounded room-like scene, while peak_index shows a special near-field behavior at 0.5 m and a generally decreasing trend from 1.0 m to 3.0 m. This supports the interpretation that RTX Acoustic features are shaped by scene geometry and multipath rather than simple free-field distance attenuation alone.

## Analysis 1B: Dense RTX Acoustic Geometry Trends

Status: PASSED

Outputs:

- outputs/analysis_1b/experiment_1b_analysis.csv
- outputs/analysis_1b/experiment_1b_correlation_summary.txt
- outputs/analysis_1b/experiment_1b_distance_vs_peak_value.png
- outputs/analysis_1b/experiment_1b_distance_vs_peak_index.png
- outputs/analysis_1b/experiment_1b_distance_vs_amp_mean.png

Results:

- n = 6
- Spearman distance vs peak_value: rho = 1.0, p = 0.0
- Spearman distance vs amp_mean: rho = 1.0, p = 0.0
- Spearman distance vs peak_index: rho = -0.11595420713048969, p = 0.8268482133858149

Observation:

The dense RTX Acoustic sweep shows a perfectly monotonic increase in peak_value and amp_mean across the tested distances from 0.5 m to 3.0 m. Peak index does not show a significant monotonic relationship with distance. This supports the claim that RTX Acoustic signal-way amplitude features are sensitive to geometry in the bounded room-like scene, while timing/index features require more careful interpretation.
