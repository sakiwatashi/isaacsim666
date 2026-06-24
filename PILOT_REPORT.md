# Pilot Report: Isaac Sim RTX Acoustic x PyRoomAcoustics

Date: 2026-06-18

## 1. Research Positioning

This pilot study evaluates whether NVIDIA Isaac Sim 6.0 RTX Acoustic Sensor can serve as a feasible simulation tool for robot ultrasonic acoustic sensing, and whether PyRoomAcoustics can provide an interpretable room-acoustics baseline for comparison.

The study does not treat RTX Acoustic as a general-purpose audible room-acoustics simulator. Instead, RTX Acoustic is treated as an ultrasonic, non-visual robot sensing simulator. PyRoomAcoustics is treated as a reference tool for RIR, RT60, and early-reflection analysis.

### 1.1 Methodology Caveat Added After Audit

The original Experiment 1/1B room-geometry outputs are retained as pilot history.
They were produced before the corrected GMO signal-way segmentation and contain
a legacy `639/1` receiver split. Those early plots and correlations are useful
for documenting the project path, but they should not be treated as formal
signal-way evidence.

Formal thesis figures should be regenerated from the corrected repeatability,
UR10 end-effector, and CH201 simulation proxy pipelines. See
`METHODOLOGY_AUDIT.md`.

## 2. Platform

- Device: NVIDIA DGX Spark
- Architecture: aarch64
- OS: Ubuntu 24.04.3 LTS
- GPU: NVIDIA GB10
- Driver: 580.126.09
- Docker image: nvcr.io/nvidia/isaac-sim:6.0.0
- PyRoomAcoustics environment:
  - Python 3.12.3
  - numpy 2.4.6
  - scipy 1.17.1
  - matplotlib 3.11.0
  - pyroomacoustics 0.10.1

## 3. Completed Experiments

### Experiment 0: RTX Acoustic Smoke Test

Status: PASSED

Purpose:

Confirm that Isaac Sim 6.0 RTX Acoustic Sensor can be created and can output GenericModelOutput acoustic signal-way samples on DGX Spark.

Result:

- First data received at frame 0
- Number of elements: 640 signal way samples
- Unique transmitter IDs: [0.0]
- Unique receiver IDs: [0.0, 1.0]
- Unique channel IDs: [0.0]
- Amplitude range: [0.305954, 4739.156250]

Interpretation:

The DGX Spark platform is capable of running Isaac Sim 6.0 RTX Acoustic in container mode and producing acoustic GMO output.

### Experiment 1: RTX Acoustic Room Geometry Benchmark

Status: PASSED

Scene:

- Room-like proxy scene: 4 m x 3 m x 2.8 m
- Sensor position: [1.0, 1.5, 1.0]
- Target distances: 1.0 m, 2.0 m, 3.0 m

Main receiver channel rx_id=0.0:

| Distance (m) | Peak Value | Peak Index |
|---:|---:|---:|
| 1.0 | 1939.8359375 | 187 |
| 2.0 | 4188.23095703125 | 176 |
| 3.0 | 4758.1435546875 | 169 |

Interpretation:

RTX Acoustic produced distinguishable signal-way features across target distances. Peak value increased with distance in this bounded room-like scene, indicating that the feature is shaped by geometry and multipath, not by simple free-field distance attenuation alone.

### Experiment 1B: Dense RTX Acoustic Geometry Sweep

Status: PASSED

Target distances:

- 0.5 m
- 1.0 m
- 1.5 m
- 2.0 m
- 2.5 m
- 3.0 m

Main receiver channel rx_id=0.0:

| Distance (m) | Peak Value | Peak Index | Amp Mean |
|---:|---:|---:|---:|
| 0.5 | 160.68551635742188 | 10 | 2.2552363872528076 |
| 1.0 | 1939.8369140625 | 187 | 93.01585388183594 |
| 1.5 | 3771.89892578125 | 176 | 255.3419952392578 |
| 2.0 | 4188.22900390625 | 176 | 325.7330017089844 |
| 2.5 | 4335.41748046875 | 171 | 362.0656433105469 |
| 3.0 | 4758.1435546875 | 169 | 379.1199035644531 |

Correlation analysis:

- n = 6
- Spearman distance vs peak_value: rho = 1.0, p = 0.0
- Spearman distance vs amp_mean: rho = 1.0, p = 0.0
- Spearman distance vs peak_index: rho = -0.11595420713048969, p = 0.8268482133858149

Interpretation:

The dense sweep confirms that RTX Acoustic amplitude-related features are sensitive to target geometry in this simulated room. Peak value and amplitude mean show a monotonic increase across the tested distances. Peak index does not show a significant monotonic relationship and requires more careful interpretation.

### Experiment 2: PyRoomAcoustics RIR/RT60 Baseline

Status: PASSED

Scene:

- Shoebox room: 4 m x 3 m x 2.8 m
- Microphone position: [1.0, 1.5, 1.0]
- Source positions corresponding to 1.0 m, 2.0 m, and 3.0 m from the microphone
- Target RT60: 0.5 s

Results:

| Distance (m) | Measured RT60 | RIR Peak Value | Early Energy 50 ms |
|---:|---:|---:|---:|
| 1.0 | 0.47212219000329264 | 0.9548937188224955 | 5.404832604081724 |
| 2.0 | 0.4928434468715107 | 0.6132486411955372 | 5.945868031536169 |
| 3.0 | 0.4975438508573887 | 0.5784709972970605 | 7.8225426446038675 |

Interpretation:

The direct RIR peak decreases with distance, while early reflection energy increases in this bounded room configuration. This supports using PyRoomAcoustics as an interpretable RIR/RT60 baseline, not as waveform-level ground truth for RTX Acoustic.

### Experiment 3: PyRoomAcoustics Absorption Sensitivity

Status: PASSED

Results:

| Absorption Case | Absorption Coefficient | Measured RT60 | Early Energy 50 ms |
|---|---:|---:|---:|
| Low absorption | 0.1 | 0.8264252165488846 | 8.318941398328636 |
| Medium absorption | 0.35 | 0.2129552405956596 | 2.6186792173724998 |
| High absorption | 0.7 | 0.10710783362720228 | 0.6120624201163793 |

Interpretation:

Higher absorption produces shorter RT60 and lower early energy. This gives a clear interpretable baseline for the material or absorption dimension of the thesis.

## 4. Cross-Model Feature Comparison

The pilot comparison between RTX Acoustic and PyRoomAcoustics used shared feature trends rather than direct waveform matching.

Result from the 1/2/3 m comparison:

- Spearman correlation between RTX peak value and PyRoomAcoustics early energy 50 ms: rho = 1.0, n = 3

Interpretation:

The n = 3 result should be reported only as pilot monotonic trend agreement, not as conclusive statistical evidence. The stronger n = 6 RTX-only dense sweep supports the next phase: generating a denser PyRoomAcoustics baseline with the same 0.5-3.0 m distances.

## 5. Key Findings

1. Isaac Sim 6.0 RTX Acoustic runs successfully on DGX Spark aarch64 using the official container.
2. RTX Acoustic can produce GenericModelOutput signal-way samples suitable for feature extraction.
3. RTX Acoustic amplitude features are distinguishable across target distances in a room-like geometry.
4. PyRoomAcoustics provides interpretable RIR/RT60/early-reflection features for comparison.
5. Absorption sensitivity in PyRoomAcoustics behaves as expected, supporting its use as a baseline.
6. Direct waveform-level validation between RTX Acoustic and PyRoomAcoustics is not appropriate at this stage because the tools represent different acoustic assumptions and output structures.

## 6. Limitations

- No real-world acoustic measurement has been performed yet.
- RTX Acoustic is treated as a black-box official sensor model.
- The current RTX scene uses simplified cube-based proxy room geometry.
- The dense sweep currently exists only for RTX Acoustic; PyRoomAcoustics should be extended to the same six distances.
- The current comparison uses simple peak and energy features; more robust envelope, first-arrival, and decay metrics should be added later.
- The sample size remains small and should be interpreted as pilot evidence.

## 7. Recommended Next Steps

1. Run a dense PyRoomAcoustics baseline for 0.5 m, 1.0 m, 1.5 m, 2.0 m, 2.5 m, and 3.0 m.
2. Update the shared analysis to compare dense RTX and dense PyRoomAcoustics results.
3. Add envelope-based features to RTX Acoustic output, including early energy and peak timing after thresholding.
4. Add material or absorption proxy experiments on the RTX side if stable non-visual material configuration is available.
5. Prepare a thesis chapter draft using this pilot report as the methods and preliminary results foundation.

