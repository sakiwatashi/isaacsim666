#!/usr/bin/env bash
set -euo pipefail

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
