# Draft Manuscript

## Title

A Reproducible Isaac Sim RTX Acoustic Pipeline for Robot-Mounted Ultrasonic Sensing: Raw GMO Repeatability and a UR10-CH201 Validation Protocol

## Draft Status

This is a first manuscript draft generated from the current project evidence on 2026-06-22. It is not submission-ready. It deliberately separates simulation-supported claims from future physical UR10/CH201 validation claims.

## Abstract

Vision-language models and camera-centric robot perception currently dominate many robotics research agendas. However, robotic systems operating under occlusion, darkness, glare, dust, transparent surfaces, or privacy constraints still require non-visual sensing modalities. This study evaluates whether NVIDIA Isaac Sim 6.0 RTX Acoustic can support a reproducible simulation pipeline for ultrasonic robotic sensing, with a UR10-context geometry used for future robot-mounted experiments and a TDK InvenSense CH201 ultrasonic Time-of-Flight sensor planned as the real-world baseline. The present work is limited to simulation and protocol preparation. We capture RTX Acoustic GenericModelOutput data across six target distances from 0.5 m to 3.0 m, using five fresh-process repeated executions per distance, and analyze two signal ways of 320 samples per capture. A fixed-pose UR10 end-effector context records robot, flange, sensor, and target geometry for later sim-to-real alignment. The formal UR10-context repeatability output contains 30 raw CSV files, 30 summary CSV files, 60 feature rows, and 96 statistics rows, with the project validator reporting zero data-integrity issues. A CH201-oriented comparison schema maps simulation outputs to future task-level measurement fields while explicitly avoiding waveform-equivalence claims. The results support the feasibility of an auditable RTX Acoustic simulation methodology for non-visual robotic sensing research. They do not establish physical validation against CH201, UR10 articulation accuracy, or physical time-of-arrival semantics for RTX Acoustic sample indices.

## 摘要

目前 AI 與機器人研究大量集中在視覺與 vision-language model，但在遮蔽、低光、強反光、粉塵、透明物體或隱私限制場景中，非視覺感測仍具有研究價值。本研究評估 NVIDIA Isaac Sim 6.0 RTX Acoustic 是否可支援一套可重現的超音波機器人感測模擬管線，並以 UR10-context 幾何作為未來機械臂掛載實驗基礎、以 TDK InvenSense CH201 超音波 Time-of-Flight 感測器作為未來實機基準。本階段僅完成模擬與實驗協定準備，尚未完成實機驗證。研究在 0.5 m 至 3.0 m 六個距離上，各執行五次 fresh-process 重複擷取 RTX Acoustic GenericModelOutput，並分析每次擷取中的兩個 signal way。固定姿態的 UR10 end-effector context 用於記錄機械臂、法蘭、感測器與目標幾何，作為後續虛實整合基礎。UR10-context formal repeatability 輸出包含 30 個 raw CSV、30 個 summary CSV、60 個 feature rows 與 96 個 statistics rows，自訂資料完整性檢查顯示 issues=0。CH201-oriented comparison schema 則建立未來 task-level 實測欄位，同時避免宣稱 CH201 raw waveform 與 RTX Acoustic GMO waveform 等價。結果支持以 RTX Acoustic 建立可審查的非視覺超音波感測模擬方法，但尚不能宣稱已完成 CH201 實機驗證、UR10 articulation accuracy 驗證，或將 GMO sample index 解釋為物理 time-of-arrival。

## Keywords

RTX Acoustic; Isaac Sim; ultrasonic sensing; non-visual robotics; UR10; CH201; Time-of-Flight; sim-to-real; repeatability; GenericModelOutput

## 1. Introduction

Robotics perception has increasingly moved toward camera-rich and language-conditioned systems. This direction is powerful, but it also risks narrowing experimental attention to visual sensing. Many practical robot deployments still encounter conditions where visual sensing is unreliable or undesirable: targets may be occluded, visually textureless, transparent, reflective, dust-covered, poorly illuminated, or located in settings where cameras raise privacy concerns. Ultrasonic sensing is not a replacement for vision, but it is a meaningful complementary modality because it can provide active range-related information without depending on visible texture.

