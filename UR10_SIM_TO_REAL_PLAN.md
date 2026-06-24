# UR10 Ultrasonic Sim-to-Real Experiment Plan

## Scope

This plan extends the RTX Acoustic raw GMO work toward a UR10-mounted active
ultrasonic sensing experiment. The UR10 is used as a repeatable positioning
platform for the sensor, not as the main robotics-control contribution.

The intended claim is controlled characterization of sim-to-real behavior, not
full validation of RTX Acoustic as a physical ultrasonic sensor model.

## Current Simulation Status

- UR10 model: `UR10`
- Project-local USD asset: `assets/ur10/ur10/ur10.usda`
- Acoustic capture script: `scripts/experiment_4_ur10_ee_acoustic_capture.py`
- Single-entry runner: `scripts/run_ur10_ee_acoustic_pipeline.sh`
- Repeatability analyzer: `scripts/analyze_ur10_ee_repeatability.py`
- Make target: `make ur10-ee-acoustic`
- New output root: `outputs/ur10_ee_raw_gmo`
- New scene root: `scenes/ur10_ee_raw_gmo`

The first pilot uses a fixed end-effector sensor pose:

- flange position: `(1.0, 1.5, 1.0)` m
- sensor mount offset from flange: `(0.08, 0.0, 0.0)` m
- sensor position: `(1.08, 1.5, 1.0)` m
- sensor forward axis: `+X`
- target distances: `0.5`, `1.0`, `1.5`, `2.0`, `2.5`, `3.0` m

The pilot verified valid acoustic GMO output at all six distances with:

- `numElements = 640`
- `numSgws = 2`
- `numSamplesPerSgw = 320`

The pipeline is now configured for a formal UR10-context repeatability run:

- distances: `0.5`, `1.0`, `1.5`, `2.0`, `2.5`, `3.0` m
- repeat IDs: `repeat_001` through `repeat_005`
- expected formal feature rows after capture and analysis: 60
- expected statistics rows after capture and analysis: 96

Until that run is executed, the existing UR10 output should still be described
as a pilot dataset. The updated pipeline changes the next experiment protocol;
it does not retroactively make the old `pilot_001` outputs formal evidence.

## Real UR10 Hardware Protocol

Mount the ultrasonic sensor at the UR10 end effector. The mount should be rigid,
repeatable, and documented with photos and dimensions.

Selected first physical sensor path:

- TDK InvenSense `EV_MOD_CH201-00-01` / CH201 module
- role: real ToF ultrasonic baseline
- expected comparison level: task and feature level
- not used as raw waveform ground truth for RTX Acoustic GMO

Record or measure:

- UR10 model: `UR10`
- control interface used: URScript, RTDE, ROS, ROS2, or teach pendant export
- TCP pose for each measurement
- joint positions for each measurement
- sensor-to-flange transform
- target pose and target material
- nominal sensor-target distance
- sensor output type
- timestamps from robot and sensor systems

Minimum real-world dataset per run:

- `experiment_id`
- `run_id`
- `target_distance_m`
- `ur_joint_positions_rad`
- `tcp_position_m`
- `tcp_orientation`
- `sensor_mount_offset_m`
- `sensor_forward_axis`
- `sensor_reading`
- `sensor_unit`
- `valid_echo`
- `timestamp`
- `notes`

## Recommended Physical Experiment

Use the simplest controlled geometry first:

- UR10 base fixed.
- Ultrasonic sensor mounted at the flange/end effector.
- Flat rigid target board placed normal to the sensor forward axis.
- Same nominal distances as simulation:
  - `0.5`, `1.0`, `1.5`, `2.0`, `2.5`, `3.0` m
- At least 5 repeats per distance.
- Prefer 10 repeats per distance if experiment time permits.
- Keep orientation fixed for the first dataset.

Do not add sweeping angles, moving targets, different materials, or complex
paths until the fixed-pose distance dataset is complete and repeatable.

## Sim-to-Real Comparison

Compare feature-level behavior only.

Simulation features:

- `numElements`
- `numSgws`
- `numSamplesPerSgw`
- `peak_value`
- `amp_mean`
- `amp_std`
- `first thresholded sample index`
- checksum

Real sensor features depend on the hardware output:

- distance output: measured distance, error, repeatability, detection rate
- echo pulse output: pulse duration, measured distance, missed echo rate
- analog/raw waveform: peak value, envelope peak, threshold arrival index, repeatability

Recommended comparisons:

- per-distance detection success rate
- run-to-run mean, standard deviation, and CV
- monotonicity with distance
- simulation feature trend vs real measurement trend
- failure cases and saturation/dead-zone behavior

## Claim Boundaries

Allowed claims:

- UR10 provides repeatable sensor positioning for ultrasonic measurements.
- RTX Acoustic raw GMO can be captured in a UR10-mounted sensor scene.
- Simulation and real sensor data can be compared at the feature level under
  matched geometry.
- The experiment quantifies a sim-to-real gap for this controlled setup.

Avoid these claims:

- RTX Acoustic is a verified physical ground truth for real ultrasonic sensors.
- PyRoomAcoustics is ground truth for RTX Acoustic.
- `peak_index` is physical time-of-arrival without verified timing metadata.
- Simulation and real waveforms are equivalent.
- Results generalize to all materials, angles, sensors, or robot motions.

## Next Implementation Steps

1. Measure the physical CH201 sensor-to-flange transform.
2. Create a real CH201/UR10 data logger that writes the hardware schema above.
3. Run the formal UR10-context simulation repeatability sweep using
   `make ur10-ee-acoustic`.
4. Regenerate the CH201-compatible planning proxy using `make ch201-sim-proxy`.
5. Run a real fixed-pose distance sweep after the physical mount and sensor are
   available.
6. Add a manifest validator for simulation and real datasets.
7. Compare CH201 distance error, valid echo rate, and run-to-run repeatability
   against the CH201 simulation proxy.
8. Add a second-stage feature-level comparison if CH201 exposes signal strength
   or confidence metadata.
