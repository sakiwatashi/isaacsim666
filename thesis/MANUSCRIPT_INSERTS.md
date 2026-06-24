# Manuscript Inserts

## How To Use

These are draft-ready insert blocks for `THESIS_MANUSCRIPT_DRAFT.md`. They should be inserted only after the citation keys are reviewed against `references_candidate.bib` and the source statuses in `LITERATURE_SUPPLEMENT_2026-06-23.md`.

## Insert For Section 3.1: Simulation And Sim-To-Real Validation

Simulation is valuable in robotics because it enables controlled scene construction, repeatable trials, and early testing before physical hardware is available. However, sim-to-real literature consistently warns that the simulator should not be treated as physical truth. Zhao et al. frame sim-to-real transfer as a domain-gap problem in which policies or perception pipelines trained in simulation can degrade when deployed on real robots. Tobin et al. similarly treat the reality gap as a central obstacle and use domain randomization as one strategy for transfer. For this thesis, the implication is narrower but important: RTX Acoustic is evaluated as a repeatable simulation instrument first, and physical agreement must be tested later rather than assumed.

Sensor-simulation validation also suggests that raw simulated and real sensor streams are not always the right first comparison target. Mahajan et al. argue, in a GPS/IMU setting, that downstream task behavior can be a better judge of the sim-to-real gap than direct raw-sensor comparison. This supports the CH201 strategy used here: because RTX Acoustic GMO arrays and CH201 processed ToF outputs are not known to be waveform-equivalent, the future physical comparison should begin with task-level metrics such as range error, valid echo rate, and repeatability.

## Insert For Section 3.2: Non-Visual Robotic Sensing And ToF

Non-visual range sensing should be framed as complementary to camera-centric perception, not as a replacement. Candidate robotics literature supports this positioning. Work on arm-mounted miniature Time-of-Flight sensors highlights that sensors mounted on robot links or end-effectors must account for placement, coverage, and robot self-detections. Low-power ToF and ultrasonic sensing studies in small aerial robots further show that compact range sensors can support localization or obstacle detection under constrained onboard compute and sensing budgets. These sources support the motivation for a UR10-mounted CH201 experiment, while also making clear that the real logger must record robot pose, sensor mount transform, target geometry, and valid/invalid detections.

## Insert For Section 3.3: Acoustic Simulation And Multipath

Acoustic sensing has additional interpretation risks because received features depend on geometry, reflectivity, incidence angle, transducer configuration, signal processing, and multipath. Sonar simulation literature is useful here even when the application domain is underwater rather than in-air ultrasound: it shows that geometry-only or LiDAR-like interpretations can miss acoustic effects such as ground echoes, multipath, and phase-dependent signal formation. Therefore, the RTX Acoustic features in this thesis should remain simulation-side features. Peak amplitude, total energy, and threshold indices are useful for repeatability and trend analysis, but they should not be converted into physical ToF without verified timing semantics.

## Insert For Section 4.6: CH201-Oriented Comparison Schema

The CH201-oriented comparison is intentionally task-level. The simulation proxy records known scene distance and RTX Acoustic-derived features, while the future real dataset should record CH201 measured distance, range error, valid echo status, timestamps, UR10 joint state, TCP pose, sensor-to-flange transform, target material, and environmental notes. The detailed logger contract is defined in `CH201_REAL_LOGGER_SPEC.md`. Conditional fields such as signal strength, confidence, sensor-side timestamp, or raw payload should be used only if the CH201 SDK exposes them and their units are documented.

## Insert For Section 7: Additional Limitation Paragraph

The current literature base is still stronger on methodology than on direct CH201/RTX Acoustic equivalence. Official documentation supports software and product-level facts, while several academic sources support sim-to-real caution, robot-mounted range sensing, and acoustic simulation limitations. However, the project still lacks a verified CH201 datasheet/SDK analysis, peer-reviewed in-air ultrasonic ToF validation sources, and real UR10/CH201 measurements. These gaps do not invalidate the simulation-stage thesis, but they limit the strength of any physical validation claim.

## Insert For Evidence Disclosure / Methods Appendix

Academic Research Suite was used as a workflow aid for literature screening, claim-source mapping, and thesis integrity planning. It was not used as scientific evidence for robotics or acoustics claims. All external sources remain subject to source-level verification before final submission, and local project outputs support only the exact simulated scenes, scripts, distances, and software environment recorded in this repository.