This thesis project investigates a non-visual sensing path based on ultrasonic simulation and future real-world Time-of-Flight validation. The central question is not whether a simulated acoustic sensor can immediately replace a physical ultrasonic module. Instead, the question is whether a reproducible simulation pipeline can be built first, audited carefully, and then connected to a real robotic sensing experiment without overstating the relationship between simulation output and physical sensor output.

The technical opportunity comes from Isaac Sim 6.0 RTX Acoustic. In the current project, RTX Acoustic produces GenericModelOutput samples that are treated as signal-way amplitude arrays rather than point clouds. The tested configuration produces 640 samples per capture, segmented as two signal ways with 320 samples each. This output structure is important because it prevents an incorrect LiDAR-like interpretation of the data. At the same time, the planned physical baseline is the CH201 ultrasonic Time-of-Flight sensor. The CH201 should be treated as a processed ToF range sensor unless the hardware stack proves that raw waveform data is available. Therefore, a valid research design must compare simulation and physical sensing at the task and repeatability level first, not at unsupported waveform-equivalence level.

This manuscript reports the current simulation-side evidence and experiment design. It presents three contributions. First, it documents a repeatable RTX Acoustic raw GMO capture and analysis pipeline across six target distances and five fresh-process repeated executions per distance. Second, it extends the method to a fixed-pose UR10-context end-effector sensing scene that records robot/sensor/target geometry for future sim-to-real alignment. Third, it defines a CH201-oriented comparison schema and real-measurement template that will support later physical validation while maintaining strict claim boundaries.

## 2. Research Question and Scope

The working research question is:

How can Isaac Sim 6.0 RTX Acoustic GenericModelOutput be used to build a reproducible simulation pipeline for UR10 end-effector ultrasonic sensing, and how should its feature-level outputs be compared with a real CH201 ToF ultrasonic baseline without making unsupported waveform-equivalence claims?

The current scope is simulation-only. The UR10 and CH201 are part of the planned sim-to-real path, but no physical CH201 measurements are included in the present results. The UR10 scene currently uses a fixed flange and sensor pose. It records geometry for future alignment but does not yet derive the acoustic sensor pose from driven UR10 articulation, inverse kinematics, measured TCP, or a calibrated physical mount transform.

The claim boundary is therefore strict:

- Supported: RTX Acoustic GMO data can be captured, segmented, summarized, and analyzed in controlled simulated scenes.
- Supported: a UR10-context fixed-pose scene can produce valid acoustic GMO captures while recording geometry relevant to future real experiments.
- Supported: a CH201-aligned task-level schema and simulation-derived proxy table can be prepared for future comparison.
- Not supported yet: physical validation of RTX Acoustic against CH201.
- Not supported yet: waveform-level equivalence between RTX Acoustic GMO and CH201 output.
- Not supported yet: interpreting `sample_index`, `peak_index`, or `first_threshold_index` as physical time-of-arrival.

## 3. Background and Related Work

### 3.1 Simulation and Sim-to-Real Validation

Simulation has become a central tool in robotics research because it allows controlled scene construction, repeatable experiments, and early-stage evaluation before physical hardware is available. This is especially valuable for a project such as this one, where the real UR10/CH201 experiment has not yet been built. However, the sim-to-real literature also makes clear that simulation output must not be treated as physical truth without validation. The relevant question is therefore not whether Isaac Sim can replace the real ultrasonic sensor, but whether it can produce a reproducible and inspectable sensor-simulation workflow that later supports physical comparison.

The first literature pass identifies robotics sim-to-real sources that support this cautious framing. General sim-to-real surveys emphasize domain gap, transfer limits, and the need for validation before deploying simulated results in physical systems [A01]. Sensor-simulation validation work also suggests that raw simulated and raw real sensor streams are not always the most meaningful comparison target; downstream task behavior can be a more defensible validation level when sensing modalities or internal sensor processing differ [A02]. For this thesis, that implies the CH201 comparison should initially focus on range error, valid echo rate, and repeatability rather than raw waveform equivalence.

