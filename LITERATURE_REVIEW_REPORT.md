# Literature Review Report

Date: 2026-06-22

Skill route: `academic-research-suite` deep-research / lit-review

Project: Isaac Sim 6.0 RTX Acoustic, UR10 end-effector ultrasonic simulation, and future CH201 real-sensor validation

## 1. Review Purpose

This report records the first structured literature-review pass for the thesis.
It is meant to support manuscript development, not to serve as a final
bibliography. The main objective is to determine whether the current
simulation-only project direction is scientifically defensible and what claims
must remain blocked until real UR10/CH201 data exists.

The review focuses on five questions:

1. Can Isaac Sim / RTX Acoustic be positioned as a reproducible robotics
   simulation tool rather than as physical ground truth?
2. Does sim-to-real literature support task-level comparison when raw simulated
   and real sensor outputs are not equivalent?
3. Is non-visual robotic sensing a credible research direction despite current
   VLM-centered trends?
4. What does the literature imply about ToF, ultrasonic, acoustic, and sonar
   simulation limitations?
5. How should repeatability and uncertainty be reported before physical
   validation exists?

## 2. Search Strategy

Search was performed through open web, official documentation, vendor pages,
and arXiv-style academic search results. This pass did not yet use a paid
database or institutional library access.

Search themes:

- `Isaac Sim` robotics simulation sim-to-real sensor validation
- `RTX Acoustic` Isaac Sim 6.0 GenericModelOutput
- `ultrasonic time-of-flight` robot arm sensor
- `robot manipulator` miniature time-of-flight sensors
- `sonar simulation` multipath echo modeling
- `sim-to-real` sensor simulation validation
- `measurement uncertainty` repeatability reporting

Inclusion criteria:

- Directly relevant to robotics simulation, sensor sim-to-real, ToF sensing,
  ultrasonic/acoustic/sonar simulation, robot-mounted range sensing, or
  measurement uncertainty.
- Useful for claim boundaries in a simulation-only feasibility thesis.
- Official documentation or vendor pages for tool/product facts.

Exclusion criteria:

- Pure VLM/vision-only work with no sensor-validation relevance.
- Marketing pages without useful product or documentation content.
- Sources that support only a broad motivational statement and not a thesis
  method or claim boundary.

## 3. Evidence Classes

| Class | Meaning | Use in thesis |
|---|---|---|
| Official documentation | Tool or standard-maintainer source | Can support software/API/schema or metrology-reporting claims |
| Vendor source | Product-owner description | Can support product identity and declared capabilities, not independent performance |
| Academic candidate | Located and topically relevant, but not fully claim-audited | Can guide draft structure; must be verified before final citation |
| Local evidence | Project-generated outputs and reports | Can support only the exact tested setup and scripts |

## 4. Source Matrix

| ID | Source | Status | Evidence grade | Thesis use |
|---|---|---:|---|---|
| S01 | NVIDIA Isaac Sim 6.0 RTX Acoustic Sensor documentation | verified official | high for API/schema, limited for physics validation | Supports RTX Acoustic and GenericModelOutput framing |
| S02 | TDK InvenSense CH201 official product page | verified vendor | high for product identity, limited for performance validation | Supports CH201 as planned ultrasonic MEMS ToF baseline |
| A01 | Zhao, Queralta, & Westerlund, "Sim-to-Real Transfer in Deep Reinforcement Learning for Robotics: a Survey" | candidate | medium until venue verified | Supports sim-to-real domain-gap framing |
| A02 | Mahajan et al., "Quantifying the Sim2real Gap for GPS and IMU Sensors" | candidate | medium until venue verified | Supports task-level sensor-simulation comparison logic |
| A03 | Narang et al., "Sim-to-Real for Robotic Tactile Sensing via Physics-Based Simulation and Learned Latent Projections" | candidate | medium until venue verified | Supports non-visual sensor-space mapping/calibration framing |
| A04 | Bonetto, Xu, & Ahmad, "GRADE: Generating Realistic And Dynamic Environments for Robotics Research with Isaac Sim" | candidate | medium until venue verified | Supports repeatable Isaac Sim robotics experimentation |
| A05 | Sifferman, Gupta, & Gleicher, "Efficient Detection of Objects Near a Robot Manipulator via Miniature Time-of-Flight Sensors" | candidate | medium until venue verified | Supports robot-mounted ToF placement and self-detection concerns |
| A06 | Muller et al., "Fully On-board Low-Power Localization with Multizone Time-of-Flight Sensors on Nano-UAVs" | candidate | medium until venue verified | Supports low-power ToF as robotic localization input |
| A07 | Hopkins et al., "Real-Time Glass Detection and Reprojection using Sensor Fusion Onboard Aerial Robots" | candidate | medium until venue verified | Supports non-visual sensing around transparent/vision-difficult targets |
| A08 | Wang et al., "2D Forward Looking Sonar Simulation with Ground Echo Modeling" | candidate | medium until venue verified | Supports echo/multipath caution in acoustic simulation |
| A09 | Attia et al., "Towards Realistic 3D Sonar Simulation" | candidate | low-medium; recent and domain differs | Supports acoustic simulation limitation framing |
| A10 | Horaud et al., "An Overview of Depth Cameras and Range Scanners Based on Time-of-Flight Technologies" | candidate | medium until final citation checked | Supports general ToF principles and calibration background |
| A11 | Taylor & Kuyatt, NIST Technical Note 1297 | verified official | high for measurement uncertainty | Supports uncertainty and repeatability reporting language |

