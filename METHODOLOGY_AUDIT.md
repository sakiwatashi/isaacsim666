# Methodology And Plot Audit

## Date

2026-06-22

## Scope

This audit checks for project issues similar to the CH201 proxy plotting bug,
where figures or reports can silently emphasize one signal way and hide another.

The audit focuses on:

- single signal-way or receiver filtering in analysis scripts
- plots that do not label which signal way is shown
- reports that summarize only one row per distance without saying why
- legacy outputs created before the corrected GMO signal-way segmentation
- over-claims about physical time-of-arrival or waveform ground truth

## Findings And Fixes

### 1. CH201 proxy figures showed only signal way 0

Status: fixed.

Original issue:

- `scripts/analyze_ch201_sim_proxy.py` plotted only `signal_way_index = 0`.
- Signal way 0 was nearly flat from 1.0 m to 3.0 m for several features, so
  different figures looked visually similar.

Fix:

- Figures now plot every available signal way with a legend.
- `outputs/ch201_sim_proxy/CH201_SIM_PROXY_REPORT.md` now lists both signal
  ways.
- Validation after regeneration:
  - `issues=0`
  - `feature_rows=12`
  - `stats_rows=84`

### 2. Formal repeatability figures and report summarized only the main receiver

Status: fixed.

Original issue:

- `scripts/analyze_repeatability.py` filtered plots and report rows to
  `receiver_id = 0`, `channel_id = 0`, `signal_way_index = 0`.
- The full feature/statistics CSVs contained both signal ways, but the report
  and figures did not show that clearly.

Fix:

- `peak_amplitude_by_distance.png`, `amp_mean_by_distance.png`,
  `first_threshold_index_by_distance.png`, and `cv_by_feature_distance.png`
  now plot all available signal ways with legends.
- `REPEATABILITY_REPORT.md` now contains a `Signal-Way Statistics` table with
  transmitter, receiver, channel, and signal-way columns.
- Validation after regeneration:
  - `issues=0`
  - `feature_rows=60`
  - `stats_rows=96`

### 3. Early RTX/PyRoom comparison used legacy 639/1 GMO grouping outputs

Status: contained and documented; not treated as formal evidence.

Original issue:

- Early `experiment_1_room_geometry` and `experiment_1b_room_geometry_dense`
  outputs contain a legacy receiver split with `639` samples for one row and
  `1` sample for another.
- Formal repeatability later fixed this by segmenting the GMO with
  `numSgws` and `numSamplesPerSgw`, producing two 320-sample signal ways.

Fix:

- `scripts/analysis_compare_features.py` now chooses the largest
  `num_elements` row per distance explicitly and writes that selection into the
  comparison CSV.
- Its correlation summary now labels the output as a legacy pilot comparison and
  warns not to treat the 639/1 split as formal signal-way segmentation.

Remaining boundary:

- Existing early plots under `outputs/analysis*` remain pilot artifacts.
- Formal claims should rely on `outputs/repeatability_raw_gmo`,
  `outputs/ur10_ee_raw_gmo`, and `outputs/ch201_sim_proxy`.

## Claim Audit

Still valid:

- `sample_index`, `peak_index`, and `first_threshold_index` are array indices.
- No physical time-of-arrival is claimed without verified sample duration.
- CH201 is a real ToF ultrasonic baseline candidate, not raw waveform ground
  truth for RTX Acoustic.
- PyRoomAcoustics is an interpretability baseline, not ground truth for RTX
  Acoustic.
- No waveform-level equivalence is claimed.

## Recommended Practice Going Forward

- Every figure with GMO-derived features should identify the signal way or plot
  all available signal ways.
- One-row-per-distance summaries must include the selection rule.
- Legacy 639/1 outputs should be cited only as pilot history.
- Thesis figures should be regenerated from the corrected formal pipelines
  before inclusion.