Isaac Sim and RTX Acoustic documentation should be cited as software and sensor API evidence [S01]. It supports what the simulator exposes and how the output is structured; it does not by itself prove physical accuracy. This distinction is essential for the thesis argument.

### 3.2 Non-Visual Robotic Sensing and Time-of-Flight

Current robotics research is strongly shaped by camera-rich perception and vision-language models. This trend is scientifically important, but it does not remove the need for non-visual sensing. Robots still face scenes where vision is weak or undesirable: occlusion, glare, darkness, transparent objects, dust, privacy constraints, and visually textureless surfaces. Active range sensors such as ultrasonic or Time-of-Flight devices can complement visual systems in these settings.

The candidate literature supports this direction but also warns against oversimplification. Robot-mounted Time-of-Flight sensing requires attention to sensor placement, robot self-detections, field of view, and calibration [A05]. Other robotic ToF and ultrasonic sensing studies show that low-power range sensors can support localization or obstacle-related tasks, especially when fused with other sensing channels or used in environments where vision has known failure modes [A06, A07]. These sources support the thesis motivation: non-visual sensing is not an outdated alternative to vision, but a complementary modality with its own validation requirements.

For the planned physical baseline, the TDK InvenSense CH201 official product page supports product-level framing as an ultrasonic MEMS Time-of-Flight range sensor [S02]. At this stage, it should be treated as a processed ToF range sensor unless the SDK or datasheet proves that raw waveform data is available. Therefore, the thesis must avoid saying that CH201 will directly measure the same signal arrays as RTX Acoustic GenericModelOutput.

### 3.3 Acoustic Simulation, Echoes, and Multipath

Ultrasonic and sonar-like sensing are shaped by geometry, angle of incidence, reflectivity, material, transducer configuration, signal processing, and multipath. This makes the modality attractive for non-visual robotics, but it also makes physical validation difficult. A simple distance-to-target interpretation is not enough.

The candidate acoustic simulation literature reinforces this point. Sonar simulation work emphasizes that echo formation, ground echo, multipath, and phase-related effects can influence received signals [A08, A09]. Although some of these studies focus on underwater sonar rather than in-air ultrasonic sensing, the methodological warning transfers: acoustic simulation should be interpreted as a modeled sensing process, not as a direct measurement substitute. In this project, RTX Acoustic GMO arrays are therefore treated as simulation feature streams. Peak values, energy, and threshold indices are useful for repeatability and trend analysis, but index values are not converted into physical time-of-arrival without verified timing semantics.

### 3.4 Repeatability and Measurement Reporting

Because this thesis is currently simulation-only, repeatability is the strongest defensible evidence. The project can show whether the RTX Acoustic pipeline produces stable outputs across repeated scene construction, container execution, distance settings, and signal-way segmentation. That evidence is valuable, but it is narrower than physical accuracy.

Measurement guidance such as NIST Technical Note 1297 supports careful uncertainty language [A11]. Repeatability statistics, coefficient of variation, and validation checks should be reported as precision and process evidence. They should not be described as proof that the simulator matches the real CH201 sensor. When physical CH201 data becomes available, the real experiment should report uncertainty sources including target placement, UR10 pose repeatability, mount transform error, target material, environment temperature, and CH201 valid/invalid echo behavior.

### 3.5 Literature Gap and Position of This Thesis

The first review pass did not identify a mature body of work directly connecting Isaac Sim 6.0 RTX Acoustic GenericModelOutput, UR10 end-effector sensing, and CH201 ultrasonic ToF validation. That gap is useful because it clarifies the contribution. The thesis should not claim to solve all ultrasonic sim-to-real problems. A stronger and more defensible contribution is to build an auditable simulation pipeline, preserve signal-way semantics, create a CH201-aligned task-level schema, and prepare a real UR10/CH201 protocol that can later test the sim-to-real gap.

