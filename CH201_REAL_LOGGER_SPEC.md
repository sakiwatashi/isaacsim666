# CH201 Real Logger Spec

## Material Passport

- project_id: `isaac_acoustic_research`
- origin_skill: Academic Research Suite for Codex
- origin_mode: experiment-agent plan
- origin_date: 2026-06-23
- verification_status: partially verified
- version_label: `ch201_real_logger_spec_v0.1`
- related_simulation_schema:
  `outputs/ch201_sim_proxy/schemas/ch201_real_measurement_template.csv`
- related_plans:
  - `CH201_SIMULATION_ALIGNMENT.md`
  - `UR10_SIM_TO_REAL_PLAN.md`
  - `ARS_THESIS_PIPELINE.md`

## Purpose

This document defines the first real-data logger contract for a future
UR10-mounted CH201 ultrasonic Time-of-Flight experiment. The logger must produce
machine-readable rows that can be compared with the existing Isaac Sim RTX
Acoustic UR10-context simulation outputs without claiming waveform equivalence.

The first physical dataset should be a fixed-pose, on-axis distance sweep. Do
not add target angles, moving targets, multiple materials, or robot motion until
this baseline dataset is complete and auditable.

## Source And Verification Status

Current official source checked on 2026-06-23:

- TDK InvenSense CH201 product page:
  `https://www.invensense.tdk.com/en-us/products/chirp-ultrasonic/ch201`

Product-page facts that are usable for planning:

- CH201 is listed as an ultrasonic Time-of-Flight range sensor.
- The page lists `CH201`, `EV_MOD_CH201-00-01`, and `DK-CH201`.
- The CH201 product table lists an I2C interface.
- The page describes object detection up to 5 m and lists a `0-5` range value.
- The CH201 package size is listed as `1.26 x 3.50 x 3.50` mm.
- The EV_MOD_CH201-00-01 module is described as a 45 deg FoV module.
- The page exposes a datasheet link:
  `/en-us/download-resource/ds-000379-ch201-datasheet`.
- The page lists `SmartSonic CH201 Static Target Rejection Example v2.9.0` as a
  software download, marked as requiring login.

Not yet verified:

- Exact datasheet wording, electrical limits, range conditions, and accuracy
  conditions.
- SDK API fields and units.
- Whether the SDK exposes confidence, signal strength, amplitude, or only a
  processed range result.
- Whether raw waveform-like data is exposed. Assume no until SDK or hardware
  evidence proves otherwise.
- Timestamp source and whether the sensor stack exposes a sensor-side timestamp.

## Experiment Scope

Initial physical experiment:

- robot: UR10
- sensor path: TDK InvenSense `EV_MOD_CH201-00-01` / CH201
- sensor role: processed ultrasonic ToF baseline
- target: flat rigid board
- target orientation: normal to sensor forward axis
- nominal distances: `0.5`, `1.0`, `1.5`, `2.0`, `2.5`, `3.0` m
- minimum repeats: 5 per distance
- preferred repeats: 10 per distance if time permits
- robot pose: fixed for the first dataset
- comparison level: task-level range behavior first, optional feature-level
  comparison only if SDK fields support it

## Row Granularity

The logger must write one row per triggered CH201 measurement.

Do not write only averaged rows. If the hardware or SDK internally averages
measurements, record the per-trigger output and include the averaging settings
in metadata. If additional post-hoc averaging is needed, produce a separate
analysis file derived from the raw logger CSV.

## Required CSV Fields

These fields are required in the first implementation.

