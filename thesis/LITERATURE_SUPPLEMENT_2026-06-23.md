# Literature Supplement 2026-06-23

## Material Passport

- project_id: `isaac_acoustic_research`
- route: `academic-research-suite` deep-research / literature-strategy / source-verification style pass
- date: 2026-06-23
- status: supplementary working material, not final bibliography
- research_frame: Isaac Sim 6.0 RTX Acoustic raw GMO repeatability, UR10 fixed-pose ultrasonic sensing context, and future CH201 real ToF validation

## Search Strategy

Search sources used in this pass:

- official documentation and vendor/product pages
- arXiv records for candidate academic sources
- NIST official metrology guidance
- local ARS package files and upstream repository metadata

Search themes:

- robotics sim-to-real and domain gap
- sensor simulation validation and task-level comparison
- Isaac Sim as robotics simulation infrastructure
- robot-mounted miniature ToF sensors
- non-visual sensing for vision-difficult cases
- acoustic/sonar simulation and multipath limitations
- ToF principles and calibration
- repeatability and measurement uncertainty

Inclusion criteria:

- directly supports the thesis framing, method, claim boundary, or future CH201/UR10 protocol
- traceable to an official page, arXiv record, or local project artifact
- useful for a master's thesis even if final claim-level reading remains required

Exclusion criteria:

- vision-only work with no sensor-validation implication
- broad marketing material without product/specification relevance
- sources that only support generic motivation and not a thesis claim

## Source Status Legend

| Status | Meaning |
|---|---|
| `verified_official` | Official documentation, standard, or vendor page checked; usable for limited factual claims. |
| `verified_metadata` | Bibliographic metadata verified from arXiv or official project page; claim-level use still requires full reading. |
| `candidate` | Topically useful but not final-citation ready. |
| `local_evidence` | Project-generated data/report; supports only this setup. |
| `blocked` | Do not use for final claim until missing evidence is resolved. |

## Usable Source Set

| ID | Source | Status | Best thesis use | Claim boundary |
|---|---|---|---|---|
| S01 | NVIDIA Isaac Sim 6.0 RTX Acoustic Sensor documentation | verified_official | RTX Acoustic / GenericModelOutput software framing. | Does not prove physical validity or CH201 agreement. |
| S02 | TDK InvenSense CH201 product page | verified_official/vendor | CH201 product identity, EV_MOD_CH201-00-01 planning, I2C/range/FoV product-page framing. | Does not prove raw waveform availability or independent performance. |
| S03 | Taylor & Kuyatt, NIST Technical Note 1297 | verified_official | Measurement uncertainty, repeatability reporting, uncertainty language. | Not robotics-specific; use for reporting principles. |
| S04 | Academic Research Skills / ARS local package and upstream repository | verified_official/software | Workflow disclosure and research process notes. | Not evidence for robotics, acoustics, or sensor claims. |
| A01 | Zhao, Queralta, & Westerlund, 2020, sim-to-real DRL survey | verified_metadata | Domain gap and simulation-to-real transfer framing. | DRL-heavy; not acoustic-specific. |
| A02 | Mahajan et al., 2024, GPS/IMU sim2real gap | verified_metadata | Supports task-level sensor simulation comparison. | GPS/IMU modality differs from ultrasonic ToF. |
| A03 | Narang et al., 2021, tactile sim-to-real | verified_metadata | Non-visual sensing sim-to-real and latent mapping/cross-modal calibration. | Tactile modality differs from ultrasound. |
| A04 | Bonetto, Xu, & Ahmad, 2023, GRADE / Isaac Sim | verified_metadata | Isaac Sim robotics experiment repeatability and controllable simulation environments. | Visual/dynamic environment focus. |
| A05 | Sifferman, Gupta, & Gleicher, 2025, robot manipulator miniature ToF sensors | verified_metadata | Closest support for arm-mounted range sensors and robot self-detection issues. | Recent preprint; final venue/full text should be checked. |
| A06 | Muller et al., 2022, multizone ToF on nano-UAVs | verified_metadata | Low-power ToF range sensing as robotic localization input. | UAV and optical ToF context differs. |
| A07 | Hopkins et al., 2025, glass detection with ToF + ultrasonic fusion | verified_metadata | Non-visual sensing motivation for transparent/vision-difficult environments. | Aerial robot context differs from UR10. |
| A08 | Wang et al., 2023, 2D forward-looking sonar simulation | verified_metadata | Echo and multipath caution for acoustic simulation. | Underwater sonar differs from in-air ultrasonic CH201. |
| A09 | Attia et al., 2026, realistic 3D sonar simulation in Isaac Sim | verified_metadata | Recent acoustic simulation limitation and sim-to-real gap framing. | Very recent preprint, underwater sonar, not CH201. |
| A10 | Horaud et al., 2020, ToF camera/range scanner overview | verified_metadata | General ToF principles and calibration concepts. | Optical ToF focus, not ultrasonic CH201. |
| A11 | Tobin et al., 2017, domain randomization | verified_metadata | Foundational reality-gap/domain-randomization framing. | Vision/RGB simulation, not ultrasonic sensing. |
| A12 | Gao et al., 2026, Isaac Sim survey | candidate | Recent Isaac Sim overview and limitations. | Very recent preprint; use only as optional context. |