The literature therefore supports the current direction if the paper is framed as a feasibility and methodology study. It becomes weak only if it overclaims physical validation before real CH201 data exists.

### 3.6 Role of PyRoomAcoustics

Earlier project work used PyRoomAcoustics as an interpretable room-acoustics baseline for RIR, RT60, and early-reflection behavior. That work remains useful as pilot context, but it is not the main evidence base for the present thesis. PyRoomAcoustics and RTX Acoustic model different acoustic assumptions and expose different output structures; PyRoomAcoustics is therefore not treated as ground truth for RTX Acoustic. In the revised thesis frame, PyRoomAcoustics is a secondary interpretability baseline or project-history artifact, while the main contribution is the RTX Acoustic raw GMO repeatability pipeline and UR10-CH201 validation protocol.

## 4. Methodology

### 4.1 Platform

Experiments are run on an NVIDIA DGX Spark platform with aarch64 architecture, Ubuntu 24.04.3 LTS, NVIDIA GB10 GPU, driver 580.126.09, and the `nvcr.io/nvidia/isaac-sim:6.0.0` Docker image. The use of a containerized Isaac Sim environment is part of the reproducibility design.

### 4.2 RTX Acoustic GenericModelOutput Handling

RTX Acoustic output is collected through GenericModelOutput. In the tested setup, each capture contains 640 data rows. These rows are segmented as two signal ways with 320 samples each. The fields are interpreted according to the project-audited GMO semantics: transmitter mount ID, receiver mount ID, channel ID, and amplitude sample value.

The analysis extracts features including amplitude mean, peak value, absolute peak value, total energy, peak index, and first threshold index. Index-based features are kept as array indices only. They are not converted to physical time because sample duration metadata has not been verified.

### 4.3 Formal Repeatability Protocol

The formal simulation protocol sweeps six target distances: 0.5 m, 1.0 m, 1.5 m, 2.0 m, 2.5 m, and 3.0 m. Each distance is captured five times through repeated fresh-process executions. These executions are not treated as independent physical samples. They are software repeatability checks under a fixed scene, fixed parameterization, and deterministic simulator conditions. Each capture run is executed in a fresh Isaac Sim process/container to reduce risk from stale render products or invalid reused sensor state. For each run, the pipeline writes raw CSV output, a per-run summary, validation output, and figures.

### 4.4 Feasibility Acceptance Criteria

This study defines feasibility before interpreting the results. The simulation pipeline is considered feasible for the current thesis stage only if all of the following criteria are met:

| Criterion | Acceptance threshold | Interpretation |
|---|---|---|
| Run completion | 30/30 UR10-context runs complete | pipeline execution feasibility |
| Raw output completeness | one raw CSV, one summary CSV, and one scene export per run | provenance and reproducibility |
| GMO schema integrity | expected fields and array structure pass validator checks | data-format feasibility |
| Signal-way segmentation | two signal ways preserved with 320 samples each | semantic handling feasibility |
| Process isolation | each run starts from a fresh Isaac Sim/container process | software repeatability control |
| Repeatability tolerance | same-scene repeated outputs show low run-to-run variation and no failed validator checks | controlled-simulation precision, not physical accuracy |
| Claim-boundary compliance | no conversion of GMO sample indices to physical ToF | interpretation integrity |

`validation issues = 0` in this manuscript means that the project-defined data-integrity validator found no schema, completeness, or segmentation issues. It does not imply physical validity against CH201 or against real acoustic measurements.

### 4.5 UR10 End-Effector Context

The UR10-context experiment places an acoustic sensor at a fixed end-effector-like pose. The current flange position is `(1.0, 1.5, 1.0)` m, with a sensor mount offset of `(0.08, 0.0, 0.0)` m, giving sensor position `(1.08, 1.5, 1.0)` m. The sensor forward axis is `+X`, and the target is placed along that axis at the six tested distances.