| Field | Type | Unit | Notes |
|---|---:|---:|---|
| `schema_version` | string | none | Start with `ch201_real_v0.1`. |
| `experiment_id` | string | none | Example: `real_ur10_ch201_fixed_distance_v1`. |
| `batch_id` | string | none | Dataset batch label. |
| `run_id` | string | none | Example: `repeat_001`. |
| `repeat_index` | int | none | One-based repeat index within distance. |
| `measurement_index` | int | none | Monotonic row index within run. |
| `timestamp_host_ns` | int | ns | Host monotonic or synchronized clock. |
| `timestamp_host_iso8601` | string | UTC | Human-readable host timestamp. |
| `sensor_model` | string | none | `CH201` unless hardware proves otherwise. |
| `module_model` | string | none | Expected: `EV_MOD_CH201-00-01`. |
| `sensor_serial` | string | none | Use blank only if no serial is exposed. |
| `firmware_version` | string | none | SDK/firmware reported value or `unknown`. |
| `sdk_name` | string | none | Example: `SmartSonic`; confirm after SDK access. |
| `sdk_version` | string | none | Required once SDK is installed. |
| `sensor_interface` | string | none | Expected planning value: `I2C`. |
| `measurement_mode` | string | none | SDK mode name, e.g. range mode or static-target-rejection mode. |
| `target_distance_m` | float | m | Nominal physical target distance. |
| `measured_distance_m` | float | m | CH201 processed range output. |
| `range_error_m` | float | m | `measured_distance_m - target_distance_m`. |
| `valid_echo` | bool | none | `true` only when SDK reports a valid measurement. |
| `status_code` | string | none | Raw SDK status or error code. |
| `ur10_model` | string | none | Expected: `UR10`. |
| `robot_control_interface` | string | none | URScript, RTDE, ROS, ROS2, or teach pendant export. |
| `joint_positions_rad` | string | rad | Six joint values, semicolon-separated. |
| `tcp_position_x_m` | float | m | UR10 TCP position. |
| `tcp_position_y_m` | float | m | UR10 TCP position. |
| `tcp_position_z_m` | float | m | UR10 TCP position. |
| `tcp_orientation_w` | float | none | Quaternion preferred. |
| `tcp_orientation_x` | float | none | Quaternion preferred. |
| `tcp_orientation_y` | float | none | Quaternion preferred. |
| `tcp_orientation_z` | float | none | Quaternion preferred. |
| `sensor_to_flange_x_m` | float | m | Measured mount transform. |
| `sensor_to_flange_y_m` | float | m | Measured mount transform. |
| `sensor_to_flange_z_m` | float | m | Measured mount transform. |
| `sensor_to_flange_qw` | float | none | Measured mount transform. |
| `sensor_to_flange_qx` | float | none | Measured mount transform. |
| `sensor_to_flange_qy` | float | none | Measured mount transform. |
| `sensor_to_flange_qz` | float | none | Measured mount transform. |
| `sensor_forward_axis` | string | none | Example: `+X`, but use the measured mount convention. |
| `target_material` | string | none | Example: `flat_rigid_board`; make this explicit. |
| `target_width_m` | float | m | Physical target dimension. |
| `target_height_m` | float | m | Physical target dimension. |
| `target_surface_angle_deg` | float | deg | `0` for normal incidence. |
| `target_on_axis` | bool | none | `true` for the first fixed-pose dataset. |
| `ambient_temperature_c` | float | C | Required if measured; otherwise blank and note why. |
| `ambient_humidity_percent` | float | percent | Required if measured; otherwise blank and note why. |
| `operator_note` | string | none | Free text for anomalies. |

## Conditional Fields

These fields must be included if the CH201 SDK or firmware exposes them. Leave
them blank only when the SDK does not expose the value, and record that decision
in the dataset manifest.

| Field | Type | Unit | Condition |
|---|---:|---:|---|
| `timestamp_sensor_ns` | int | ns | Include if the sensor stack exposes a sensor-side timestamp. |
| `signal_strength` | float | SDK-defined | Include only after SDK unit semantics are known. |
| `confidence` | float | SDK-defined | Include only if the SDK exposes a confidence-like field. |
| `amplitude` | float | SDK-defined | Include only if exposed; do not equate to RTX GMO amplitude. |
| `num_samples_internal` | int | count | Include if SDK reports internal sample count. |
| `range_min_m` | float | m | Datasheet/SDK configured minimum range. |
| `range_max_m` | float | m | Datasheet/SDK configured maximum range. |
| `fov_deg` | float | deg | Expected planning value is 45 deg for EV_MOD; confirm hardware. |
| `raw_payload_hex` | string | none | Optional low-level debug payload; do not use as waveform evidence. |
| `raw_waveform_available` | bool | none | Must be `false` unless SDK access proves otherwise. |
| `raw_waveform_path` | string | path | Only if raw waveform-like samples are actually exported. |

## Preferred CSV Header V0.1

