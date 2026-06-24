# DGX Runbook

Use this runbook on the DGX Spark host after copying this project to:

```text
/home/lab109/song/isaac_acoustic_research
```

## 1. Enter Isaac Sim Container

```bash
docker run --name isaac-sim --entrypoint bash -it --gpus all --rm --network=host \
  -e "ACCEPT_EULA=Y" \
  -e "PRIVACY_CONSENT=Y" \
  -v /home/lab109/song/isaac-sim-docker/cache/main:/isaac-sim/.cache:rw \
  -v /home/lab109/song/isaac-sim-docker/cache/computecache:/isaac-sim/.nv/ComputeCache:rw \
  -v /home/lab109/song/isaac-sim-docker/logs:/isaac-sim/.nvidia-omniverse/logs:rw \
  -v /home/lab109/song/isaac-sim-docker/config:/isaac-sim/.nvidia-omniverse/config:rw \
  -v /home/lab109/song/isaac-sim-docker/data:/isaac-sim/.local/share/ov/data:rw \
  -v /home/lab109/song/isaac-sim-docker/pkg:/isaac-sim/.local/share/ov/pkg:rw \
  -v /home/lab109/song/ov-cache/hub:/var/cache/hub:rw \
  -v /home/lab109/song/isaac_acoustic_research:/workspace/isaac_acoustic_research:rw \
  -u 1234:1234 \
  nvcr.io/nvidia/isaac-sim:6.0.0
```

If Docker reports that the `isaac-sim` name is already in use:

```bash
docker stop isaac-sim
docker rm isaac-sim
```

## 2. Run RTX Acoustic Geometry Benchmark

Inside the container:

```bash
cd /isaac-sim
./python.sh /workspace/isaac_acoustic_research/scripts/experiment_1_room_geometry.py
```

Expected outputs:

```text
/home/lab109/song/isaac_acoustic_research/outputs/experiment_1_room_geometry/
/home/lab109/song/isaac_acoustic_research/scenes/experiment_1_room_geometry/
```

## 3. Capture Raw RTX GMO For Repeatability Work

For thesis-methodology work, prefer one RTX distance per fresh Isaac Sim Python
process. This avoids stale render-product/writer behavior that can appear after
stage resets in a multi-distance process.

Inside the container:

```bash
cd /isaac-sim
./python.sh /workspace/isaac_acoustic_research/scripts/experiment_1_raw_gmo_capture.py \
  --distance 1.5 \
  --run-id repeat_001
```

Expected outputs:

```text
outputs/experiment_1_raw_gmo/exp1_distance_1.5m_repeat_001_raw.csv
outputs/experiment_1_raw_gmo/exp1_distance_1.5m_repeat_001_summary.csv
scenes/experiment_1_raw_gmo/exp1_distance_1.5m_repeat_001.usda
```

After collecting one or more raw CSV files, extract reproducible features on
the host:

```bash
cd /home/lab109/song/isaac_acoustic_research
/home/lab109/song/venvs/isaac_acoustic_pyroom/bin/python \
  scripts/extract_rtx_features.py \
  outputs/experiment_1_raw_gmo/*_raw.csv \
  --output-csv outputs/experiment_1_raw_gmo/rtx_features.csv
```

The raw CSV stores per-sample `tx_id`, `rx_id`, `channel_id`, `sample_index`,
and `amplitude`. The feature CSV derives peak, absolute peak, thresholded first
arrival index, and sample-window energy proxies. Treat `sample_index` as an
array index until the physical GMO timing metadata is verified.

## 4. Run PyRoomAcoustics Baselines

Use a Python environment with `pyroomacoustics`, `numpy`, `matplotlib`, and
`scipy` installed.

```bash
cd /home/lab109/song/isaac_acoustic_research
python3 -m pip install -r requirements.txt
python3 scripts/experiment_2_pyroom_baseline.py
python3 scripts/experiment_3_pyroom_absorption_sensitivity.py
```

## 5. Run Shared Feature Analysis

```bash
cd /home/lab109/song/isaac_acoustic_research
python3 scripts/analysis_compare_features.py
```

Expected outputs:

```text
outputs/analysis/feature_comparison.csv
outputs/analysis/correlation_summary.txt
outputs/analysis/rtx_distance_vs_peak.png
outputs/analysis/pra_distance_vs_early_energy.png
outputs/analysis/rtx_pra_feature_scatter.png
```

## 6. Minimum Success Criteria

- Experiment 1 writes `experiment_1_room_geometry_summary.csv`.
- Each RTX distance case has `num_elements > 0`.
- Raw RTX capture writes a non-empty `*_raw.csv` and `*_summary.csv` per run.
- Feature extraction writes `outputs/experiment_1_raw_gmo/rtx_features.csv`.
- Experiment 2 writes `experiment_2_pyroom_baseline_summary.csv`.
- Experiment 3 writes `experiment_3_absorption_sensitivity_summary.csv`.
- Analysis writes `feature_comparison.csv` and at least one PNG figure.
