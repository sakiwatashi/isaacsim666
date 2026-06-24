# Thesis Figure Manifest

## Purpose

This manifest records which figures are acceptable for thesis use, which are
legacy pilot artifacts, and what source data/script produced each figure.

## Formal Figures

| Figure | Source data | Script | Status | Notes |
|---|---|---|---|---|
| `outputs/repeatability_raw_gmo/figures/peak_amplitude_by_distance.png` | `outputs/repeatability_raw_gmo/features/repeatability_features.csv` | `scripts/analyze_repeatability.py` | usable | Regenerated after signal-way audit; plots all signal ways. |
| `outputs/repeatability_raw_gmo/figures/amp_mean_by_distance.png` | `outputs/repeatability_raw_gmo/features/repeatability_features.csv` | `scripts/analyze_repeatability.py` | usable | Regenerated after signal-way audit; plots all signal ways. |
| `outputs/repeatability_raw_gmo/figures/first_threshold_index_by_distance.png` | `outputs/repeatability_raw_gmo/features/repeatability_features.csv` | `scripts/analyze_repeatability.py` | usable with caveat | Index only, not physical time-of-arrival. |
| `outputs/repeatability_raw_gmo/figures/cv_by_feature_distance.png` | `outputs/repeatability_raw_gmo/repeatability_summary.csv` | `scripts/analyze_repeatability.py` | usable | Shows run-to-run CV; deterministic-like outputs should be described honestly. |
| `outputs/ch201_sim_proxy/figures/sim_abs_peak_by_distance.png` | `outputs/ch201_sim_proxy/features/ch201_sim_proxy_features.csv` | `scripts/analyze_ch201_sim_proxy.py` | usable with caveat | Simulation feature only; CH201 is ToF baseline, not raw waveform ground truth. |
| `outputs/ch201_sim_proxy/figures/sim_energy_by_distance.png` | `outputs/ch201_sim_proxy/features/ch201_sim_proxy_features.csv` | `scripts/analyze_ch201_sim_proxy.py` | usable with caveat | Plots both signal ways after audit. |
| `outputs/ch201_sim_proxy/figures/sim_first_threshold_index_by_distance.png` | `outputs/ch201_sim_proxy/features/ch201_sim_proxy_features.csv` | `scripts/analyze_ch201_sim_proxy.py` | usable with caveat | Index only, not physical time-of-arrival. |

## Formal UR10 Figures

These figures are usable after `make ur10-ee-acoustic` completed the formal
6-distance x 5 fresh-process repeated-execution UR10-context simulation and the
project data-integrity validator showed `issues=0`.

| Figure | Source data | Script | Status | Notes |
|---|---|---|---|---|
| `outputs/ur10_ee_raw_gmo/figures/ur10_peak_amplitude_by_distance.png` | `outputs/ur10_ee_raw_gmo/ur10_ee_repeatability_summary.csv` | `scripts/analyze_ur10_ee_repeatability.py` | usable | UR10-context fixed-pose simulation; not articulated TCP validation. |
| `outputs/ur10_ee_raw_gmo/figures/ur10_amp_mean_by_distance.png` | `outputs/ur10_ee_raw_gmo/ur10_ee_repeatability_summary.csv` | `scripts/analyze_ur10_ee_repeatability.py` | usable | Formal repeatability run completed with project validator `issues=0`; not physical validation. |
| `outputs/ur10_ee_raw_gmo/figures/ur10_energy_by_distance.png` | `outputs/ur10_ee_raw_gmo/ur10_ee_repeatability_summary.csv` | `scripts/analyze_ur10_ee_repeatability.py` | usable | Simulation feature only. |
| `outputs/ur10_ee_raw_gmo/figures/ur10_first_threshold_index_by_distance.png` | `outputs/ur10_ee_raw_gmo/ur10_ee_repeatability_summary.csv` | `scripts/analyze_ur10_ee_repeatability.py` | usable with caveat | Index only, not physical time-of-arrival. |

## Formal Experiment 4 Cross-Model Figures

These figures are usable only after `make experiment-4` has regenerated the
PyRoomAcoustics reference features and the RTX/PRA comparison outputs.
PyRoomAcoustics is an interpretable reference model, not ground truth for RTX
Acoustic.

| Figure | Source data | Script | Status | Notes |
|---|---|---|---|---|
| `outputs/experiment_4_rtx_pra_comparison/exp4_distance_vs_rtx_peak_value.png` | `outputs/experiment_4_rtx_pra_comparison/feature_comparison.csv` | `scripts/analyze_experiment_4_rtx_pra.py` | usable with caveat | Cross-model characterization; RTX peak is not calibrated pressure. |
| `outputs/experiment_4_rtx_pra_comparison/exp4_distance_vs_pra_rir_peak_abs.png` | `outputs/experiment_4_pra_reference/pra_reference_features.csv` | `scripts/experiment_4_pra_reference.py` | usable with caveat | PRA RIR feature reference; not RTX ground truth. |
| `outputs/experiment_4_rtx_pra_comparison/exp4_rtx_peak_vs_pra_rir_peak.png` | `outputs/experiment_4_rtx_pra_comparison/feature_comparison.csv` | `scripts/analyze_experiment_4_rtx_pra.py` | usable with caveat | Feature-trend comparison only, not waveform validation. |
| `outputs/experiment_4_rtx_pra_comparison/exp4_rtx_energy_vs_pra_early_energy.png` | `outputs/experiment_4_rtx_pra_comparison/feature_comparison.csv` | `scripts/analyze_experiment_4_rtx_pra.py` | usable with caveat | Energy-style trend comparison; model disagreement is informative. |

## Pilot Or Legacy Figures

These may be used only to explain project history or pilot exploration. Do not
use them as formal evidence for corrected signal-way behavior.

| Figure/output group | Reason |
|---|---|
| `outputs/analysis/*` | Early 1/2/3 m RTX/PRA pilot comparison; based on legacy RTX summary rows. |
| `outputs/analysis_1b/*` | Dense pilot trend analysis before corrected GMO signal-way segmentation. |
| `outputs/analysis_2b_dense_comparison/*` | Dense RTX/PRA comparison from legacy 639/1 grouping. |
| `outputs/analysis_audit_legacy_selection/*` | Audit rerun that explicitly labels legacy selection; usable only as audit evidence. |
| `outputs/analysis_2b_dense_audit_legacy_selection/*` | Audit rerun that explicitly labels legacy selection; usable only as audit evidence. |

## Required Caption Language

For GMO index figures:

> Sample indices are array indices from RTX Acoustic GenericModelOutput. They
> are not interpreted as physical time-of-arrival because sample duration has
> not been verified from official metadata.

For CH201-oriented proxy figures:

> CH201 is treated as a real ToF ultrasonic baseline candidate. The simulation
> proxy uses known scene distance and GMO-derived features for task-level
> comparison planning; it is not raw waveform ground truth for RTX Acoustic.

For repeatability figures:

> Each formal repeated execution used a fresh Isaac Sim/container process. The
> statistics are computed from raw GMO CSV outputs and should be interpreted as
> controlled-simulation repeatability within this scene, not independent
> physical replication.
