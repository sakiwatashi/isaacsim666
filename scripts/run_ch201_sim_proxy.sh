#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-/home/lab109/song/isaac_acoustic_research}"
IMAGE="${IMAGE:-nvcr.io/nvidia/isaac-sim:6.0.0}"
UR10_ROOT="${UR10_ROOT:-outputs/ur10_ee_raw_gmo}"
OUTPUT_ROOT="${OUTPUT_ROOT:-outputs/ch201_sim_proxy}"
DISTANCES=(${DISTANCES:-0.5 1.0 1.5 2.0 2.5 3.0})
RUN_IDS=(${RUN_IDS:-repeat_001 repeat_002 repeat_003 repeat_004 repeat_005})

docker run --rm --entrypoint bash \
  -u 1234:1234 \
  -v "${PROJECT_ROOT}:/workspace/isaac_acoustic_research:rw" \
  "${IMAGE}" \
  -lc "cd /isaac-sim && ./python.sh /workspace/isaac_acoustic_research/scripts/analyze_ch201_sim_proxy.py \
    --ur10-root /workspace/isaac_acoustic_research/${UR10_ROOT} \
    --output-root /workspace/isaac_acoustic_research/${OUTPUT_ROOT} \
    --distances ${DISTANCES[*]} \
    --run-ids ${RUN_IDS[*]}"
