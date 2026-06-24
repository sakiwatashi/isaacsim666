# AI Handoff Status

Date: 2026-06-25

Project root: `/home/lab109/song/isaac_acoustic_research`

GitHub repository: `https://github.com/sakiwatashi/isaacsim666`

Current branch: `main`

Latest pushed commit before this handoff: `f4e4d72 Prepare official RTX Acoustic smoke diagnostics`

## 1. Current Objective

This is a thesis/research project around Isaac Sim 6.0 RTX Acoustic for non-visual robotic ultrasonic sensing simulation.

The current goal is not to make a visual demo. The goal is to build and verify a formal Isaac Sim 6.0 RTX Acoustic pipeline that can later be connected to a UR10 robot and a CH201 ultrasonic ToF sensor for real-world validation.

The formal method must use the current Isaac Sim 6.0 experimental RTX Acoustic stack:

- `isaacsim.sensors.experimental.rtx.Acoustic`
- `isaacsim.sensors.experimental.rtx.AcousticSensor`
- `OmniAcoustic`
- `OmniSensorGenericAcousticWpmAPI`
- `generic-model-output`
- `GenericModelOutput`
- `parse_generic_model_output_data`

Older ultrasonic / USS / legacy RTX sensor APIs are historical references only. A visible cube or visual marker is not evidence that an RTX Acoustic sensor is working.

## 2. What We Did In This Session

### 2.1 Prepared And Pushed The Project To GitHub

The project directory was not a git repository. We initialized it as a local git repo, created `.gitignore`, committed the relevant source/documentation files, and pushed them to GitHub.

Pushed repository:

```text
https://github.com/sakiwatashi/isaacsim666
```

Branch:

```text
main
```

First pushed commit:

```text
f4e4d72 Prepare official RTX Acoustic smoke diagnostics
```

### 2.2 Avoided Uploading Large Generated Artifacts

The project contains large generated data and USD scene outputs. We intentionally did not push these folders:

- `scenes/` around 845 MB
- `outputs/` around 24 MB
- `assets/` around 6.7 MB
- `logs/`
- `scripts/__pycache__/`
- local Isaac/Omniverse cache folders

The pushed repo includes source code, documentation, small official diagnostic reports, and small JSON summaries.

### 2.3 Added Git Ignore Rules

`.gitignore` excludes generated and local-only files:

- Python cache files
- virtual environments
- Isaac Sim / Omniverse runtime logs and caches
- generated experiment outputs
- generated scenes
- local assets
- editor and environment files

This keeps the GitHub repo useful for AI/code review without pushing huge generated datasets.

### 2.4 Confirmed GitHub CLI Authentication

The machine was previously authenticated as `Cody20179`. The user then logged in with the intended GitHub account:

```text
sakiwatashi
```

After that, `git push -u origin main` succeeded.

## 3. Important Files For Review

The most important files for another AI or engineer to inspect are:

```text
scripts/official_rtx_acoustic_runtime_probe.py
scripts/official_rtx_acoustic_ur10_smoke.py
scripts/run_official_rtx_acoustic_runtime_probe_gui.sh
scripts/run_official_rtx_acoustic_ur10_smoke_gui.sh
Makefile
RTX_ACOUSTIC_OFFICIAL_METHOD.md
PROGRESS.md
NEXT_CONVERSATION_HANDOFF.md
results/official_rtx_acoustic_runtime_probe/official_rtx_acoustic_runtime_probe_summary.json
results/official_rtx_acoustic_smoke/official_rtx_acoustic_ur10_smoke_summary.json
```

If the reviewer needs UR10 geometry context, also inspect:

```text
scripts/build_ur10_ee_articulated_debug_world.py
```

The generated scene files are not in GitHub because they are large and generated.

## 4. What Is Working

### 4.1 Official RTX Acoustic Sensor Authoring Works

The official UR10 smoke script can create a real current-method RTX Acoustic sensor using Isaac Sim 6.0 APIs.

Authoring-side successes:

- an `OmniAcoustic` prim can be created
- the official acoustic WPM schema can be applied
- an `AcousticSensor` runtime wrapper can be created
- a render product path can be produced
- the code no longer treats a visual cube as the sensor

This proves the project has moved from visual/debug markers toward the real Isaac Sim 6.0 acoustic sensor stack.

### 4.2 Minimal Root-Level Runtime Probe Has A Known PASS History

Earlier minimal official runtime probing at a simple root-level acoustic path was able to produce valid writer-based GMO data in a GUI/root-level setup.

Representative known-good values from that direction included:

```text
first_gmo_source = writer
num_elements = 640
receiver IDs = [0, 1]
amplitude values were non-empty
```

