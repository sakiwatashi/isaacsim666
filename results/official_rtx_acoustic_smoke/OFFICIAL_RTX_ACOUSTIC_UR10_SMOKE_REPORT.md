# Official RTX Acoustic UR10 Smoke Report

Status: **FAIL**

## Official Method

This smoke test uses `isaacsim.sensors.experimental.rtx.Acoustic`, `AcousticSensor`, a GenericModelOutput Writer/direct annotator probe, and `parse_generic_model_output_data`, matching the Isaac Sim 6.0 standalone acoustic examples.

It does not use deprecated Ultrasonic/USS commands or old raw-GMO pointer readers.

## Files

- input scene: `/workspace/isaac_acoustic_research/scenes/ur10_ee_articulated_debug/ur10_ee_articulated_debug_1m.usda`
- output stage: `/workspace/isaac_acoustic_research/scenes/rtx_acoustic_official_smoke/ur10_official_acoustic_smoke.usda`
- JSON summary: `/workspace/isaac_acoustic_research/results/official_rtx_acoustic_smoke/official_rtx_acoustic_ur10_smoke_summary.json`

## Runtime Mode

- GUI mode: `False`
- frames requested: `30`
- max runtime seconds: `180.0`
- writer calls: `0`
- direct poll frames: `30`
- direct empty frames: `30`
- raw zero-length frames: `30`
- timed out: `False`

## Stage Checks

| Check | Value |
|---|---|
| sensor path | `/World/ur10/Geometry/base_link/shoulder_link/upper_arm_link/forearm_link/wrist_1_link/wrist_2_link/wrist_3_link/official_rtx_acoustic` |
| render product path | `/Render/OmniverseKit/HydraTextures/rtx_sensor_16541865369133` |
| sensor prim type | `OmniAcoustic` |
| api schemas | `['OmniSensorGenericAcousticWpmAPI', 'OmniSensorWpmAcousticSensorMountAPI:m001', 'OmniSensorWpmAcousticSensorMountAPI:m002', 'OmniSensorWpmAcousticRxGroupAPI:g001', 'OmniSensorAPI', 'OmniSensorEncryptionAPI', 'OmniSensorWpmAcousticFiringSeqAPI:seq001']` |
| tool link candidate | `/World/ur10/Geometry/base_link/shoulder_link/upper_arm_link/forearm_link/wrist_1_link/wrist_2_link/wrist_3_link` |
| tool position m | `[1.19874, 1.65843, 0.577482]` |
| sensor world position m | `[1.19918, 1.738, 0.569275]` |
| deactivated debug markers | `['/World/ur10/Geometry/base_link/shoulder_link/upper_arm_link/forearm_link/wrist_1_link/wrist_2_link/wrist_3_link/ee_acoustic_sensor_body', '/World/tool_frame_marker']` |

## GMO Data Check

No non-empty GenericModelOutput frame was received.

Runtime diagnostics: writer_calls=0, writer_missing_render_products=0, writer_missing_gmo=0, writer_empty_frames=0, direct_poll_frames=30, direct_missing_frames=0, direct_empty_frames=30, raw_zero_length_frames=30, timed_out=False.

## Boundary

This is a method smoke test, not the final formal experiment. It proves official `OmniAcoustic` authoring on the UR10 EE geometry, but it does not yet prove runtime GMO capture for this scene. Target geometry and non-visual material settings still need a controlled formal design.
