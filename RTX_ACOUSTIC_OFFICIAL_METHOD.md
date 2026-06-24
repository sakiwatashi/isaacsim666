# RTX Acoustic Official Method Policy

Date: 2026-06-24

This project must use the current Isaac Sim 6.0 RTX Acoustic workflow as the
formal research baseline. Older ultrasonic / legacy RTX sensor creation paths
are historical references only and must not be used as the formal thesis method.

## Official Sources

- Isaac Sim RTX Acoustic Sensor documentation: https://docs.isaacsim.omniverse.nvidia.com/latest/sensors/isaacsim_sensors_rtx_acoustic.html
- Isaac Sim 6.0 RTX sensor migration guide: https://docs.isaacsim.omniverse.nvidia.com/latest/migration_guides/isaac_sim_6_0/sensors_rtx_to_experimental_rtx.html
- Isaac Sim RTX Sensor Annotators: https://docs.isaacsim.omniverse.nvidia.com/latest/sensors/isaacsim_sensors_rtx_annotators.html
- Isaac Sim RTX Sensor Non-Visual Materials: https://docs.isaacsim.omniverse.nvidia.com/latest/sensors/isaacsim_sensors_rtx_materials.html
- Omniverse Acoustic Extension documentation: https://docs.omniverse.nvidia.com/kit/docs/omni.sensors.nv.acoustic/3.0.0/acoustic_extension.html

## Required Formal Method

The formal RTX Acoustic pipeline must be based on:

- `isaacsim.sensors.experimental.rtx.Acoustic` for authoring the acoustic sensor.
- `isaacsim.sensors.experimental.rtx.AcousticSensor` for runtime sensor access.
- `OmniAcoustic` prims with `OmniSensorGenericAcousticWpmAPI` applied.
- Sensor mounts via `OmniSensorWpmAcousticSensorMountAPI` multi-apply attributes.
- Receiver groups via `OmniSensorWpmAcousticRxGroupAPI` multi-apply attributes.
- `generic-model-output` annotator for data access.
- `parse_generic_model_output_data` for parsing the GenericModelOutput buffer.

A valid formal sensor is not a visual cube. A valid formal sensor must create or
wrap an `OmniAcoustic` prim and expose the acoustic WPM schema attributes.

## Explicitly Disallowed As Formal Method

Do not use these as the thesis/formal experiment implementation:

- `omni.kit.commands.execute("IsaacSensorCreateRtxUltrasonic", ...)`
- Deprecated `isaacsim.sensors.rtx` authoring APIs as the primary method.
- Old `Ultrasonic` / `USS` naming as the current method name.
- Old raw-GMO pointer readers such as deprecated `get_gmo_data(rawPtr)` style flows.
- CSV-based RTX material mapping such as `RtxSensorMaterialMap.csv`.
- Visual cube markers as evidence that an acoustic sensor exists.

Old scripts and old generated USD files may remain in the repository only as
historical debugging artifacts. They cannot be cited as the official Isaac Sim
6.0 RTX Acoustic method unless they are migrated to the current API above.

## Current Debug Scene Boundary

`scenes/ur10_ee_articulated_debug/ur10_ee_articulated_debug_1m.usda` is a GUI
geometry/debug world. Its blue cube is a visual marker parented under the current
wrist/tool-frame candidate. It is not a functional RTX Acoustic sensor.

The next formal scene must replace or accompany that visual marker with a real
`OmniAcoustic` prim created by `Acoustic` / `Acoustic.create`, then attach an
`AcousticSensor(..., annotators=["generic-model-output"])` runtime wrapper for
GMO data capture.

## Material Policy

For RTX sensor material behavior, use USD-authored non-visual material
attributes or Isaac Sim's `NonVisualMaterial` helper where appropriate. Do not
use removed CSV material-map workflows. Any wall, floor, target, or reflector
material assumptions must be documented as part of the experiment condition.

## Immediate Engineering Rule

Before regenerating formal RTX Acoustic experiments, first create a minimal
official-method smoke test that:

1. Opens the articulated UR10 debug geometry.
2. Parents or transforms a real `OmniAcoustic` prim at the validated tool frame.
3. Defines at least two acoustic sensor mounts and one receiver group.
4. Attaches `AcousticSensor` with `generic-model-output`.
5. Calls `get_data("generic-model-output")` and parses with
   `parse_generic_model_output_data`.
6. Writes a small verification report proving the stage contains `OmniAcoustic`
   and that GMO amplitude samples are non-empty.

## Current Official Smoke Test Status

Date: 2026-06-24

`make official-rtx-acoustic-smoke` now creates a real official-method
`OmniAcoustic` prim in the articulated UR10 debug scene and verifies that the
current Isaac Sim 6.0 acoustic WPM schemas are present. This is a successful
sensor-authoring smoke test.

It is not yet a successful runtime GMO smoke test. The latest diagnostic run
showed:

- `sensor_prim_type = OmniAcoustic`
- `OmniSensorGenericAcousticWpmAPI` is applied
- a Replicator render product is created
- `first_gmo_data = null`
- direct `generic-model-output` polling produced empty parsed GMO frames
- the custom Writer callback did not run

Therefore the project must not claim official-method acoustic capture is working
until the report contains non-null `first_gmo_data` with non-empty GMO amplitude
samples. The next step is an isolated NVIDIA-example-compatible runtime probe
before further UR10 experiment design.

## Isolated Runtime Probe Result

Date: 2026-06-24

`make official-rtx-acoustic-runtime-probe` runs a minimal official RTX Acoustic
scene without UR10. It also fails to produce non-empty parsed GMO in the current
headless Docker setup. The direct annotator returns zero-length CPU `uint8` Warp
arrays and the custom writer callback is not invoked.

This means the immediate blocker is likely the official RTX Acoustic runtime /
Replicator GenericModelOutput path under this Isaac Sim 6.0 DGX Spark headless
container, not the UR10 geometry. Future debugging should first make the minimal
probe pass before changing the UR10 experiment design.

## GUI Runtime Probe Command

Date: 2026-06-24

The next official-method runtime check should be run from the host graphical
desktop terminal:

```bash
cd /home/lab109/song/isaac_acoustic_research
make official-rtx-acoustic-runtime-probe-gui
```

This uses `scripts/run_official_rtx_acoustic_runtime_probe_gui.sh`, starts the
minimal probe with `SimulationApp({"headless": False})`, and keeps the GUI open
briefly after writing reports. This is the current preferred next diagnostic
step before changing the UR10 experiment design.

