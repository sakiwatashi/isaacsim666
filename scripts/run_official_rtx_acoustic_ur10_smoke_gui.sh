#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-/home/lab109/song/isaac_acoustic_research}"
IMAGE="${IMAGE:-nvcr.io/nvidia/isaac-sim:6.0.0}"
XAUTH_FILE="${XAUTH_FILE:-/tmp/.isaac_sim_docker.xauth}"
CPUSET="${CPUSET:-15-19}"
FRAMES="${FRAMES:-240}"
KEEP_OPEN_SECONDS="${KEEP_OPEN_SECONDS:-60}"
MAX_RUNTIME_SECONDS="${MAX_RUNTIME_SECONDS:-300}"
PROGRESS_INTERVAL="${PROGRESS_INTERVAL:-10}"
MAX_DIRECT_PARSE_ERRORS="${MAX_DIRECT_PARSE_ERRORS:-3}"
SCENE_MODE="${SCENE_MODE:-procedural}"
OUTPUT_STAGE="/workspace/isaac_acoustic_research/scenes/rtx_acoustic_official_smoke/ur10_official_acoustic_smoke_gui.usda"

if [[ -z "${DISPLAY:-}" ]]; then
  echo "DISPLAY is not set. Run this from the host graphical desktop terminal." >&2
  exit 2
fi

DOCKER_XAUTH_ARGS=()
if command -v xauth >/dev/null 2>&1; then
  touch "$XAUTH_FILE"
  if xauth nlist "$DISPLAY" 2>/dev/null | sed -e 's/^..../ffff/' | xauth -f "$XAUTH_FILE" nmerge - 2>/dev/null; then
    chmod 644 "$XAUTH_FILE"
    DOCKER_XAUTH_ARGS=(-e XAUTHORITY="$XAUTH_FILE" -v "$XAUTH_FILE:$XAUTH_FILE:ro")
  fi
fi

if [[ ${#DOCKER_XAUTH_ARGS[@]} -eq 0 ]]; then
  echo "Could not prepare an Xauthority cookie for Docker." >&2
  echo "Trying local X11 access fallback with: xhost +local:" >&2
  if command -v xhost >/dev/null 2>&1; then
    xhost +local: >/dev/null
  else
    echo "xhost is not installed or not in PATH." >&2
    exit 2
  fi
fi

echo "Running official RTX Acoustic UR10 smoke in GUI mode:"
echo "  display:           $DISPLAY"
echo "  cpuset:            $CPUSET"
echo "  frames:            $FRAMES"
echo "  keep open seconds: $KEEP_OPEN_SECONDS"
echo "  max runtime sec:   $MAX_RUNTIME_SECONDS"
echo "  progress interval: $PROGRESS_INTERVAL"
echo "  max parse errors:  $MAX_DIRECT_PARSE_ERRORS"
echo "  scene mode:        $SCENE_MODE"
echo "  output stage:      $OUTPUT_STAGE"
if [[ ${#DOCKER_XAUTH_ARGS[@]} -gt 0 ]]; then
  echo "  xauth:             $XAUTH_FILE"
else
  echo "  xauth:             xhost local fallback"
fi
echo

docker run --rm -i --entrypoint bash --gpus all --network=host --ipc=host --cpuset-cpus="$CPUSET" \
  -e ACCEPT_EULA=Y \
  -e PRIVACY_CONSENT=Y \
  -e DISPLAY="$DISPLAY" \
  -e QT_X11_NO_MITSHM=1 \
  -e NVIDIA_DRIVER_CAPABILITIES=all \
  "${DOCKER_XAUTH_ARGS[@]}" \
  -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  -v /home/lab109/song/isaac-sim-docker/cache/main:/isaac-sim/.cache:rw \
  -v /home/lab109/song/isaac-sim-docker/cache/computecache:/isaac-sim/.nv/ComputeCache:rw \
  -v /home/lab109/song/isaac-sim-docker/logs:/isaac-sim/.nvidia-omniverse/logs:rw \
  -v /home/lab109/song/isaac-sim-docker/config:/isaac-sim/.nvidia-omniverse/config:rw \
  -v /home/lab109/song/isaac-sim-docker/data:/isaac-sim/.local/share/ov/data:rw \
  -v /home/lab109/song/isaac-sim-docker/pkg:/isaac-sim/.local/share/ov/pkg:rw \
  -v /home/lab109/song/ov-cache/hub:/var/cache/hub:rw \
  -v "$PROJECT_ROOT:/workspace/isaac_acoustic_research:rw" \
  -u 1234:1234 \
  "$IMAGE" \
  -lc "cd /isaac-sim && ./python.sh /workspace/isaac_acoustic_research/scripts/official_rtx_acoustic_ur10_smoke.py --overwrite --gui --scene-mode '$SCENE_MODE' --frames '$FRAMES' --keep-open-seconds '$KEEP_OPEN_SECONDS' --output-stage '$OUTPUT_STAGE' --max-runtime-seconds '$MAX_RUNTIME_SECONDS' --progress-interval '$PROGRESS_INTERVAL' --max-direct-parse-errors '$MAX_DIRECT_PARSE_ERRORS'"
