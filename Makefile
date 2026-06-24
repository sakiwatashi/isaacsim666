PYROOM_PYTHON ?= /home/lab109/song/venvs/isaac_acoustic_pyroom/bin/python
AI_PYROOMACOUSTICS_ROOT ?= /home/lab109/下載/ai-pyroomacoustics-main

.PHONY: repeatability ur10-ee-acoustic ur10-ee-analyze ur10-ee-debug-world ur10-ee-articulated-debug-world isaac-gui-ur10-ee-scene ch201-sim-proxy experiment-4-pra-reference experiment-4-rtx-pra experiment-4 official-rtx-acoustic-smoke official-rtx-acoustic-smoke-gui official-rtx-acoustic-runtime-probe official-rtx-acoustic-runtime-probe-gui

repeatability:
	./scripts/run_repeatability_pipeline.sh

ur10-ee-acoustic:
	./scripts/run_ur10_ee_acoustic_pipeline.sh

ur10-ee-analyze:
	docker run --rm --entrypoint bash -v "$$(pwd):/workspace/isaac_acoustic_research:rw" -u 1234:1234 nvcr.io/nvidia/isaac-sim:6.0.0 -lc "cd /workspace/isaac_acoustic_research && /isaac-sim/python.sh scripts/analyze_ur10_ee_repeatability.py"

ur10-ee-debug-world:
	"$(PYROOM_PYTHON)" scripts/build_ur10_ee_debug_world.py --overwrite

ur10-ee-articulated-debug-world:
	docker run --rm --entrypoint bash -w /isaac-sim --gpus all --network=host --ipc=host --cpuset-cpus="$${CPUSET:-15-19}" -e ACCEPT_EULA=Y -e PRIVACY_CONSENT=Y -v "$$(pwd):/workspace/isaac_acoustic_research:rw" -u 1234:1234 nvcr.io/nvidia/isaac-sim:6.0.0 -lc "./python.sh /workspace/isaac_acoustic_research/scripts/build_ur10_ee_articulated_debug_world.py --overwrite"

official-rtx-acoustic-smoke: ur10-ee-articulated-debug-world
	docker run --rm --entrypoint bash -w /isaac-sim --gpus all --network=host --ipc=host --cpuset-cpus="$${CPUSET:-15-19}" -e ACCEPT_EULA=Y -e PRIVACY_CONSENT=Y -v "$$(pwd):/workspace/isaac_acoustic_research:rw" -u 1234:1234 nvcr.io/nvidia/isaac-sim:6.0.0 -lc "./python.sh /workspace/isaac_acoustic_research/scripts/official_rtx_acoustic_ur10_smoke.py --overwrite --frames $${FRAMES:-120} --max-runtime-seconds $${MAX_RUNTIME_SECONDS:-300} --progress-interval $${PROGRESS_INTERVAL:-10} --max-direct-parse-errors $${MAX_DIRECT_PARSE_ERRORS:-3}"

official-rtx-acoustic-smoke-gui: ur10-ee-articulated-debug-world
	./scripts/run_official_rtx_acoustic_ur10_smoke_gui.sh

official-rtx-acoustic-runtime-probe:
	docker run --rm --entrypoint bash -w /isaac-sim --gpus all --network=host --ipc=host --cpuset-cpus="$${CPUSET:-15-19}" -e ACCEPT_EULA=Y -e PRIVACY_CONSENT=Y -v "$$(pwd):/workspace/isaac_acoustic_research:rw" -u 1234:1234 nvcr.io/nvidia/isaac-sim:6.0.0 -lc "./python.sh /workspace/isaac_acoustic_research/scripts/official_rtx_acoustic_runtime_probe.py --overwrite --frames $${FRAMES:-120}"

official-rtx-acoustic-runtime-probe-gui:
	./scripts/run_official_rtx_acoustic_runtime_probe_gui.sh

isaac-gui-ur10-ee-scene: ur10-ee-articulated-debug-world
	@if [ -n "$(SCENE)" ]; then \
		./scripts/open_ur10_ee_scene_gui.sh "$(SCENE)"; \
	else \
		./scripts/open_ur10_ee_scene_gui.sh; \
	fi

ch201-sim-proxy:
	./scripts/run_ch201_sim_proxy.sh

experiment-4-pra-reference:
	AI_PYROOMACOUSTICS_ROOT="$(AI_PYROOMACOUSTICS_ROOT)" "$(PYROOM_PYTHON)" scripts/experiment_4_pra_reference.py

experiment-4-rtx-pra:
	"$(PYROOM_PYTHON)" scripts/analyze_experiment_4_rtx_pra.py

experiment-4: experiment-4-pra-reference experiment-4-rtx-pra