This is a geometry and protocol contribution, not a robot-control contribution. The UR10 is used as the planned repeatable positioning platform. The current scene does not yet drive a UR10 articulation or solve IK.

### 4.6 CH201-Oriented Comparison Schema

The CH201-oriented analysis maps UR10-context RTX Acoustic outputs into a future comparison layer. The proxy table includes known scene distance, simulation-derived peak and energy features, and threshold index features. The `sim_proxy_distance_m` field is copied from known scene geometry. It is not inferred from `peak_index`, `abs_peak_index`, or `first_threshold_index`.

The real CH201 experiment should compare task-level metrics: measured distance error, valid echo rate, and run-to-run repeatability. A second-stage comparison may include signal strength or confidence if the real CH201 stack exposes those fields.

## 5. Results

### 5.1 UR10-Context Repeatability and Integrity Check

The UR10-context formal repeatability pipeline completed all planned cases. It produced 30 raw CSV files, 30 per-run summary CSV files, and 30 exported USDA scene files. The analyzer reported:

| Output | Value |
|---|---:|
| project validator issues | 0 |
| feature rows | 60 |
| statistics rows | 96 |
| distances | 6 |
| repeats per distance | 5 |
| signal ways | 2 |

The 60 feature rows correspond to six distances, five repeated executions, and two signal ways. The statistics table summarizes four features across each distance and signal way: amplitude mean, energy total, first threshold index, and peak value.

### 5.2 Distance-Dependent Simulation Features

The two signal ways show different feature behavior. In the UR10-context outputs, signal way 1 shows a strong increase in peak amplitude and energy from 1.0 m to 3.0 m. For example, peak value for signal way 1 increases from approximately 664.326 at 1.0 m to 1574.537 at 3.0 m. Energy total for signal way 1 increases from approximately 2.42 million at 1.0 m to 27.58 million at 3.0 m. Signal way 0 is comparatively flat from 1.0 m to 3.0 m, with peak value near 323.427 and first threshold index near 6.

This divergence between signal ways is methodologically important. It shows why the analysis must preserve signal-way segmentation instead of silently choosing one receiver or one main channel. It also supports the cautious interpretation that RTX Acoustic feature behavior is shaped by scene geometry and signal-way structure, not by a simple one-dimensional distance rule.

### 5.3 Repeatability

Run-to-run variation is low in the formal simulation outputs. The values in Table 2 are software repeatability statistics from repeated fresh-process executions, not independent physical observations.

| Distance (m) | Signal way | Mean peak | SD | CV |
|---:|---:|---:|---:|---:|
| 0.5 | 0 | 109.741 | 0.146272 | 0.00133288 |
| 0.5 | 1 | 17.4132 | 0.0530849 | 0.00304855 |
| 1.0 | 0 | 323.427 | 0.000129475 | 4.00323e-07 |
| 1.0 | 1 | 664.326 | 0.000401164 | 6.03866e-07 |
| 1.5 | 0 | 323.427 | 9.74653e-05 | 3.01352e-07 |
| 1.5 | 1 | 1069.83 | 0.00059802 | 5.58988e-07 |
| 2.0 | 0 | 323.427 | 5.45915e-05 | 1.68791e-07 |
| 2.0 | 1 | 1278.23 | 0.000835089 | 6.53317e-07 |
| 2.5 | 0 | 323.427 | 0.000123209 | 3.80950e-07 |
| 2.5 | 1 | 1381.53 | 0.000876019 | 6.34094e-07 |
| 3.0 | 0 | 323.427 | 0.000137499 | 4.25130e-07 |
| 3.0 | 1 | 1574.54 | 0.000221752 | 1.40836e-07 |

For signal way 1, the coefficient of variation for peak value is on the order of `10^-7` to `10^-6` for distances from 1.0 m to 3.0 m. At 0.5 m, the coefficient of variation is higher but still small: approximately 0.00305 for signal way 1 and 0.00133 for signal way 0. These results should be interpreted as controlled-simulation repeatability, not physical sensor repeatability. The low variation likely reflects deterministic or near-deterministic simulation execution under repeated scene construction and does not demonstrate physical robustness.

