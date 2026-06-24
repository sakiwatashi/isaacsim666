#!/usr/bin/env bash
set -euo pipefail

BATCH_ID="${BATCH_ID:-ur10_ee_repeatability_v1}"
PROJECT_ROOT="${PROJECT_ROOT:-/home/lab109/song/isaac_acoustic_research}"
IMAGE="${IMAGE:-nvcr.io/nvidia/isaac-sim:6.0.0}"
DISTANCES=(${DISTANCES:-0.5 1.0 1.5 2.0 2.5 3.0})
RUN_IDS=(${RUN_IDS:-repeat_001 repeat_002 repeat_003 repeat_004 repeat_005})
OVERWRITE_FLAG="${OVERWRITE_FLAG:-}"

run_capture() {
  local distance="$1"
  local run_id="$2"
  docker run --rm --entrypoint bash --gpus all --network=host \
    -e ACCEPT_EULA=Y \
    -e PRIVACY_CONSENT=Y \
    -v /home/lab109/song/isaac-sim-docker/cache/main:/isaac-sim/.cache:rw \
    -v /home/lab109/song/isaac-sim-docker/cache/computecache:/isaac-sim/.nv/ComputeCache:rw \
    -v /home/lab109/song/isaac-sim-docker/logs:/isaac-sim/.nvidia-omniverse/logs:rw \
    -v /home/lab109/song/isaac-sim-docker/config:/isaac-sim/.nvidia-omniverse/config:rw \
    -v /home/lab109/song/isaac-sim-docker/data:/isaac-sim/.local/share/ov/data:rw \
    -v /home/lab109/song/isaac-sim-docker/pkg:/isaac-sim/.local/share/ov/pkg:rw \
    -v /home/lab109/song/ov-cache/hub:/var/cache/hub:rw \
    -v "${PROJECT_ROOT}:/workspace/isaac_acoustic_research:rw" \
    -u 1234:1234 \
    "${IMAGE}" \
    -lc "cd /isaac-sim && ./python.sh /workspace/isaac_acoustic_research/scripts/experiment_4_ur10_ee_acoustic_capture.py --distance ${distance} --run-id ${run_id} --batch-id ${BATCH_ID} ${OVERWRITE_FLAG}"
}

for distance in "${DISTANCES[@]}"; do
  for run_id in "${RUN_IDS[@]}"; do
    echo "=== UR10 EE RTX Acoustic capture: distance=${distance}, run_id=${run_id}, batch=${BATCH_ID} ==="
    run_capture "${distance}" "${run_id}"
  done
done

docker run --rm --entrypoint bash \
  -v "${PROJECT_ROOT}:/workspace/isaac_acoustic_research:rw" \
  -u 1234:1234 \
  "${IMAGE}" \
  -lc "cd /workspace/isaac_acoustic_research && /isaac-sim/python.sh scripts/analyze_ur10_ee_repeatability.py \
    --batch-id ${BATCH_ID} \
    --distances ${DISTANCES[*]} \
    --run-ids ${RUN_IDS[*]}"
