# RTX Acoustic Raw GMO Repeatability Report

## Scope

This report summarizes repeatability of RTX Acoustic GenericModelOutput raw samples. RTX Acoustic is treated as an ultrasonic robot sensing simulator, not as a general audible room-acoustics engine. PyRoomAcoustics is not treated as ground truth for RTX Acoustic.

## Timing Metadata

Official Isaac Sim acoustic GMO documentation identifies x/y/z/scalar as transmitter ID, receiver ID, channel ID, and amplitude. It also exposes timeOffsetNs as a signal-way offset, plus numSgws and numSamplesPerSgw when BASIC auxiliary data is enabled. No verified sample_duration_ns was available in the captured metadata, so sample_index is reported only as an array index.

## Validation

- Validation issues: 0
- Feature rows: 60
- Statistics rows: 96

## Signal-Way Statistics

| Distance m | Tx | Rx | Channel | Signal way | Feature | Runs | Mean | Std | CV | Deterministic | Unique checksums |
|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|---:|
| 0.5 | 0 | 0 | 0 | 0 | amp_mean | 5 | 2.76737416 | 6.72680364e-07 | 2.43075322e-07 | False | 5 |
| 0.5 | 0 | 0 | 0 | 0 | first_threshold_index | 5 | 10 | 0 | 0 | False | 5 |
| 0.5 | 0 | 0 | 0 | 0 | peak_value | 5 | 160.685822 | 0.000122070312 | 7.59683159e-07 | False | 5 |
| 0.5 | 0 | 0 | 0 | 1 | amp_mean | 5 | 1.74135451 | 2.39342205e-07 | 1.37445995e-07 | False | 5 |
| 0.5 | 0 | 0 | 0 | 1 | first_threshold_index | 5 | 7 | 0 | 0 | False | 5 |
| 0.5 | 0 | 0 | 0 | 1 | peak_value | 5 | 68.9708237 | 5.66838856e-05 | 8.21853105e-07 | False | 5 |
| 1 | 0 | 0 | 0 | 0 | amp_mean | 5 | 113.230382 | 6.86244092e-06 | 6.06060035e-08 | False | 5 |
| 1 | 0 | 0 | 0 | 0 | first_threshold_index | 5 | 39 | 0 | 0 | False | 5 |
| 1 | 0 | 0 | 0 | 0 | peak_value | 5 | 1939.83521 | 0.00123586772 | 6.37099336e-07 | False | 5 |
| 1 | 0 | 0 | 0 | 1 | amp_mean | 5 | 72.5159546 | 1.66677742e-06 | 2.29849753e-08 | False | 5 |
| 1 | 0 | 0 | 0 | 1 | first_threshold_index | 5 | 36 | 0 | 0 | False | 5 |
| 1 | 0 | 0 | 0 | 1 | peak_value | 5 | 923.594824 | 0.000470010335 | 5.08892344e-07 | False | 5 |
| 1.5 | 0 | 0 | 0 | 0 | amp_mean | 5 | 266.104484 | 1.92833024e-05 | 7.24651542e-08 | False | 5 |
| 1.5 | 0 | 0 | 0 | 0 | first_threshold_index | 5 | 67 | 0 | 0 | False | 5 |
| 1.5 | 0 | 0 | 0 | 0 | peak_value | 5 | 3771.89629 | 0.00287526768 | 7.62287046e-07 | False | 5 |
| 1.5 | 0 | 0 | 0 | 1 | amp_mean | 5 | 243.786838 | 1.32816637e-05 | 5.44806429e-08 | False | 5 |
| 1.5 | 0 | 0 | 0 | 1 | first_threshold_index | 5 | 64 | 0 | 0 | False | 5 |
| 1.5 | 0 | 0 | 0 | 1 | peak_value | 5 | 3173.72466 | 0.00209591563 | 6.60396176e-07 | False | 5 |
| 2 | 0 | 0 | 0 | 0 | amp_mean | 5 | 332.268006 | 8.13646645e-06 | 2.44876615e-08 | False | 5 |
| 2 | 0 | 0 | 0 | 0 | first_threshold_index | 5 | 95 | 0 | 0 | False | 5 |
| 2 | 0 | 0 | 0 | 0 | peak_value | 5 | 4188.23096 | 0.00109183007 | 2.60690033e-07 | False | 5 |
| 2 | 0 | 0 | 0 | 1 | amp_mean | 5 | 318.185368 | 2.2987416e-05 | 7.22453584e-08 | False | 5 |
| 2 | 0 | 0 | 0 | 1 | first_threshold_index | 5 | 93 | 0 | 0 | False | 5 |
| 2 | 0 | 0 | 0 | 1 | peak_value | 5 | 3970.8502 | 0.00044350347 | 1.11689801e-07 | False | 5 |
| 2.5 | 0 | 0 | 0 | 0 | amp_mean | 5 | 368.308685 | 1.94974639e-05 | 5.29378335e-08 | False | 5 |
| 2.5 | 0 | 0 | 0 | 0 | first_threshold_index | 5 | 124 | 0 | 0 | False | 5 |
| 2.5 | 0 | 0 | 0 | 0 | peak_value | 5 | 4335.41699 | 0.00129187076 | 2.97980739e-07 | False | 5 |
| 2.5 | 0 | 0 | 0 | 1 | amp_mean | 5 | 354.69631 | 2.28422657e-05 | 6.4399502e-08 | False | 5 |
| 2.5 | 0 | 0 | 0 | 1 | first_threshold_index | 5 | 121 | 0 | 0 | False | 5 |
| 2.5 | 0 | 0 | 0 | 1 | peak_value | 5 | 4223.16094 | 0.00144847627 | 3.42983914e-07 | False | 5 |
| 3 | 0 | 0 | 0 | 0 | amp_mean | 5 | 385.144145 | 2.5967984e-05 | 6.74240653e-08 | False | 5 |
| 3 | 0 | 0 | 0 | 0 | first_threshold_index | 5 | 152 | 0 | 0 | False | 5 |
| 3 | 0 | 0 | 0 | 0 | peak_value | 5 | 4758.14355 | 0.00146484375 | 3.07860352e-07 | False | 5 |
| 3 | 0 | 0 | 0 | 1 | amp_mean | 5 | 371.916242 | 4.1341143e-05 | 1.11157133e-07 | False | 5 |
| 3 | 0 | 0 | 0 | 1 | first_threshold_index | 5 | 149 | 0 | 0 | False | 5 |
| 3 | 0 | 0 | 0 | 1 | peak_value | 5 | 4526.79248 | 0.00165584228 | 3.65787097e-07 | False | 5 |

## Claim Boundary

- Verified fact: raw GMO samples were captured and summarized from Isaac Sim outputs.
- Observation: repeatability statistics are computed directly from raw amplitude samples.
- Inference: stable repeated outputs support deterministic or low-variance simulation behavior for this setup only.
- Not verified: sample_index to physical time-of-arrival conversion.
