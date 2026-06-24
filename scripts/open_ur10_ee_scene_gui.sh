#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-/home/lab109/song/isaac_acoustic_research}"
IMAGE="${IMAGE:-nvcr.io/nvidia/isaac-sim:6.0.0}"
DEFAULT_SCENE="scenes/ur10_ee_articulated_debug/ur10_ee_articulated_debug_1m.usda"
SCENE="${1:-${SCENE:-$DEFAULT_SCENE}}"
XAUTH_FILE="${XAUTH_FILE:-/tmp/.isaac_sim_docker.xauth}"
CPUSET="${CPUSET:-15-19}"
AUTO_OPEN_SCENE="${AUTO_OPEN_SCENE:-0}"

if [[ -z "${DISPLAY:-}" ]]; then
  echo "DISPLAY is not set. Run this from a graphical desktop terminal, or export DISPLAY first." >&2
  exit 2
fi

if [[ "$SCENE" = /* ]]; then
  HOST_SCENE="$SCENE"
  if [[ "$HOST_SCENE" == "$PROJECT_ROOT/"* ]]; then
    CONTAINER_SCENE="/workspace/isaac_acoustic_research/${HOST_SCENE#"$PROJECT_ROOT"/}"
  else
    echo "Absolute SCENE must be inside PROJECT_ROOT: $PROJECT_ROOT" >&2
    exit 2
  fi
else
  HOST_SCENE="$PROJECT_ROOT/$SCENE"
  CONTAINER_SCENE="/workspace/isaac_acoustic_research/$SCENE"
fi

if [[ ! -f "$HOST_SCENE" ]]; then
  echo "Scene file not found: $HOST_SCENE" >&2
  echo "Generate the articulated debug world first with: make ur10-ee-articulated-debug-world" >&2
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

echo "Opening Isaac Sim GUI:"
echo "  host scene:      $HOST_SCENE"
echo "  container scene: $CONTAINER_SCENE"
echo "  display:         $DISPLAY"
echo "  cpuset:          $CPUSET"
echo "  auto open scene: $AUTO_OPEN_SCENE"
if [[ ${#DOCKER_XAUTH_ARGS[@]} -gt 0 ]]; then
  echo "  xauth:           $XAUTH_FILE"
else
  echo "  xauth:           xhost local fallback"
fi
echo
if [[ "$AUTO_OPEN_SCENE" != "1" ]]; then
  echo "Isaac Sim will open empty for stability. After the GUI is ready, use File > Open and select:"
  echo "  $CONTAINER_SCENE"
  echo
fi

if [[ "$AUTO_OPEN_SCENE" == "1" ]]; then
  ISAAC_CMD='cd /isaac-sim && ./isaac-sim.sh --exec /workspace/isaac_acoustic_research/scripts/open_stage_on_startup.py'
else
  ISAAC_CMD='cd /isaac-sim && ./isaac-sim.sh'
fi

docker run --rm -it --entrypoint bash --gpus all --network=host --ipc=host --cpuset-cpus="$CPUSET" \
  -e ACCEPT_EULA=Y \
  -e PRIVACY_CONSENT=Y \
  -e DISPLAY="$DISPLAY" \
  -e QT_X11_NO_MITSHM=1 \
  -e NVIDIA_DRIVER_CAPABILITIES=all \
  -e ISAAC_SCENE="$CONTAINER_SCENE" \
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
  -lc "$ISAAC_CMD"
