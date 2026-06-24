# Official RTX Acoustic Runtime Probe Report

Status: **PASS**

This probe isolates NVIDIA's current Isaac Sim 6.0 RTX Acoustic runtime from the UR10 scene.

## Checks

- sensor prim type: `OmniAcoustic`
- api schemas: `['OmniSensorGenericAcousticWpmAPI', 'OmniSensorWpmAcousticSensorMountAPI:m001', 'OmniSensorWpmAcousticSensorMountAPI:m002', 'OmniSensorWpmAcousticRxGroupAPI:g001', 'OmniSensorAPI', 'OmniSensorEncryptionAPI', 'OmniSensorWpmAcousticFiringSeqAPI:seq001']`
- render product path: `/Render/OmniverseKit/HydraTextures/rtx_sensor_17437965708740`
- writer calls: `1`
- direct poll frames: `3`
- direct empty frames: `3`
- first GMO source: `writer`
- JSON summary: `/workspace/isaac_acoustic_research/results/official_rtx_acoustic_runtime_probe/official_rtx_acoustic_runtime_probe_summary.json`

First GMO data: `{'frame': 0, 'num_elements': 640, 'timestamp_ns': 83333333, 'unique_transmitter_ids': [0], 'unique_receiver_ids': [0, 1], 'unique_channel_ids': [0], 'amplitude_min': 0.3174915611743927, 'amplitude_max': 4738.57568359375, 'amplitude_mean': 243.2531280517578, 'amplitude_std': 812.4794311523438}`