```text
schema_version,experiment_id,batch_id,run_id,repeat_index,measurement_index,timestamp_host_ns,timestamp_host_iso8601,timestamp_sensor_ns,sensor_model,module_model,sensor_serial,firmware_version,sdk_name,sdk_version,sensor_interface,i2c_bus_id,i2c_address,measurement_mode,target_distance_m,measured_distance_m,range_error_m,valid_echo,status_code,signal_strength,confidence,amplitude,num_samples_internal,range_min_m,range_max_m,fov_deg,ur10_model,robot_control_interface,robot_program_id,joint_positions_rad,tcp_position_x_m,tcp_position_y_m,tcp_position_z_m,tcp_orientation_w,tcp_orientation_x,tcp_orientation_y,tcp_orientation_z,sensor_to_flange_x_m,sensor_to_flange_y_m,sensor_to_flange_z_m,sensor_to_flange_qw,sensor_to_flange_qx,sensor_to_flange_qy,sensor_to_flange_qz,sensor_forward_axis,target_material,target_width_m,target_height_m,target_surface_angle_deg,target_on_axis,ambient_temperature_c,ambient_humidity_percent,raw_waveform_available,raw_waveform_path,raw_payload_hex,operator_note
```

## Dataset Manifest

Each real dataset must include a manifest file next to the CSV, preferably
`CH201_REAL_DATASET_MANIFEST.md` or `ch201_real_dataset_manifest.json`.

Minimum manifest contents:

- logger script path and file hash
- logger configuration path and file hash
- SDK name and version
- firmware version
- CH201 sensor/module serial identifiers if available
- UR10 controller/software version
- robot program or pose source
- sensor-to-flange measurement method
- target dimensions and material
- measurement date, location, operator, and environmental notes
- exact distance list and repeat count
- whether `signal_strength`, `confidence`, `timestamp_sensor_ns`, or raw
  waveform-like data were exposed
- known anomalies or excluded rows

## Validation Rules

The real dataset validator should fail the dataset if:

- required fields are missing from the header
- any required numeric field is non-numeric
- `range_error_m` does not equal `measured_distance_m - target_distance_m`
  within floating-point tolerance
- `valid_echo` is not one of `true`, `false`, `1`, or `0`
- a required distance/repeat combination is missing
- row counts are below the planned repeat count
- `target_distance_m` is outside the planned distance list
- UR10 joint vector does not contain six values
- TCP pose or sensor-to-flange transform is missing
- `raw_waveform_available` is `true` without a referenced raw waveform file
- `signal_strength`, `confidence`, or `amplitude` are interpreted without SDK
  unit notes in the manifest

The validator should warn, not fail, when:

- temperature or humidity are blank
- sensor serial is unavailable
- host timestamp is available but sensor timestamp is unavailable
- repeated measurements at the same distance show high variance
- `valid_echo` rate drops at long range or near-range edge cases

## First Analysis Outputs

The first analysis script should derive:

- per-distance valid echo rate
- per-distance mean range error
- per-distance standard deviation of measured distance
- per-distance coefficient of variation
- mean absolute error
- root mean squared error
- missed echo count
- optional signal-strength or confidence summaries if SDK fields exist

The first comparison with simulation should use task-level behavior:

- CH201 measured distance error and repeatability
- CH201 valid echo rate
- distance-trend comparison against RTX Acoustic feature trends
- failure cases and range-edge behavior

Do not compare CH201 measurements with RTX Acoustic `sample_index`,
`peak_index`, `abs_peak_index`, or `first_threshold_index` as physical
time-of-arrival unless timing semantics are independently verified.

## Claim Boundaries

Allowed after collecting a complete real dataset:

- The CH201 setup provides a real UR10-mounted ultrasonic ToF baseline for the
  matched fixed-pose distance sweep.
- The real dataset can be compared with the RTX Acoustic UR10 simulation at the
  task level using range error, valid echo rate, and repeatability.
- Additional SDK-exposed fields can be compared as sensor-specific features if
  their units and semantics are documented.

Not allowed:

- CH201 is raw waveform ground truth for RTX Acoustic GMO.
- CH201 signal strength equals RTX Acoustic GMO amplitude.
- RTX Acoustic `peak_index`, `first_threshold_index`, or `sample_index` is
  physical ToF in the current dataset.
- A simulation feature trend proves physical sensor accuracy.
- Fixed-pose results generalize to all materials, angles, target sizes, robot
  poses, or environments.

## Implementation TODO

1. Obtain and read the official CH201 datasheet from the TDK page.
2. Obtain SDK access and inspect the CH201 example code/API fields.
3. Confirm exact units and availability for distance, status, signal strength,
   confidence, timestamps, and any raw payload.
4. Decide the hardware interface path: direct I2C, EV_MOD board, DK-CH201, or
   vendor example stack.
5. Implement `scripts/log_ch201_real_dataset.py` only after the SDK/API fields
   are known.
6. Implement `scripts/validate_ch201_real_dataset.py` against this spec.
7. Update `THESIS_MANUSCRIPT_DRAFT.md` only after real data exists.