## Recommended Source Priority

Priority 1, use now with clear limits:

- S01 NVIDIA RTX Acoustic docs
- S02 TDK CH201 product page
- S03 NIST TN 1297
- E01-E06 local project evidence from the root literature matrix

Priority 2, use in related work after full reading:

- A01 Zhao et al. for sim-to-real domain gap
- A02 Mahajan et al. for task-level sensor-simulation comparison
- A05 Sifferman et al. for robot-mounted miniature ToF sensors
- A08/A09 for acoustic simulation limitations
- A10 for ToF principles and calibration

Priority 3, optional contextual support:

- A03 tactile sim-to-real as non-visual sensing analogy
- A04/A12 Isaac Sim as robotics simulation infrastructure
- A06/A07 low-power ToF/ultrasonic sensing in small robots
- A11 domain randomization as foundational reality-gap background

## Synthesis For The Thesis

The literature supports the thesis if the contribution is described as a simulation-stage methodology. The strongest support is not that RTX Acoustic is physically accurate. The strongest support is that robotics simulation is valuable but must be bounded by sim-to-real gap awareness; sensor simulation may require task-level comparison rather than raw-stream equivalence; robot-mounted range sensors require careful geometry, self-detection, and calibration controls; and acoustic sensing cannot be reduced to a simple geometric range model because echo and multipath effects matter.

This directly supports the current thesis position:

- RTX Acoustic raw GMO outputs are treated as simulation feature streams.
- Signal-way segmentation is part of the data semantics and must be preserved.
- Repeatability statistics are controlled-simulation precision evidence, not physical accuracy evidence.
- CH201 should be treated as a processed ToF baseline unless SDK evidence proves raw waveform access.
- The first real comparison should use task-level metrics: range error, valid echo rate, and repeatability.

## Gaps Still Blocking A Strong Final Thesis

1. CH201 datasheet and SDK fields are still not fully verified.
2. The real CH201 logger has not been implemented or run.
3. Peer-reviewed in-air ultrasonic ToF robotics sources are still underrepresented.
4. UR10 TCP/extrinsic calibration literature should be added before the physical experiment section is finalized.
5. Isaac Sim RTX Acoustic official documentation supports API/schema claims, but not physical validation claims.

## Search URLs Used

Official/vendor/software:

- NVIDIA RTX Acoustic docs: `https://docs.isaacsim.omniverse.nvidia.com/6.0.0/sensors/isaacsim_sensors_rtx_acoustic.html`
- TDK InvenSense CH201: `https://www.invensense.tdk.com/en-us/products/chirp-ultrasonic/ch201`
- NIST TN 1297: `https://www.nist.gov/pml/nist-technical-note-1297`
- Academic Research Skills GitHub: `https://github.com/Imbad0202/academic-research-skills`
- ARS DOI: `https://doi.org/10.5281/zenodo.20696614`

Candidate academic source records:

- A01 `https://arxiv.org/abs/2009.13303`
- A02 `https://arxiv.org/abs/2403.11000`
- A03 `https://arxiv.org/abs/2103.16747`
- A04 `https://arxiv.org/abs/2303.04466`
- A05 `https://arxiv.org/abs/2509.16122`
- A06 `https://arxiv.org/abs/2212.00710`
- A07 `https://arxiv.org/abs/2510.06518`
- A08 `https://arxiv.org/abs/2304.08146`
- A09 `https://arxiv.org/abs/2606.06130`
- A10 `https://arxiv.org/abs/2012.06772`
- A11 `https://arxiv.org/abs/1703.06907`
- A12 `https://arxiv.org/abs/2606.03551`
