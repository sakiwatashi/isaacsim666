# Literature Matrix

## Purpose

This matrix tracks sources for the thesis. It separates verified official
documentation, candidate academic literature, and sources that still require
claim-level reading.

## Source Status Legend

- `verified_official`: official documentation or vendor page was checked
- `candidate`: relevant source identified but not yet claim-audited
- `needs_full_read`: source should not be cited for a specific claim yet
- `local_project_evidence`: project-generated data/report

## Verified Official Sources

| ID | Source | Type | Relevance | Verified claims usable now | Caution |
|---|---|---|---|---|---|
| S01 | NVIDIA Isaac Sim RTX Acoustic Sensor documentation | official docs | Core source for RTX Acoustic/GMO schema | RTX Acoustic simulates ultrasonic wave propagation at render time on RTX hardware; outputs go to GenericModelOutput; acoustic outputs are signal ways rather than point clouds; `x/y/z/scalar` map to transmitter mount ID, receiver mount ID, channel ID, and amplitude sample value. | Does not by itself verify sample duration or physical time-of-arrival for our captured arrays. |
| S02 | TDK InvenSense CH201 official product page | official vendor | Core source for real ToF baseline | CH201 is a MEMS ultrasonic Time-of-Flight range sensor; EV_MOD_CH201-00-01 appears in the official product page assets; page data describes MEMS ultrasonic ToF sensing with DSP ASIC in a 3.5 x 3.5 mm package. | Vendor page does not mean CH201 outputs raw waveform; treat as processed ToF baseline unless SDK proves otherwise. Range/interface details should be verified from datasheet or SDK before final thesis wording. |
| S03 | Imbad0202 Academic Research Skills for Claude Code | tool documentation | Process/tool support | Full academic workflow concept: research, write, integrity check, review, revise, finalize; repo points Codex users to the Codex-native sibling distribution. | Not a scientific source for thesis claims; cite only if documenting AI-assisted workflow. |
| S04 | Imbad0202 Academic Research Skills for Codex | tool documentation | Process/tool support | Codex-native package exposes `academic-research-suite` with workflows for research, academic paper, reviewer, pipeline, and experiment-agent. | CC BY-NC; do not copy large templates verbatim into thesis. Use as workflow aid. |

## Deep Research Lit-Review Pass 2026-06-22

Search mode: `academic-research-suite` deep-research / lit-review, manually executed in Codex.

Search themes:

- Isaac Sim / RTX Acoustic official source verification
- sim-to-real and sensor simulation validation
- robot-mounted ToF/non-visual sensing
- acoustic/sonar simulation and multipath caveats
- repeatability and measurement uncertainty methodology

### Candidate Academic Sources

| ID | Source | Type | Relevance | Usable claim now | Status / caution |
|---|---|---|---|---|---|
| A01 | Zhao, Queralta, & Westerlund, "Sim-to-Real Transfer in Deep Reinforcement Learning for Robotics: a Survey" | survey preprint | Frames sim-to-real gap and transfer strategies in robotics. | Simulation is useful but real-world transfer is limited by domain gap; do not assume simulation performance equals real performance. | Candidate; verify publication venue before final citation. |
| A02 | Mahajan et al., "Quantifying the Sim2real Gap for GPS and IMU Sensors" | sensor-validation preprint | Directly relevant to evaluating sensor simulation at task level. | Raw simulated and raw real sensor streams may not be the right comparison; downstream task performance can be used as a judge of sensor-simulation gap. | Candidate; useful conceptual support for CH201 task-level comparison, but not acoustic-specific. |
| A03 | Narang et al., "Sim-to-Real for Robotic Tactile Sensing via Physics-Based Simulation and Learned Latent Projections" | robotic sensing preprint | Non-visual sensing sim-to-real example. | Sensor sim-to-real often needs learned mapping/calibration between simulated and real sensor spaces. | Candidate; tactile modality differs from ultrasonic sensing. |
| A04 | Bonetto, Xu, & Ahmad, "GRADE: Generating Realistic And Dynamic Environments for Robotics Research with Isaac Sim" | Isaac Sim application preprint | Supports Isaac Sim as a robotics simulation and synthetic-data environment. | Repeatable simulation environments can support robotics experiments, but sim-to-real gaps remain. | Candidate; visual/dynamic scene emphasis, not acoustic. |
| A05 | Sifferman, Gupta, & Gleicher, "Efficient Detection of Objects Near a Robot Manipulator via Miniature Time-of-Flight Sensors" | robot-arm ToF preprint | Closest match to arm-mounted ToF sensing. | Arm-mounted ToF sensors must account for robot self-detections and sensor placement; empirical modeling is needed for reliable detection around robot links. | Candidate; likely important for UR10/CH201 framing; verify final publication status. |
| A06 | Muller et al., "Fully On-board Low-Power Localization with Multizone Time-of-Flight Sensors on Nano-UAVs" | low-power ToF robotics preprint | Shows ToF range sensing as low-power robotic localization input. | Low-resolution ToF sensors can support onboard localization under resource constraints. | Candidate; UAV and optical ToF context differs from CH201 ultrasonic ToF. |
| A07 | Hopkins et al., "Real-Time Glass Detection and Reprojection using Sensor Fusion Onboard Aerial Robots" | non-visual/ToF/ultrasonic robotics preprint | Supports non-visual sensing for transparent obstacles. | ToF and ultrasonic sensing can complement visual/depth failures around transparent materials. | Candidate; aerial robotics context differs from UR10. |
| A08 | Wang et al., "2D Forward Looking Sonar Simulation with Ground Echo Modeling" | acoustic simulation preprint | Supports multipath/echo caveats in acoustic simulation. | Acoustic simulation must consider echo artifacts and multipath rather than simple geometric range only. | Candidate; underwater sonar differs from air ultrasound but conceptually useful. |
| A09 | Attia et al., "Towards Realistic 3D Sonar Simulation" | acoustic simulation preprint | Recent Isaac Sim-related sonar simulation source. | Geometry-only sonar-like rendering can miss acoustic phenomena such as multipath and phase effects; sim-to-real gap remains. | Candidate; very recent preprint, underwater sonar, not CH201. |
| A10 | Horaud et al., "An Overview of Depth Cameras and Range Scanners Based on Time-of-Flight Technologies" | ToF survey preprint | General ToF principles and calibration background. | ToF sensing can be pulse-based or continuous-wave/phase-based; calibration matters. | Candidate; optical ToF focus, not ultrasonic CH201. |
| A11 | Taylor & Kuyatt, NIST Technical Note 1297 | metrology guidance | Measurement uncertainty and reporting basis. | Measurement results should report uncertainty; repeatability statistics should be treated as precision evidence, not truth validation. | Official metrology guidance; use for method/reporting language. |