## 5. Annotated Notes

### S01 NVIDIA Isaac Sim 6.0 RTX Acoustic

Use this source for software-level claims: Isaac Sim 6.0 includes RTX Acoustic
sensor documentation, the output is handled through GenericModelOutput, and the
project's field interpretation should be tied to the documented schema.

Do not use this source alone to claim that the simulated output is physically
validated against CH201 or that sample indices represent physical
time-of-arrival.

### S02 TDK InvenSense CH201

The official product page supports describing CH201 as an ultrasonic MEMS
Time-of-Flight range sensor and supports its role as a future real baseline.
The page-level product description is enough for early thesis framing.

Before final submission, datasheet and SDK documents must be checked for:

- range limits
- field of view
- interface
- update rate
- valid/invalid echo behavior
- exposed confidence or signal-strength fields
- whether any raw waveform-like data is available

Until then, CH201 should be described as a processed ToF range sensor.

### A01-A04 Simulation and Sim-to-Real

These sources support a conservative simulation thesis. The key lesson is that
simulation is useful for reproducibility, debugging, and controlled evaluation,
but a domain gap remains. For this project, that means the contribution should
be framed as a reproducible RTX Acoustic simulation pipeline and future
sim-to-real protocol, not as completed physical validation.

The most useful thesis sentence from this group is:

> The simulator is evaluated as a repeatable experimental instrument whose
> outputs will later be compared against physical sensing at the task level.

### A05-A07 Robot-Mounted ToF and Non-Visual Sensing

These sources support the planned UR10/CH201 direction. A sensor mounted on a
robot arm is not the same as an isolated bench sensor. The experiment must
track self-detections, mounting geometry, target pose, sensor field of view, and
the robot's own repeatability.

For this project, the real CH201 logger should record at minimum:

- target distance
- CH201 measured distance
- valid echo flag
- timestamp
- UR10 joint state
- TCP pose
- sensor-to-flange transform
- target material and surface angle
- temperature or environment notes

### A08-A10 Acoustic, Sonar, and ToF Background

These sources support the acoustic caution language. Echoes and multipath mean
that acoustic feature trends should not be reduced to a single geometric range
rule. This is especially important because the current RTX Acoustic features
show different behavior across the two signal ways.

The thesis should continue reporting both signal ways. Dropping one signal way
would weaken the evidence and could hide behavior that matters for future
sim-to-real interpretation.

### A11 Measurement Uncertainty

NIST TN 1297 supports the thesis language around uncertainty and repeatability.
The current simulation results can be reported as controlled-simulation
repeatability. They cannot be reported as measurement accuracy against the real
world.

## 6. Preliminary Synthesis

The current thesis direction is viable if it is framed as a methodology and
feasibility study. The literature supports four defensible claims:

1. Simulation is a valid early-stage robotics research tool when its limits are
   explicit.
2. Sim-to-real validation should account for domain gap, and task-level
   comparison is defensible when raw sensor streams differ.
3. Non-visual sensing remains scientifically relevant because visual systems
   have known failure conditions.
4. Acoustic and ToF sensing require calibration, geometry tracking, and careful
   uncertainty reporting.

The literature does not support three stronger claims yet:

