# Project State Handoff

This document describes the current state of the Isaac acoustic research
project as of 2026-06-22. It is meant to be readable by a professor, labmate, or
future assistant who needs to understand what has actually been done, what is
safe to claim, what remains unfinished, and where the important files are. It is
not a marketing summary and it should not be treated as a final thesis chapter.

The project is located at `/home/lab109/song/isaac_acoustic_research`. The broad
research direction is to study ultrasonic sensing for robotics using Isaac Sim
6.0 RTX Acoustic, with a UR10 robot arm as the repeatable sensor-positioning
platform and a TDK InvenSense CH201 module as the planned real-world ultrasonic
Time-of-Flight baseline. The current work should be understood as an
experiment-backed thesis pipeline rather than a completed physical sim-to-real
validation. The simulation side has become substantially more mature than the
physical side. The physical UR10 and CH201 work is planned, but real CH201 data
has not yet been collected inside this project.

The central technical distinction in the project is between RTX Acoustic raw
GenericModelOutput data and real CH201 Time-of-Flight output. Isaac Sim RTX
Acoustic produces `GenericModelOutput` signal-way samples. In the official
acoustic GMO semantics, the element fields `x`, `y`, `z`, and `scalar` represent
transmitter mount ID, receiver mount ID, channel ID, and amplitude sample value.
The data is not a LiDAR-like point cloud. It is a set of amplitude samples per
transmitter-receiver-channel signal way. In contrast, the selected physical
sensor path, TDK InvenSense EV_MOD_CH201-00-01 / CH201, is treated as a real
ultrasonic ToF baseline. That means it is appropriate for measured distance,
valid echo rate, signal strength or confidence if exposed, and repeatability
statistics. It is not treated as raw waveform ground truth for RTX Acoustic.

The most important completed simulation result is the formal RTX Acoustic raw
GMO repeatability pipeline. It writes to `outputs/repeatability_raw_gmo`. This
pipeline covers six target distances: 0.5, 1.0, 1.5, 2.0, 2.5, and 3.0 meters.
Each distance has five independent repeat runs. Each capture run was executed in
a fresh Isaac Sim 6.0 container/process because earlier work showed that
reusing one process across stages could lead to stale render products or invalid
GMO data. The formal output contains 30 raw CSV files and 30 per-run summary CSV
files. The analyzer generates `features/repeatability_features.csv`,
`repeatability_summary.csv`, validation output, and figures. The current
validation report says `issues=0`, `feature_rows=60`, and `stats_rows=96`. The
60 feature rows come from 6 distances x 5 repeats x 2 signal ways.

The formal repeatability analyzer is `scripts/analyze_repeatability.py`. It was
audited after a plotting issue was found in the later CH201 proxy work. The
important fix is that the repeatability figures and `REPEATABILITY_REPORT.md`
now include every available signal way, rather than silently showing only one
main receiver or one signal way. The formal repeatability report is
`REPEATABILITY_REPORT.md`. It should be preferred over older room-geometry pilot
summaries because it uses corrected signal-way segmentation based on
`numSgws` and `numSamplesPerSgw`. The formal report still does not interpret
sample indices as physical time. `sample_index`, `peak_index`, and
`first_threshold_index` remain array indices because no verified
`sample_duration_ns` has been recovered from the captured metadata.

The project also contains a UR10 end-effector acoustic simulation pilot. The
UR10 USD asset was generated from the built-in Isaac Sim 6.0 UR10 URDF and is
stored under `assets/ur10/ur10/ur10.usda`, with payload files under
`assets/ur10/ur10/payloads/`. The UR10 pilot script is
`scripts/experiment_4_ur10_ee_acoustic_capture.py`, and the runner is
`scripts/run_ur10_ee_acoustic_pipeline.sh`. The Makefile target is
`make ur10-ee-acoustic`. The UR10 is not being used as a control-theory
contribution here. It is being used as a repeatable positioning platform for an
end-effector-mounted ultrasonic sensor. This distinction matters for the thesis:
the robotics claim is about repeatable sensor placement and geometry recording,
not about a novel manipulator controller.