This suggests that the official RTX Acoustic pipeline can produce valid GMO data in at least some simple runtime configurations.

### 4.3 Current Scripts Are Better Instrumented

The smoke/probe scripts now record diagnostics instead of only hanging or failing silently. The current JSON/report fields include:

- `pass`
- `first_gmo_data`
- `writer_calls`
- `direct_empty_frames`
- `raw_zero_length_frames`
- `direct_parse_error_count`
- `direct_parse_skipped_after_errors`
- `timed_out`

This makes the failure state easier to explain and debug.

## 5. What Is Not Working

### 5.1 Headless UR10 Official Smoke Still Fails

The current headless UR10 smoke result is still a failure.

Observed failure signature:

```text
raw_zero_length_frames = 30
writer_calls = 0
first_gmo_data = null
```

Meaning:

- direct `sensor.get_data("generic-model-output")` polling did not produce a valid non-empty acoustic GMO frame
- the custom writer callback did not fire
- no valid parsed `GenericModelOutput` was captured
- therefore this is not yet a successful acoustic measurement experiment

### 5.2 Current Failure Is Runtime GMO Output, Not Basic Sensor Authoring

The important distinction is:

```text
Sensor authoring works.
Runtime GMO output is not yet working in the failing UR10/headless path.
```

The code can create the sensor, but the sensor output path is not producing a parser-compatible buffer in the failing configuration.

### 5.3 GUI UR10 Smoke Also Has A Runtime Problem

GUI UR10 attempts got through sensor/writer creation, but then hung or stalled during the first app update when the acoustic sensor was placed under the nested UR10 wrist/end-effector path.

This points to a possible interaction between:

- nested UR10 prim path
- `OmniAcoustic`
- Isaac Sim app update loop
- Replicator / writer output path
- GUI vs headless runtime behavior

It does not prove the UR10 scene is impossible. It means the current UR10 runtime configuration is not stable enough to claim success.

## 6. Current Main Technical Problem

The main technical problem is:

```text
Why does the official UR10 RTX Acoustic smoke test produce no valid GMO data?
```

The failure currently appears as:

```text
raw_zero_length_frames = 30
writer_calls = 0
first_gmo_data = null
```

In other observed runs, the parser also reported invalid GMO magic numbers, for example:

```text
parse_generic_model_output_data: Invalid magic number
```

Interpretation:

- zero-length raw buffers mean there is no data to parse
- invalid magic number means the buffer is not a valid GenericModelOutput acoustic payload
- `writer_calls = 0` means the Replicator writer path did not deliver frames
- `first_gmo_data = null` means no usable acoustic frame was found from either path

This is why the project must not claim that official UR10 RTX Acoustic capture is complete yet.

## 7. Current Best Hypothesis

The best current hypothesis is that this is not a simple Python parsing bug.

It is more likely a runtime/configuration issue around Isaac Sim 6.0 RTX Acoustic GenericModelOutput production, especially in these conditions:

- headless Docker execution
- DGX Spark / ARM64 / container environment
- Replicator writer not firing
- direct generic-model-output returning zero-length raw buffers
- nested UR10 end-effector prim path
- GUI app update hanging when the acoustic sensor is placed under the UR10 path

There may be two different behaviors:

1. A simple root-level official acoustic scene can produce valid writer GMO in GUI/simple conditions.
2. The UR10/nested/headless path currently produces zero-length direct frames and no writer callbacks.

The next debugging step is to compare those two cases carefully.

## 8. Why We Should Not Fake A PASS

The thesis depends on a correct method. A PASS requires at least one valid parsed acoustic GMO frame with non-empty amplitude samples.

A valid PASS should include:

- non-null `first_gmo_data`
- non-empty `num_elements`
- meaningful signal-way metadata
- amplitude values
- either writer output or direct sensor output that parses correctly

Current UR10/headless smoke does not satisfy this.

So the honest status is:

```text
Official RTX Acoustic sensor authoring under Isaac Sim 6.0 works.
Official UR10 runtime GMO capture is still blocked.
```

## 9. Commands Already Used Or Relevant

Project root:

```bash
cd /home/lab109/song/isaac_acoustic_research
```

Official runtime probe:

```bash
make official-rtx-acoustic-runtime-probe
```

Official runtime probe GUI:

```bash
make official-rtx-acoustic-runtime-probe-gui
```

Official UR10 smoke:

```bash
make official-rtx-acoustic-smoke
```

Official UR10 smoke GUI:

```bash
make official-rtx-acoustic-smoke-gui
```

Useful bounded GUI run:

```bash
FRAMES=60 MAX_RUNTIME_SECONDS=180 KEEP_OPEN_SECONDS=20 PROGRESS_INTERVAL=5 MAX_DIRECT_PARSE_ERRORS=3 make official-rtx-acoustic-runtime-probe-gui
```

If timing/TSC issues appear, pin to one CPU:

```bash
CPUSET=19 FRAMES=60 MAX_RUNTIME_SECONDS=180 KEEP_OPEN_SECONDS=20 PROGRESS_INTERVAL=5 MAX_DIRECT_PARSE_ERRORS=3 make official-rtx-acoustic-runtime-probe-gui
```

Inspect JSON summaries:

```bash
/home/lab109/song/venvs/isaac_acoustic_pyroom/bin/python -m json.tool results/official_rtx_acoustic_runtime_probe/official_rtx_acoustic_runtime_probe_summary.json
/home/lab109/song/venvs/isaac_acoustic_pyroom/bin/python -m json.tool results/official_rtx_acoustic_smoke/official_rtx_acoustic_ur10_smoke_summary.json
```

## 10. Validation Done Before Push

Before the first GitHub push, lightweight checks were run:

```bash
bash -n scripts/run_official_rtx_acoustic_runtime_probe_gui.sh
bash -n scripts/run_official_rtx_acoustic_ur10_smoke_gui.sh
```

Both shell syntax checks passed.

Python syntax checks were also run with bytecode output redirected to `/tmp` because project `__pycache__` is owned by the Isaac container UID:

```bash
PYTHONPYCACHEPREFIX=/tmp/isaac_acoustic_pycache python3 -m py_compile \
  scripts/official_rtx_acoustic_runtime_probe.py \
  scripts/official_rtx_acoustic_ur10_smoke.py \
  scripts/build_ur10_ee_articulated_debug_world.py
```

This check passed.

## 11. Environment And Permission Notes

Many files in this project are owned by UID `1234` because they were created inside the Isaac Sim container.

Normal host editing may fail with permission errors. Earlier, `apply_patch` failed when trying to create `.gitignore`, so file edits were made using the Isaac container with:

```bash
docker run --rm --entrypoint perl -u 1234:1234 \
  -v /home/lab109/song/isaac_acoustic_research:/work \
  nvcr.io/nvidia/isaac-sim:6.0.0 ...
```

Important: when using the Isaac image only for file edits, always override the entrypoint. Otherwise the container may start Isaac Sim instead of running the intended edit command.

## 12. Recommended Next Steps

### Step 1: Make Minimal Official Runtime Probe Reliably Pass

Before changing the UR10 experiment again, verify whether the minimal official runtime probe can produce valid GMO under the same environment.

Focus on:

- writer callback behavior
- direct `generic-model-output` behavior
- whether GUI mode differs from headless mode
- whether root-level `/World/acoustic` differs from nested UR10 path

### Step 2: Compare Against NVIDIA Official Sample

Find and run the official Isaac Sim 6.0 acoustic sample inside the container or full Isaac installation, especially anything similar to:

```text
create_acoustic_basic.py
inspect_acoustic_gmo.py
```

If NVIDIA official sample also fails in this environment, then the problem is probably an Isaac Sim / platform / container runtime limitation.

If NVIDIA official sample succeeds, diff it against:

```text
scripts/official_rtx_acoustic_runtime_probe.py
scripts/official_rtx_acoustic_ur10_smoke.py
```

Compare:

- extension loading
- app update order
- timeline/orchestrator usage
- render product creation
- writer attachment
- acoustic sensor path
- sensor mount / receiver group attributes
- GUI vs headless config

### Step 3: Only Then Return To UR10

After a minimal official scene reliably produces valid GMO, move that exact working pattern into the UR10 end-effector scene.

The UR10 smoke should not be considered solved until it produces:

```text
first_gmo_data != null
num_elements > 0
valid amplitude samples
writer_calls > 0 or valid direct parsed frames
```

## 13. Short Status For Another AI

Use this short version if asking another AI:

```text
We are using Isaac Sim 6.0 official experimental RTX Acoustic, not legacy USS.
The repo is pushed at https://github.com/sakiwatashi/isaacsim666.
Sensor authoring works: OmniAcoustic + official acoustic schemas + AcousticSensor.
But UR10/headless runtime capture fails: raw_zero_length_frames=30,
writer_calls=0, first_gmo_data=null. GUI UR10 mode can create the sensor/writer
but stalls at app update when placed under the nested UR10 wrist path. The key
question is why GenericModelOutput is not being produced or delivered in the
UR10/headless path, while simpler root-level official probes have shown valid
writer GMO before. Please inspect the runtime probe and UR10 smoke scripts,
especially writer/orchestrator/render-product setup, extension loading, app
update loop, and sensor prim path differences.
```