### 5.4 CH201-Oriented Comparison Schema Integrity Check

The regenerated CH201-oriented proxy table completed successfully with:

| Output | Value |
|---|---:|
| project validator issues | 0 |
| feature rows | 60 |
| statistics rows | 84 |

The proxy report preserves both signal ways and summarizes absolute peak value, energy total, and first threshold index. It also generates a real measurement template for future CH201 data collection. This is a schema and integrity result, not a validation of CH201 physics.

The most important outcome is not that the proxy predicts CH201 distance. It does not. The important outcome is that the project now has a structured bridge between simulation features and future real ToF measurements. The comparison target is task-level behavior: known target distance, measured distance, range error, valid echo rate, and repeatability.

## 6. Discussion

### 6.1 Feasibility of a Non-Visual Simulation Direction

The results support the feasibility of a non-visual acoustic sensing thesis direction. The current AI and robotics trend toward VLMs does not remove the need for non-visual sensing. Instead, it increases the value of clearly bounded alternative sensing pipelines. This project can make a contribution by showing how ultrasonic simulation can be made reproducible, audited, and prepared for physical validation.

The strongest current claim is methodological: a controlled RTX Acoustic raw GMO pipeline can be run, segmented, checked, summarized, and connected to a UR10-context geometry protocol. The work is not yet a completed sim-to-real validation study, but it is a credible simulation-stage foundation for one.

### 6.2 Why Claim Boundaries Matter

The main scientific risk is overclaiming. There are three specific risks. First, `peak_index` and `first_threshold_index` may look like timing features, but they are only array indices until sample timing metadata is verified. Second, CH201 is a ToF sensor candidate, not a raw waveform ground-truth device. Third, UR10 is currently a fixed-pose context, not a driven articulation experiment.

These limitations define the correct thesis scope: simulation evidence, comparison-schema design, and future physical validation must remain separate layers.

### 6.3 Interpretation of Signal-Way Differences

The signal-way difference is one of the most useful findings. If only signal way 0 were plotted, much of the distance-dependent behavior would be missed. If only signal way 1 were plotted, the analysis might overgeneralize a strong monotonic trend. Reporting both signal ways gives a more honest picture of RTX Acoustic output and provides a better basis for future comparison.

### 6.4 Future Physical Experiment

The next physical stage should mount the CH201 on the UR10 end-effector, measure the sensor-to-flange transform, and log synchronized robot and sensor data. The minimum record should include target distance, measured CH201 distance, range error, valid echo, timestamp, UR10 joint state, TCP pose, sensor mount offset, target material, and environment notes. The first comparison should be task-level and statistical. Only after real data is collected should the thesis discuss physical agreement, sim-to-real gap, or calibration.

## 7. Limitations

This study has five major limitations.

First, it is simulation-only. No physical CH201 data has been collected in the current project.

Second, the UR10 scene is fixed-pose. It records a UR10-context sensing geometry but does not yet use driven joint trajectories, IK, measured TCP, or physical calibration.

Third, GenericModelOutput sample indices are not physical ToF measurements. Timing metadata remains unverified.

Fourth, the CH201 proxy is not a sensor model of CH201 internal processing. It is a comparison-planning layer derived from RTX Acoustic features and known scene distances.

Fifth, the literature review is not complete. Official documentation and local project evidence are currently stronger than the peer-reviewed source base. The next draft must expand robotics simulation, ultrasonic sensing, ToF validation, and repeatability-method references.

## 8. Conclusion

This study demonstrates a reproducible simulation-stage pipeline for non-visual robotic ultrasonic sensing using Isaac Sim 6.0 RTX Acoustic. The pipeline captures raw GenericModelOutput data, preserves signal-way segmentation, checks repeated fresh-process executions across six target distances, and extends the setup to a fixed-pose UR10-context end-effector scene. A CH201-oriented comparison schema and real-measurement template prepare the project for future sim-to-real comparison.