The UR10 pilot uses a fixed end-effector sensor pose. The flange position is
`(1.0, 1.5, 1.0)` meters. The sensor mount offset from the flange is
`(0.08, 0.0, 0.0)` meters. The resulting sensor position is
`(1.08, 1.5, 1.0)` meters, and the sensor forward axis is `+X`. The target is
placed along the sensor forward axis at the same six distances used in the
repeatability experiment. The pilot produced valid GMO at all six distances.
Each pilot raw CSV has 640 data rows, organized as two signal ways of 320
samples each. The corresponding output directory is `outputs/ur10_ee_raw_gmo`,
and the exported scenes are under `scenes/ur10_ee_raw_gmo`. This is still a
pilot, because it currently has one run per distance and does not yet solve IK,
drive the articulation, or use a measured physical CH201-to-flange transform.

After the physical sensor discussion, the real sensor direction was narrowed to
TDK InvenSense EV_MOD_CH201-00-01 / CH201. The CH201 is being treated as a
real ToF ultrasonic baseline rather than a waveform sensor. This decision is
recorded in `UR10_SIM_TO_REAL_PLAN.md`, `CH201_SIMULATION_ALIGNMENT.md`, and
`ARS_THESIS_PIPELINE.md`. The current practical implication is that the real
experiment should log `target_distance_m`, `measured_distance_m`,
`range_error_m`, `valid_echo`, timestamps, UR10 joint positions, TCP pose,
sensor mount offset, target material, and optional CH201 signal strength or
confidence fields if available. It should not claim to record raw acoustic
waveform unless the CH201 SDK or hardware stack demonstrably exposes such data.

To prepare for CH201 without yet having physical CH201 data, a simulation proxy
analysis layer was added. The script is `scripts/analyze_ch201_sim_proxy.py`,
and the runner is `scripts/run_ch201_sim_proxy.sh`. The Makefile target is
`make ch201-sim-proxy`. It reads the existing UR10 raw GMO pilot and writes
`outputs/ch201_sim_proxy`. This output contains
`features/ch201_sim_proxy_features.csv`, `ch201_sim_proxy_summary.csv`,
`schemas/ch201_real_measurement_template.csv`, figures, validation output, and
`CH201_SIM_PROXY_REPORT.md`. The validation report currently says `issues=0`,
`feature_rows=12`, and `stats_rows=84`. The 12 rows are 6 distances x 2 signal
ways. The simulation proxy uses the known scene distance as
`sim_proxy_distance_m`; it does not infer distance from `peak_index`,
`abs_peak_index`, or `first_threshold_index`.

There was an important plot audit. The first CH201 proxy figures plotted only
`signal_way_index=0`. That signal way had a near-step profile where 0.5 m was
different but 1.0-3.0 m was almost flat, which made the three figures look
nearly identical. This was a real analysis presentation bug. It was fixed so
that CH201 proxy figures now plot both signal ways with a legend, and the
report lists both signal ways. After that, the same class of error was searched
for elsewhere. The formal repeatability analyzer was also found to summarize
only one main receiver/signal way in its figures and report. That was fixed and
the formal repeatability outputs were regenerated. These corrections are
documented in `METHODOLOGY_AUDIT.md`.

The early Experiment 1 and Experiment 1B room-geometry outputs should be handled
carefully. They are useful as pilot history but not as formal thesis evidence.
Those early outputs were generated before the corrected GMO signal-way
segmentation was implemented and contain a legacy `639/1` receiver split. Later
formal work showed that the correct acoustic GMO segmentation for the tested
setup is two signal ways with 320 samples each. Because of this, old output
folders such as `outputs/analysis`, `outputs/analysis_1b`, and
`outputs/analysis_2b_dense_comparison` should not be used as formal evidence
for signal-way behavior. Audit reruns were created under
`outputs/analysis_audit_legacy_selection` and
`outputs/analysis_2b_dense_audit_legacy_selection` to label the legacy
selection rule explicitly. The corrected formal evidence should come from
`outputs/repeatability_raw_gmo`, `outputs/ur10_ee_raw_gmo`, and
`outputs/ch201_sim_proxy`.

The project now includes a thesis-facing figure manifest at
`THESIS_FIGURE_MANIFEST.md`. This file distinguishes figures that are acceptable
for formal thesis use from figures that should be treated as pilot or audit
history. The formal repeatability figures under
`outputs/repeatability_raw_gmo/figures` are usable, with the caveat that sample
indices are not physical time-of-arrival. The CH201 proxy figures under
`outputs/ch201_sim_proxy/figures` are usable for planning and task-level
comparison framing, with the caveat that CH201 is a ToF baseline and not raw
waveform ground truth. The manifest also provides caption language that should
be copied or adapted whenever these figures are used.