1. RTX Acoustic output has been physically validated against CH201.
2. CH201 output is waveform-equivalent to RTX Acoustic GMO arrays.
3. GMO sample indices can be interpreted as physical time-of-arrival in the
   current project.

## 7. Claim-to-Source Map

| Thesis claim | Current support | Status |
|---|---|---|
| Isaac Sim 6.0 RTX Acoustic can produce acoustic GenericModelOutput data | S01 plus local scripts | supported as software/API claim |
| The current project has repeatable simulation outputs over six distances and five repeats | E01-E06 | supported for current setup |
| CH201 is a reasonable future ultrasonic ToF baseline | S02 | supported as product-framing claim |
| CH201 and RTX Acoustic should be compared at task level first | A02, S02, local claim-boundary audit | defensible, needs full citation verification |
| UR10 end-effector sensing requires mount and pose logging | A05 plus robotics-method logic | defensible, needs full citation verification |
| Acoustic simulation may be affected by echo and multipath assumptions | A08-A09 | defensible, needs full citation verification |
| Repeatability does not equal physical accuracy | A11 plus local evidence | supported |

## 8. Recommended Next Literature Work

Priority 1: verify and fully read A05, because robot-arm-mounted ToF sensing is
the closest conceptual match to the planned UR10/CH201 experiment.

Priority 2: obtain the official CH201 datasheet and SDK documentation. This is
more important than adding many general ultrasonic papers because it determines
the real logger schema.

Priority 3: add one or two peer-reviewed ultrasonic ranging papers that discuss
angle, material, range error, valid echo rate, or multipath in air.

Priority 4: add robotics measurement or calibration sources for TCP transform,
sensor extrinsic calibration, and robot repeatability.

Priority 5: convert the candidate source list into a formal BibTeX file only
after DOI/arXiv IDs and venues are verified.

## 9. Professor-Level Assessment

The research idea is timely because it deliberately goes against the
camera/VLM-centered default while still connecting to modern simulation tools.
That is a defensible thesis direction. The current project is strongest when it
claims to provide a reproducible non-visual sensing simulation pipeline and a
careful bridge toward physical validation.

The main academic risk is not lack of novelty; it is overclaiming. The thesis
must not present simulation repeatability as real-sensor accuracy. It should
state clearly that the current contribution is simulation-stage feasibility and
protocol preparation. The future UR10/CH201 experiment is the validation stage.

If the next step adds real CH201 data with a disciplined logger and uncertainty
reporting, the work can become a solid applied robotics methodology thesis.

## 10. Source URLs To Verify For Final Bibliography

Official and vendor sources:

- S01 NVIDIA Isaac Sim 6.0 RTX Acoustic Sensor documentation:
  `https://docs.isaacsim.omniverse.nvidia.com/6.0.0/sensors/isaacsim_sensors_rtx_acoustic.html`
- S02 TDK InvenSense CH201 product page:
  `https://invensense.tdk.com/en-us/products/chirp-ultrasonic/ch201`
- A11 NIST Technical Note 1297:
  `https://www.nist.gov/pml/nist-technical-note-1297`

Candidate academic sources requiring DOI/arXiv/venue verification:

- A01 Zhao, Queralta, & Westerlund, "Sim-to-Real Transfer in Deep Reinforcement
  Learning for Robotics: a Survey"
- A02 Mahajan et al., "Quantifying the Sim2real Gap for GPS and IMU Sensors"
- A03 Narang et al., "Sim-to-Real for Robotic Tactile Sensing via Physics-Based
  Simulation and Learned Latent Projections"
- A04 Bonetto, Xu, & Ahmad, "GRADE: Generating Realistic And Dynamic
  Environments for Robotics Research with Isaac Sim"
- A05 Sifferman, Gupta, & Gleicher, "Efficient Detection of Objects Near a Robot
  Manipulator via Miniature Time-of-Flight Sensors"
- A06 Muller et al., "Fully On-board Low-Power Localization with Multizone
  Time-of-Flight Sensors on Nano-UAVs"
- A07 Hopkins et al., "Real-Time Glass Detection and Reprojection using Sensor
  Fusion Onboard Aerial Robots"
- A08 Wang et al., "2D Forward Looking Sonar Simulation with Ground Echo
  Modeling"
- A09 Attia et al., "Towards Realistic 3D Sonar Simulation"
- A10 Horaud et al., "An Overview of Depth Cameras and Range Scanners Based on
  Time-of-Flight Technologies"