## 8. Thesis-Level Conclusion

This pilot study supports the feasibility of using Isaac Sim 6.0 RTX Acoustic Sensor on DGX Spark for robot ultrasonic acoustic sensing simulation. The results also support using PyRoomAcoustics as a complementary interpretability baseline for RIR, RT60, and early-reflection behavior. The research direction is viable as a thesis or project topic if the claims remain focused on feasibility, feature trends, and system-level comparison rather than absolute acoustic ground truth validation.

## 9. Dense PyRoomAcoustics Baseline and Cross-Model Comparison

### Experiment 2B: Dense PyRoomAcoustics Baseline

Status: PASSED

Distances:

- 0.5 m
- 1.0 m
- 1.5 m
- 2.0 m
- 2.5 m
- 3.0 m

Output:

- outputs/experiment_2b_pyroom_dense/experiment_2_pyroom_baseline_summary.csv

Key results:

| Distance (m) | PRA RIR Peak Value | PRA Early Energy 50 ms | Measured RT60 |
|---:|---:|---:|---:|
| 0.5 | 1.9636249780078285 | 8.340382665106032 | 0.46993999289939115 |
| 1.0 | 0.9548937188226063 | 5.4048326040820065 | 0.47210858398016026 |
| 1.5 | 0.6121083455464799 | 4.368675467598354 | 0.48436609568097905 |
| 2.0 | 0.6132486411955539 | 5.945868031536675 | 0.49299331788498 |
| 2.5 | 0.4282361530971387 | 4.031104185836037 | 0.5051006561597654 |
| 3.0 | 0.5784709972968977 | 7.822542644603445 | 0.4977136685639701 |

Interpretation:

The dense PyRoomAcoustics baseline shows that direct RIR peak value generally decreases with distance, while early reflection energy is non-monotonic in the bounded room. This indicates that room reflections and boundary effects strongly shape the feature space.

### Dense RTX x PyRoomAcoustics Comparison

Status: PASSED

Outputs:

- outputs/analysis_2b_dense_comparison/dense_feature_comparison.csv
- outputs/analysis_2b_dense_comparison/dense_correlation_summary.txt
- outputs/analysis_2b_dense_comparison/dense_rtx_peak_by_distance.png
- outputs/analysis_2b_dense_comparison/dense_pra_rir_peak_by_distance.png
- outputs/analysis_2b_dense_comparison/dense_pra_early_energy_by_distance.png
- outputs/analysis_2b_dense_comparison/dense_rtx_peak_vs_pra_early_energy.png
- outputs/analysis_2b_dense_comparison/dense_rtx_peak_vs_pra_rir_peak.png

Correlation results:

- n = 6
- distance vs RTX peak value: rho = 1.0, p = 0.0
- distance vs RTX amplitude mean: rho = 1.0, p = 0.0
- distance vs PRA RIR peak value: rho = -0.8857142857142858, p = 0.018845481049562664
- distance vs PRA early energy 50 ms: rho = -0.2571428571428572, p = 0.6227871720116619
- RTX peak value vs PRA early energy 50 ms: rho = -0.2571428571428572, p = 0.6227871720116619
- RTX peak value vs PRA RIR peak value: rho = -0.8857142857142858, p = 0.018845481049562664

Interpretation:

The dense comparison shows that RTX Acoustic and PyRoomAcoustics do not produce equivalent feature trends under the current simplified room setup. RTX peak value increases monotonically with target distance, while the PyRoomAcoustics RIR peak generally decreases with distance. This supports the research framing that PyRoomAcoustics should not be treated as ground truth for RTX Acoustic. Instead, the two tools should be interpreted as complementary models: RTX Acoustic provides ultrasonic robot sensor signal-way behavior, while PyRoomAcoustics provides interpretable RIR/RT60 and early-reflection baselines.

Updated thesis-level implication:

The main contribution should be framed as a feasibility and cross-model characterization study, not as a validation study claiming physical equivalence between RTX Acoustic and PyRoomAcoustics.
