# UR10 End-Effector RTX Acoustic Repeatability Report

## Scope

This report summarizes repeatability of RTX Acoustic GMO samples in a UR10-context fixed-pose scene. The current simulation records UR10, flange, sensor, and target geometry for future sim-to-real alignment. It does not yet derive the acoustic sensor pose from a driven UR10 articulation, IK solution, or measured physical TCP.

## Validation

- Validation issues: 0
- Feature rows: 2
- Statistics rows: 16

## Method Boundary

- UR10 is used as a repeatable sensing context and geometry-recording protocol.
- `sample_index`, `peak_index`, and `first_threshold_index` are array indices, not physical time-of-arrival.
- CH201 physical measurements are not included in this report.
- This is simulation evidence for feasibility, not completed sim-to-real validation.

## Signal-Way Statistics

| Distance m | Signal way | Feature | Runs | Mean | Std | CV | Unique checksums |
|---:|---:|---|---:|---:|---:|---:|---:|
| 1 | 0 | amp_mean | 1 | 79.013312 | 0 | 0 | 1 |
| 1 | 0 | energy_total | 1 | 11378535.2 | 0 | 0 | 1 |
| 1 | 0 | first_threshold_index | 1 | 37 | 0 | 0 | 1 |
| 1 | 0 | peak_value | 1 | 861.994019 | 0 | 0 | 1 |
| 1 | 1 | amp_mean | 1 | 61.6242667 | 0 | 0 | 1 |
| 1 | 1 | energy_total | 1 | 6337533.36 | 0 | 0 | 1 |
| 1 | 1 | first_threshold_index | 1 | 34 | 0 | 0 | 1 |
| 1 | 1 | peak_value | 1 | 620.371399 | 0 | 0 | 1 |