The current thesis framing is described in `ARS_THESIS_PIPELINE.md`. The
candidate research question is: how can Isaac Sim 6.0 RTX Acoustic
GenericModelOutput be used to build a reproducible simulation pipeline for UR10
end-effector ultrasonic sensing, and how should its feature-level outputs be
compared with a real CH201 ToF ultrasonic baseline without making unsupported
waveform-equivalence claims? The current stage is treated as ARS Stage 1.5:
experiment-backed research framing and evidence audit before manuscript
drafting. This means the data pipeline and claim boundaries are being locked
down before a full thesis draft is written.

Academic Research Suite for Codex has been installed at
`/home/lab109/.codex/skills/academic-research-suite`. The original repository
provided by the user was `Imbad0202/academic-research-skills`, which is the
Claude Code distribution. The repository itself points Codex users to the
sibling Codex package `Imbad0202/academic-research-skills-codex`, so the Codex
version was installed instead. The suite is being used as a workflow and
integrity-check framework. It is not being treated as a scientific source for
the acoustic claims. Because it is CC BY-NC, its templates and workflow ideas
can guide internal work, but large chunks of its text should not be copied into
the thesis.

The literature matrix is currently at `LITERATURE_MATRIX.md`. It is a seed
matrix, not a finished literature review. It currently records official sources
for NVIDIA RTX Acoustic, TDK CH201, and the ARS workflow, plus local project
evidence IDs for the formal repeatability output, UR10 pilot, CH201 proxy,
methodology audit, and figure manifest. The next academic writing step is to
expand that matrix with peer-reviewed or otherwise credible sources on robotics
simulation, sim-to-real validation, ultrasonic Time-of-Flight sensing, robot
end-effector sensor calibration, and repeatability statistics. Until that
source work is done, the project should avoid writing a polished related-work
chapter with unsupported citations.

Several claim boundaries are now firm. It is acceptable to say that RTX
Acoustic raw GMO samples were captured, segmented, summarized, and analyzed for
repeatability in a controlled Isaac Sim scene. It is acceptable to say that the
UR10 simulation scene demonstrates a protocol for end-effector-mounted
ultrasonic sensing and records geometry needed for later sim-to-real work. It
is acceptable to say that CH201 has been selected as the first real ToF
baseline candidate and that a matching data schema/proxy output has been
prepared. It is not acceptable to say that RTX Acoustic has been physically
validated against CH201, because no physical CH201 data exists yet. It is not
acceptable to say that CH201 raw waveform validates RTX Acoustic GMO waveform.
It is not acceptable to say that `peak_index` or `first_threshold_index`
represents physical time-of-arrival without verified timing metadata.

The next simulation task, before the physical sensor arrives or is wired, is to
expand the UR10 end-effector acoustic simulation from the current one-run pilot
to at least five repeats per distance, matching the formal repeatability
standard. After that, the CH201 proxy should be regenerated from the multi-run
UR10 output. This would give a stronger simulation-side baseline for eventual
comparison with real CH201 repeatability. The next physical task is to measure
or design the CH201 sensor-to-flange mount transform, document the mount, and
create a real data logger that writes the schema already provided at
`outputs/ch201_sim_proxy/schemas/ch201_real_measurement_template.csv`.

The current single-command entry points are in `Makefile`. `make repeatability`
runs the formal raw GMO repeatability pipeline. `make ur10-ee-acoustic` runs the
UR10 end-effector acoustic capture pipeline. `make ch201-sim-proxy` generates
the CH201 simulation proxy from the UR10 raw GMO pilot. Because several files
are owned by container UID `1234:1234`, host-side Python commands may fail when
they try to write `__pycache__` or overwrite generated outputs. The stable
pattern is to run analysis through the provided container runners, which write
with UID `1234:1234`. Avoid using `sudo` for Python virtual environments, and
do not delete or overwrite existing outputs unless there is a deliberate,
documented reason.

The strongest current thesis path is therefore not to claim full sim-to-real
validation yet. The defensible path is to present a reproducible RTX Acoustic
raw GMO methodology, demonstrate repeatability under controlled distances,
extend the scene to a UR10 end-effector-mounted sensor context, define a
CH201-compatible real measurement schema, and then use the physical CH201
experiment as the next evidence layer. If the physical CH201/UR10 experiment is
completed, Chapter 7 can compare real measured distance error, valid echo rate,
and run-to-run repeatability against the simulation-side geometry and feature
trends. If physical data is delayed, the thesis can still be framed as a
simulation methodology and experimental design contribution, but the title and
claims must avoid promising completed physical validation.