The work is best framed as a feasibility and methodology study. It supports the claim that RTX Acoustic can be used to build an auditable simulation pipeline for ultrasonic robotic sensing research. It does not yet support physical validation claims. The next decisive step is to collect real CH201 measurements on the UR10 platform and compare task-level range error, valid echo rate, and repeatability against the simulation-side protocol.

## Figures to Insert

| Figure | Path | Purpose |
|---|---|---|
| Figure 1 | `outputs/ur10_ee_raw_gmo/figures/ur10_peak_amplitude_by_distance.png` | UR10-context peak amplitude by distance and signal way |
| Figure 2 | `outputs/ur10_ee_raw_gmo/figures/ur10_energy_by_distance.png` | UR10-context energy trend by distance and signal way |
| Figure 3 | `outputs/ur10_ee_raw_gmo/figures/ur10_first_threshold_index_by_distance.png` | Index feature by distance; caption must state index is not ToF |
| Figure 4 | `outputs/ch201_sim_proxy/figures/sim_abs_peak_by_distance.png` | CH201 proxy absolute peak feature |
| Figure 5 | `outputs/ch201_sim_proxy/figures/sim_energy_by_distance.png` | CH201 proxy energy feature |
| Figure 6 | `outputs/ch201_sim_proxy/figures/sim_first_threshold_index_by_distance.png` | CH201 proxy threshold index feature |

## Draft References and Evidence Map

Scientific and vendor references need full citation verification before submission.

- S01: NVIDIA Isaac Sim RTX Acoustic Sensor documentation. Supports RTX Acoustic and GMO schema claims.
- S02: TDK InvenSense CH201 official product documentation. Supports CH201 product-level ToF baseline framing.
- A01-A04: Candidate robotics simulation and sim-to-real sources. Support domain-gap, simulator-use, and task-level validation framing after full citation verification.
- A05-A07: Candidate non-visual and ToF robotics sources. Support robot-mounted range sensing, sensor placement, and non-visual complementarity after full citation verification.
- A08-A10: Candidate acoustic/sonar and ToF background sources. Support acoustic complexity, multipath caution, and ToF principles after full citation verification.
- A11: NIST Technical Note 1297. Supports measurement uncertainty and reporting language.
- E01: `outputs/repeatability_raw_gmo`. Supports formal RTX Acoustic raw GMO repeatability evidence.
- E02: `REPEATABILITY_REPORT.md`. Supports corrected signal-way repeatability summaries.
- E03: `outputs/ur10_ee_raw_gmo`. Supports UR10-context formal repeatability outputs.
- E04: `outputs/ch201_sim_proxy`. Supports CH201 proxy and real-measurement schema preparation.
- E05: `METHODOLOGY_AUDIT.md`. Supports claim-boundary and signal-way audit.
- E06: `THESIS_FIGURE_MANIFEST.md`. Supports figure traceability.

## Revision Checklist

- Add peer-reviewed literature on robotics simulation and sim-to-real validation.
- Add peer-reviewed literature on ultrasonic ToF sensing in robotics.
- Verify official NVIDIA RTX Acoustic documentation URL and version.
- Verify CH201 datasheet/product page URL and hardware availability.
- Add target size, material, surface angle, and coordinate definitions.
- Add RTX Acoustic center frequency, bandwidth, pulse configuration, ray parameters, warm-up frames, capture frame, and threshold definition after metadata is verified.
- Document signal-way segmentation evidence and validator check list in the methods section.
- Record Docker image digest, script revision/commit equivalent, and random-seed or determinism controls.
- Justify the 0.5-3.0 m distance sweep against CH201 datasheet range after datasheet verification.
- Add a physical CH201/UR10 experiment section only after real data exists.
- Convert this Markdown draft to thesis chapter, IEEE-style conference paper, or journal format after target venue is selected.
