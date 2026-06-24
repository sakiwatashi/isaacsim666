# Claim Source Map

## Purpose

This map keeps thesis claims tied to either verified sources or local project evidence. It should be consulted before revising `THESIS_MANUSCRIPT_DRAFT.md`.

## Claim Status Legend

| Status | Meaning |
|---|---|
| `supported` | Usable now with the listed source/evidence and stated boundary. |
| `defensible_after_full_read` | Candidate source metadata is verified, but final citation needs full claim-level reading. |
| `local_only` | Supported only by project-generated outputs. |
| `blocked` | Do not claim until missing evidence exists. |

## Map

| Claim | Source / Evidence | Status | Safe wording |
|---|---|---|---|
| Isaac Sim 6.0 provides RTX Acoustic sensor documentation and acoustic output through GenericModelOutput. | S01 | supported | Use as software/API framing. |
| The current project can capture and analyze RTX Acoustic raw GMO outputs across six distances and five fresh-process repeats. | E01, E02, E03, validation reports | local_only | Use only for the tested scene/scripts. |
| The RTX Acoustic output should be treated as signal-way feature streams, not point clouds. | S01 plus local audit E05 | supported | Say the project preserves signal-way semantics. |
| Low run-to-run variation supports software repeatability. | E01-E03, S03 | supported | Say controlled-simulation repeatability, not physical accuracy. |
| Repeatability does not establish real CH201 accuracy. | S03, A01/A02 after full reading | supported / defensible_after_full_read | Keep this boundary explicit. |
| CH201 is a planned ultrasonic ToF baseline. | S02 | supported | Say product-level baseline; do not claim independent performance. |
| CH201 exposes raw waveform data. | none | blocked | Assume no until SDK/datasheet/hardware proves otherwise. |
| CH201 signal strength or confidence is available. | none yet | blocked | Include as conditional logger fields only. |
| `sample_index`, `peak_index`, or `first_threshold_index` is physical ToF. | none | blocked | Keep them as array indices only. |
| Sim-vs-real comparison should start at task level when raw sensor streams differ. | A02 after full reading; CH201 spec; local schema E04 | defensible_after_full_read | Compare range error, valid echo rate, repeatability. |
| Robot-arm-mounted ToF sensors require sensor placement and robot self-detection handling. | A05 after full reading | defensible_after_full_read | Use to justify mount geometry and robot context logging. |
| Non-visual sensing remains useful under transparent, dark, glare, occluded, or privacy-sensitive conditions. | A07 after full reading, general robotics rationale | defensible_after_full_read | Frame as complement to vision, not replacement. |
| Acoustic/sonar simulation requires caution around echo, multipath, and signal formation. | A08/A09 after full reading | defensible_after_full_read | Use for limitations and future validation. |
| ToF sensing requires calibration and careful interpretation. | A10 after full reading | defensible_after_full_read | Keep general, not CH201-specific unless datasheet supports it. |
| PyRoomAcoustics is ground truth for RTX Acoustic. | none | blocked | Keep it as secondary interpretability/history only. |
| UR10 fixed-pose scene validates UR10 articulation accuracy. | none | blocked | Say fixed-pose context only. |
| ARS can be cited as a scientific source for robotics claims. | none | blocked | ARS only supports workflow/process disclosure. |

## Local Evidence IDs

| ID | Artifact | Use |
|---|---|---|
| E01 | `outputs/repeatability_raw_gmo` | Formal RTX Acoustic repeatability data. |
| E02 | `REPEATABILITY_REPORT.md` | Signal-way statistics and claim boundary. |
| E03 | `outputs/ur10_ee_raw_gmo`, `UR10_EE_REPEATABILITY_REPORT.md` | UR10-context simulation outputs. |
| E04 | `outputs/ch201_sim_proxy`, `CH201_SIM_PROXY_REPORT.md` | CH201-oriented schema and proxy features. |
| E05 | `METHODOLOGY_AUDIT.md` | Signal-way and figure/claim audit. |
| E06 | `CH201_REAL_LOGGER_SPEC.md` | Future real logger contract. |
| E07 | `THESIS_FIGURE_MANIFEST.md` | Figure traceability. |

## Claims To Remove Or Avoid In Final Draft

- Any wording implying CH201 validation has already been completed.
- Any wording implying CH201 raw waveform equals RTX Acoustic GMO arrays.
- Any wording implying sample/peak/threshold indices are physical time-of-arrival.
- Any wording implying five fresh-process simulator repeats are independent physical samples.
- Any wording implying PyRoomAcoustics validates RTX Acoustic physics.
- Any wording implying UR10 IK, joint control, or physical TCP calibration has been completed.