### Source Verification Notes

- `S01` is verified against the Isaac Sim 6.0 RTX Acoustic documentation page.
- `S02` official URL resolves and page data contains CH201 product fields, but datasheet-level performance claims still need direct datasheet verification.
- `A01-A10` were located through open web/arXiv search. Treat as candidate academic sources until full-text reading and venue verification.
- `A11` is official NIST guidance and suitable for methodology language.

### Preliminary Synthesis

The literature supports the current thesis framing in four ways. First,
sim-to-real literature repeatedly warns that simulation must not be treated as
physical truth without validation. Second, sensor-simulation validation work
supports comparing at the downstream task level when raw simulated and real
sensor streams are not directly equivalent. Third, robot-mounted ToF sensing
literature supports the need to model robot self-detections, sensor placement,
and calibration rather than treating the sensor as isolated. Fourth,
acoustic/sonar simulation literature supports the claim that multipath and
signal formation complicate simple geometric interpretations.

For this project, the strongest literature-backed claim is methodological: RTX
Acoustic can be evaluated as a reproducible simulation pipeline and then
connected to CH201 through task-level validation metrics. The current literature
does not support claiming waveform equivalence between RTX Acoustic GMO and
CH201 output, nor does it support claiming physical time-of-arrival from GMO
array indices.

## Local Project Evidence

| ID | Artifact | Type | Supports | Status |
|---|---|---|---|---|
| E01 | `outputs/repeatability_raw_gmo` | raw/summarized experiment output | 6-distance x 5-repeat RTX Acoustic raw GMO repeatability | validation `issues=0` |
| E02 | `REPEATABILITY_REPORT.md` | generated report | repeatability statistics across both signal ways | regenerated after signal-way audit |
| E03 | `outputs/ur10_ee_raw_gmo` | raw/summarized experiment output | UR10 end-effector RTX Acoustic pilot at 0.5-3.0 m | pilot only, 1 run per distance |
| E04 | `outputs/ch201_sim_proxy` | derived analysis output | CH201-aligned ToF baseline proxy schema and simulation features | validation `issues=0` |
| E05 | `METHODOLOGY_AUDIT.md` | audit report | plot/signal-way/claim-boundary audit | current integrity gate |
| E06 | `THESIS_FIGURE_MANIFEST.md` | traceability manifest | usable vs legacy figures | current figure gate |

## Candidate Academic Literature To Search Next

| Topic | Search intent | Required evidence |
|---|---|---|
| robotics simulation and sim-to-real validation | Position Isaac Sim-based sensor simulation within robotics methodology | peer-reviewed versions of A01-A04; task-level validation language |
| ultrasonic ToF sensing in robotics | Frame CH201 as real ToF baseline and compare with active ultrasonic sensing literature | CH201-specific datasheet/application notes; peer-reviewed ultrasonic ToF sources |
| robot-arm-mounted sensors | Justify UR10 end-effector as repeatable sensor positioning platform | robot arm calibration, TCP/sensor transform, repeatable positioning |
| acoustic/ultrasonic simulation limitations | Avoid overclaiming RTX Acoustic as physical ground truth | multipath, signal processing, waveform vs task-level validation |
| repeatability statistics | Support CV/std/checksum reporting and deterministic-output interpretation | NIST/JCGM/ISO 5725 definitions and reporting standards |

## Search Strings

- `"Isaac Sim" robotics simulation sim-to-real sensor validation`
- `"ultrasonic time-of-flight" robot arm sensor repeatability`
- `"ultrasonic sensor" "time-of-flight" robotics obstacle detection repeatability`
- `"sim-to-real" sensor simulation validation methodology`
- `"robot end-effector" ultrasonic sensor distance measurement`
- `"repeatability" "coefficient of variation" measurement system analysis`

## Citation Rules For This Thesis

1. Official docs can support API/schema/hardware-description claims, not
   experimental conclusions.
2. Vendor pages can support product capability and interface claims, not
   independent performance validation.
3. Project outputs support only the exact scene, scripts, distances, and
   hardware/software versions recorded.
4. Every claim about physical CH201 performance must wait for the real UR10
   experiment or an external peer-reviewed source.
5. Every claim about RTX Acoustic physical timing must remain blocked until
   sample duration and timing semantics are verified.
