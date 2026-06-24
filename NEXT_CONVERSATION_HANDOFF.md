# Next Conversation Handoff

Date: 2026-06-24

Project root: `/home/lab109/song/isaac_acoustic_research`

## 2026-06-24 Latest Handoff: Official RTX Acoustic GUI/Runtime Status

This is the newest state and should be read before the older 2026-06-23 sections below. The project direction changed from "make a generic demo scene" to a stricter requirement: the thesis must be based on the current Isaac Sim 6.0 RTX Acoustic API and not on any older ultrasonic/USS/legacy RTX sensor methods. The user explicitly asked that this rule be remembered in Markdown and followed by the next assistant. Do not introduce examples that use deprecated `isaacsim.sensors.rtx`, old `UltrasonicArray`, old USS examples, or generic cube-only fake sensor logic as if it were the official sensor. The only acceptable acoustic implementation path for the thesis is the official Isaac Sim 6.0 experimental RTX Acoustic stack: `isaacsim.sensors.experimental.rtx.Acoustic`, `AcousticSensor`, `OmniAcoustic`, `OmniSensorGenericAcousticWpmAPI`, `generic-model-output`, `GenericModelOutput`, and `parse_generic_model_output_data`.

Today the work moved from PyRoomAcoustics integration and static visual debug scenes into the actual official Isaac Sim 6.0 RTX Acoustic runtime path. A clean UR10 articulated debug scene now exists and should be treated as the visual base environment, but it is still not the final sensor-producing experiment. It loads an upright articulated UR10-style scene with a visible end-effector sensor marker, target, and room geometry. The important distinction is that the visible blue sensor marker in the GUI is only a geometry/debug marker unless the official `Acoustic` prim is separately authored and attached. Do not tell the user that a visible cube is already a working acoustic sensor. The correct statement is: the debug scene proves the scene layout and UR10 visual context; the official RTX Acoustic smoke/probe scripts are the separate tests for actual sensor authoring and GMO runtime output.

New or important visual/debug scene files from today:

- `scripts/build_ur10_ee_articulated_debug_world.py`
- `scenes/ur10_ee_articulated_debug/ur10_ee_articulated_debug_1m.usda`
- Make target: `make ur10-ee-articulated-debug-world`
- GUI target: `make isaac-gui-ur10-ee-scene`

The older `scenes/ur10_ee_debug_world/ur10_ee_debug_1m.usda` exists, but the more important current visual base is the articulated debug world above. The old capture USD files under `scenes/ur10_ee_raw_gmo/` should not be used as canonical GUI geometry because they came from previous capture/export state and previously showed the UR10 lying on the floor or carrying stale Replicator/syntheticdata state. They are useful as artifacts, not as the clean base environment.

A new official UR10 RTX Acoustic smoke script was added to separate actual sensor authoring from the visual marker. It opens the articulated UR10 scene, deactivates or ignores the visual marker, and creates a real official RTX Acoustic prim under the UR10 wrist/end-effector hierarchy. The intended real sensor path used by the smoke script is:

`/World/ur10/Geometry/base_link/shoulder_link/upper_arm_link/forearm_link/wrist_1_link/wrist_2_link/wrist_3_link/official_rtx_acoustic`

Related files and target:

- `scripts/official_rtx_acoustic_ur10_smoke.py`
- `results/official_rtx_acoustic_smoke/OFFICIAL_RTX_ACOUSTIC_UR10_SMOKE_REPORT.md`
- `results/official_rtx_acoustic_smoke/official_rtx_acoustic_ur10_smoke_summary.json`
- Make target: `make official-rtx-acoustic-smoke`

The UR10 smoke test has an important partial success: official RTX Acoustic authoring works. The script can create an `OmniAcoustic` prim, apply the current official acoustic API schemas, create an `AcousticSensor`, and produce a render product path. However, the runtime GMO data path still does not produce a valid parsed acoustic frame. In the reports this appears as `first_gmo_data = null`, direct polling returning empty/invalid data, and writer callbacks not producing valid parsed frames. Do not describe this as a completed acoustic sensing experiment yet. It is currently an authoring success and a runtime-output blocker.

To prove the blocker is not UR10-specific, an isolated minimal official runtime probe was implemented. This script creates only a minimal scene with official `Acoustic("/World/acoustic")`, two cube targets, `AcousticSensor`, direct `sensor.get_data("generic-model-output")`, and a custom `GenericModelOutput` writer. It intentionally avoids UR10, old capture USDs, and any legacy acoustic API. This is the most important diagnostic script for the current blocker.

Related files and target:

- `scripts/official_rtx_acoustic_runtime_probe.py`
- `results/official_rtx_acoustic_runtime_probe/OFFICIAL_RTX_ACOUSTIC_RUNTIME_PROBE_REPORT.md`
- `results/official_rtx_acoustic_runtime_probe/official_rtx_acoustic_runtime_probe_summary.json`
- Make target: `make official-rtx-acoustic-runtime-probe`

The headless minimal runtime probe failed in the same way as the UR10 smoke test. It authored the official sensor, but no valid non-empty parsed `GenericModelOutput` frame was received. Earlier observed values included `writer_calls = 0`, `direct_poll_frames = 120`, `direct_empty_frames = 120`, raw samples like `warp.array(shape=(0,), dtype=uint8, device=cpu)`, and `first_gmo_data = null`. This is strong evidence that the blocker is in the Isaac Sim 6.0 / DGX Spark / container RTX Acoustic runtime or Replicator GMO output path, not in UR10 geometry.

A GUI/non-headless launcher was added because the user specifically wants to open Isaac Sim 6.0 and see the experiment process in the GUI. This launcher uses the same minimal official runtime probe but starts `SimulationApp({"headless": False})`, mounts X11, uses Docker with GPU access, writes a GUI stage, and keeps the GUI open briefly after the run if requested.

Related GUI launcher and target:

- `scripts/run_official_rtx_acoustic_runtime_probe_gui.sh`
- Make target: `make official-rtx-acoustic-runtime-probe-gui`
- GUI stage output: `scenes/rtx_acoustic_official_probe/minimal_official_acoustic_probe_gui.usda`

The recommended rerun command from a host graphical desktop terminal is:

```bash
cd /home/lab109/song/isaac_acoustic_research
FRAMES=60 MAX_RUNTIME_SECONDS=180 KEEP_OPEN_SECONDS=20 PROGRESS_INTERVAL=5 MAX_DIRECT_PARSE_ERRORS=3 make official-rtx-acoustic-runtime-probe-gui
```

If the machine reports timing/TSC problems again, pin the run to one CPU:

```bash
cd /home/lab109/song/isaac_acoustic_research
CPUSET=19 FRAMES=60 MAX_RUNTIME_SECONDS=180 KEEP_OPEN_SECONDS=20 PROGRESS_INTERVAL=5 MAX_DIRECT_PARSE_ERRORS=3 make official-rtx-acoustic-runtime-probe-gui
```

Several GUI/runtime environment errors were encountered and partially worked around today. Earlier `NULL TfWeakPtr<UsdStage>` crashes were related to opening/exported stages too early or using unstable old capture scenes. The current approach avoids relying on those capture USD files as GUI base scenes. Earlier `Cannot calculate frequency: TSC ran backwards` happened in the container/host timing environment; CPU pinning through the launcher is the current workaround. Earlier OptiX denoiser messages about `/usr/share/nvidia/nvoptix.bin` are RTX rendering/denoiser-related and not the central acoustic data blocker. The latest material warnings are also not the central issue.

The latest user-posted error from 2026-06-24 was:

```text
[31.602s] app ready
[usdrt.population.plugin] Unhandled attribute type VtArray<std::string> ...
getModelOutputPtrFromBuffer:: GMO magic number is not correct: 2797144832
[isaacsim.sensors.experimental.rtx.impl.utils] parse_generic_model_output_data: Invalid magic number
```

Interpretation: the `usdrt.population.plugin` material warnings are not fatal. The real issue is that `parse_generic_model_output_data` received a raw buffer that does not contain the valid RTX Acoustic GMO header expected by the official parser. Sometimes the raw buffer is zero-length, and sometimes it is non-empty but has an invalid GMO magic number such as `2797144832`. This should not be treated as a valid sensor measurement. It means the official sensor can be authored, but the runtime GMO output is still not arriving in a parser-compatible format.

To prevent the GUI probe from looking frozen or spamming endless `Invalid magic number` logs, `scripts/official_rtx_acoustic_runtime_probe.py` was patched today with runtime controls and defensive parsing:

- `--max-runtime-seconds` defaults to 300 seconds and stops the frame loop instead of waiting forever.
- `--progress-interval` defaults to 10 frames and prints progress lines such as `probe frame=... direct_empty=... raw_zero=... writer_calls=...`.
- Zero-length raw buffers are now counted as `raw_zero_length_frames` and skipped instead of passed to the parser.
- `--max-direct-parse-errors` defaults to 3. After that many direct parser failures, the script stops directly parsing invalid raw buffers and continues updating the simulation while waiting for writer/valid output.
- The JSON/report now include `timed_out`, `raw_zero_length_frames`, `direct_parse_error_count`, `direct_parse_skipped_after_errors`, and `max_direct_parse_errors`.

The GUI launcher was also updated with matching environment variables:

- `MAX_RUNTIME_SECONDS`
- `PROGRESS_INTERVAL`
- `MAX_DIRECT_PARSE_ERRORS`

The launcher now prints these settings and passes them into the Python probe. Syntax checks after the patch passed:

```bash
/home/lab109/song/venvs/isaac_acoustic_pyroom/bin/python -c "import ast, pathlib; ast.parse(pathlib.Path('scripts/official_rtx_acoustic_runtime_probe.py').read_text()); print('python-ast-ok')"
bash -n scripts/run_official_rtx_acoustic_runtime_probe_gui.sh
```

Important implementation note for the next assistant: `apply_patch` may fail in this project with `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`, and some files are owned by UID `1234` from the Isaac container. Today, file edits had to be made using Docker with `--entrypoint perl`, `-u 1234:1234`, and the project mounted at `/work`. Be careful not to accidentally run Isaac Sim when using the `nvcr.io/nvidia/isaac-sim:6.0.0` image. If using the image only for file edits, always override the entrypoint, for example:

```bash
docker run --rm --entrypoint perl -e ACCEPT_EULA=Y -u 1234:1234 \
  -v /home/lab109/song/isaac_acoustic_research:/work -w /work \
  nvcr.io/nvidia/isaac-sim:6.0.0 ...
```

A mistake occurred today where `docker run ... perl` was executed without overriding the Isaac image entrypoint, which started Isaac Sim instead of running Perl. That container was stopped. Before ending future work, check that no extra Isaac container is left running:

```bash
docker ps --format '{{.ID}} {{.Image}} {{.Names}} {{.Command}}'
```

The current decision boundary is important for the thesis. Achieved today:

- Clean UR10 GUI visual context is available.
- Official RTX Acoustic sensor authoring under the current Isaac Sim 6.0 API is implemented.
- Minimal runtime probe exists and isolates the official acoustic runtime from UR10.
- GUI runtime launcher exists so the user can open Isaac Sim and watch the official probe scene.
- The latest invalid-GMO behavior is now documented and instrumented instead of being an unexplained hang.

Not achieved yet:

- No valid parsed RTX Acoustic GMO frame has been captured from the current official runtime path.
- The visible blue cube/marker is not itself proof of sensor functionality.
- The official GUI probe is not yet a successful acoustic measurement experiment.
- CH201 physical validation is still future work.

The next assistant should not start by adding more PyRoomAcoustics or more thesis prose. The immediate engineering next step is to rerun the GUI probe with the updated bounded command above, then inspect:

```bash
/home/lab109/song/venvs/isaac_acoustic_pyroom/bin/python -m json.tool \
  results/official_rtx_acoustic_runtime_probe/official_rtx_acoustic_runtime_probe_summary.json
```

Key JSON fields to interpret are `pass`, `first_gmo_data`, `writer_calls`, `direct_empty_frames`, `raw_zero_length_frames`, `direct_parse_error_count`, `direct_parse_skipped_after_errors`, and `timed_out`. If `first_gmo_data` remains `null`, `writer_calls` remains zero or non-useful, and direct parse errors continue, record the status as: official Isaac Sim 6.0 RTX Acoustic authoring works, but DGX Spark / ARM64 / Docker / Isaac Sim 6.0 runtime GMO output is not yet producing parser-compatible acoustic frames. That is a real blocker and should be reported honestly, not papered over.

After that, the most useful technical investigation is to compare our minimal script against NVIDIA's own `create_acoustic_basic.py --test` or the exact official sample path inside the Isaac Sim 6.0 container/full app. The goal is to determine whether the official sample can produce valid GMO on this DGX Spark environment. If the official sample also fails, this should be treated as an environment/runtime limitation. If the official sample succeeds, diff its extension loading, render product, writer/orchestrator, and sensor attribute setup against `scripts/official_rtx_acoustic_runtime_probe.py`.

Primary goal: write a thesis / manuscript around Isaac Sim 6.0 RTX Acoustic as
a non-visual robotic ultrasonic sensing simulation pipeline, preparing for
future UR10 + CH201 real-sensor validation.

## 1. User Intent And Thesis Direction

The user is writing a thesis, not just building a demo. The intended academic
direction is:

> Use the latest Isaac Sim 6.0 RTX Acoustic functionality to evaluate the
> feasibility of a reproducible non-visual robotic sensing pipeline. The current
> stage is simulation-only. Future work will add a real UR10 robot and a CH201
> ultrasonic ToF sensor that has not yet been purchased.

The user explicitly wants a professor-level critique, because current AI and
robotics trends are heavily vision/VLM-centered. The thesis should therefore be
positioned as a carefully bounded non-visual sensing methodology, not as a
claim that ultrasonic sensing replaces vision.

Best current framing:

> A reproducible RTX Acoustic raw GMO pipeline for robot-mounted ultrasonic
> sensing, with software repeatability evidence and a UR10-CH201 validation
> protocol for future physical work.

Do not overclaim. Current work is simulation-stage methodology and protocol
preparation.

## 2. Current Manuscript Status

Main manuscript file:

- `THESIS_MANUSCRIPT_DRAFT.md`

Current title:

> A Reproducible Isaac Sim RTX Acoustic Pipeline for Robot-Mounted Ultrasonic
> Sensing: Raw GMO Repeatability and a UR10-CH201 Validation Protocol

The manuscript is now a stronger master's-thesis draft after a Major Revision
pass. It is still not journal/conference submission-ready.

Current manuscript contains:

- title
- English abstract
- Chinese abstract
- keywords
- introduction
- research question and scope
- background and related work
- role of PyRoomAcoustics
- methodology
- feasibility acceptance criteria
- UR10 fixed-pose context
- CH201-oriented comparison schema
- results
- peak value mean/SD/CV table for six distances and two signal ways
- discussion
- limitations
- conclusion
- figure list
- draft references/evidence map
- revision checklist

Important correction already made:

- The draft no longer says "five independent runs".
- It now says "five fresh-process repeated executions".
- These are software repeatability checks, not independent physical samples.

Important section names already fixed:

- `CH201 Proxy Validation` was renamed to
  `CH201-Oriented Comparison Schema Integrity Check`.
- `validation issues = 0` is now explained as project-defined
  schema/completeness/segmentation checking, not physical validity.

## 3. Key Academic Judgment

The project is viable as a master's thesis methodology / pilot study if framed
correctly.

Strongest defensible contribution:

> Establish and audit a reproducible Isaac Sim RTX Acoustic raw GMO pipeline,
> preserve signal-way semantics, characterize controlled software
> repeatability, and define a future UR10-CH201 task-level validation protocol.

Not yet defensible:

- completed physical CH201 validation
- UR10 articulation or IK validation
- CH201 raw waveform equivalence with RTX Acoustic GMO
- physical time-of-arrival from `sample_index`, `peak_index`, or
  `first_threshold_index`
- PyRoomAcoustics as ground truth for RTX Acoustic
- generalization to all materials, angles, robots, sensors, or environments

Current academic score estimate after revision:

- before Major Revision: about 65/100
- after Major Revision: closer to a solid thesis draft, roughly 75/100
- still blocked for publication until citations and CH201/hardware evidence
  improve

## 4. Major Revision Work Already Completed

Created / updated:

- `THESIS_MANUSCRIPT_DRAFT.md`
- `ARS_THESIS_PIPELINE.md`
- `THESIS_FIGURE_MANIFEST.md`
- `MAJOR_REVISION_RESPONSE.md`

`MAJOR_REVISION_RESPONSE.md` maps external review comments to revision actions.
It is important because it records why the manuscript changed.

Major reviewer concerns already addressed:

- title overstated UR10/CH201 completion
- "five independent runs" overclaimed statistical independence
- feasibility was not predefined
- CH201 proxy was called validation
- GMO feature semantics risked physical overinterpretation
- PyRoomAcoustics story drifted from the current thesis
- results needed a complete mean/SD/CV table
- `validation issues=0` could be misread as physical validation

Remaining reviewer concerns:

- citation placeholders A01-A11 are not final citations
- CH201 datasheet / SDK fields are not verified
- method metadata is incomplete
- no real CH201/UR10 data yet
- no multi-factor simulation study yet for material, angle, or occlusion

## 5. Literature And Citation State

Literature files:

- `LITERATURE_MATRIX.md`
- `LITERATURE_REVIEW_REPORT.md`

Verified official/vendor sources:

- S01 NVIDIA Isaac Sim 6.0 RTX Acoustic Sensor documentation
  - URL used:
    `https://docs.isaacsim.omniverse.nvidia.com/6.0.0/sensors/isaacsim_sensors_rtx_acoustic.html`
- S02 TDK InvenSense CH201 official product page
  - URL used:
    `https://invensense.tdk.com/en-us/products/chirp-ultrasonic/ch201`
- A11 NIST Technical Note 1297
  - URL used:
    `https://www.nist.gov/pml/nist-technical-note-1297`

Candidate academic sources A01-A10 exist in the literature matrix, but they are
not yet citation-verified. Treat them as candidate sources until DOI/arXiv/venue
metadata and claim-level support are checked.

Do not write final reference list yet.

Next literature task:

1. Verify A01-A11 metadata.
2. Convert verified sources to BibTeX.
3. Mark which claims each source actually supports.

## 6. Experiment / Data State

Formal UR10-context simulation repeatability has already run.

Known completed outputs:

- 30 raw CSV files
- 30 summary CSV files
- 30 exported USDA scene files
- 60 feature rows
- 96 statistics rows
- project validator issues = 0

Important output roots:

- `outputs/repeatability_raw_gmo`
- `outputs/ur10_ee_raw_gmo`
- `outputs/ch201_sim_proxy`

Important generated reports:

- `REPEATABILITY_REPORT.md`
- `UR10_EE_REPEATABILITY_REPORT.md`
- `outputs/ch201_sim_proxy/CH201_SIM_PROXY_REPORT.md`
- `METHODOLOGY_AUDIT.md`

Important scripts:

- `scripts/experiment_1_raw_gmo_capture.py`
- `scripts/experiment_1_repeatability_capture.py`
- `scripts/analyze_repeatability.py`
- `scripts/experiment_4_ur10_ee_acoustic_capture.py`
- `scripts/analyze_ur10_ee_repeatability.py`
- `scripts/analyze_ch201_sim_proxy.py`
- `scripts/run_ur10_ee_acoustic_pipeline.sh`
- `scripts/run_ch201_sim_proxy.sh`

Useful make targets already used:

- `make ur10-ee-acoustic`
- `make ch201-sim-proxy`

Important interpretation:

- signal-way segmentation matters
- two signal ways have different behavior
- signal way 1 shows stronger distance-dependent peak/energy response
- signal way 0 is comparatively flat from 1.0 m to 3.0 m
- this is simulation feature response, not physical ranging behavior

## 7. PyRoomAcoustics Decision

The user asked about:

- `/home/lab109/下載/ai-pyroomacoustics-main`

That project was inspected. It is an interactive PyRoomAcoustics room-acoustics
simulator:

- FastAPI backend
- Three.js frontend
- AudioWorklet convolution
- PyRoomAcoustics RIR/RT60/EDC/spectrum
- OpenAI room recommendation

It does not contain:

- UR10
- CH201
- RTX Acoustic GMO
- ultrasonic ToF real measurement data

Decision:

> Keep PyRoomAcoustics only as a secondary interpretability baseline or
> project-history artifact. Do not make it the main thesis story. Do not treat
> it as ground truth for RTX Acoustic.

This was added to `THESIS_MANUSCRIPT_DRAFT.md` section
`3.6 Role of PyRoomAcoustics`.

## 8. Codebase-Memory MCP Deployment

The user asked to inspect and deploy:

- `https://github.com/win4r/codebase-memory-mcp-pro.git`

Repo cloned to:

- `/home/lab109/song/codebase-memory-mcp-pro`

This fork has no prebuilt release binary. It must be built from source.

Build command used:

```bash
cd /home/lab109/song/codebase-memory-mcp-pro
./scripts/build.sh
```

Build result:

- build succeeded
- built binary: `/home/lab109/song/codebase-memory-mcp-pro/build/c/codebase-memory-mcp`
- binary size: about 255 MB
- version output: `codebase-memory-mcp dev`
- architecture: Linux ARM64 / aarch64

Stable installed binary:

- `/home/lab109/.local/bin/codebase-memory-mcp`

MCP configs updated to use stable path:

- `/home/lab109/.codex/config.toml`
- `/home/lab109/.codex/AGENTS.md`
- `/home/lab109/.claude/.mcp.json`
- `/home/lab109/.claude.json`
- `/home/lab109/.openclaw/openclaw.json`

Configured MCP command:

```text
/home/lab109/.local/bin/codebase-memory-mcp
```

Important warning from upstream fork:

- Do not run `codebase-memory-mcp update`.
- The fork README says that `update` pulls official upstream release and can
  overwrite this integrated fork build.
- To update this fork, use `git pull` in the repo and rerun
  `./scripts/build.sh`, then copy binary again to `~/.local/bin`.

Auto-index setting:

```text
auto_index = false
auto_index_limit = 50000
```

This was left disabled intentionally to avoid automatic scanning of large
folders.

## 9. Codebase-Memory MCP Verification

Indexed project:

```bash
/home/lab109/.local/bin/codebase-memory-mcp cli index_repository \
  '{"repo_path":"/home/lab109/song/isaac_acoustic_research"}'
```

Result:

```text
project: home-lab109-song-isaac_acoustic_research
nodes: 837
edges: 1254
```

Verified commands:

```bash
/home/lab109/.local/bin/codebase-memory-mcp --version
/home/lab109/.local/bin/codebase-memory-mcp config list
/home/lab109/.local/bin/codebase-memory-mcp cli list_projects
/home/lab109/.local/bin/codebase-memory-mcp cli search_graph \
  '{"project":"home-lab109-song-isaac_acoustic_research","name_pattern":".*Ur10.*|.*CH201.*|.*extract_features.*","limit":5}'
/home/lab109/.local/bin/codebase-memory-mcp cli get_architecture \
  '{"project":"home-lab109-song-isaac_acoustic_research"}'
```

The graph can find:

- thesis sections
- UR10 sections
- CH201 sections
- scripts
- function entry points
- architecture summary

Note:

- The current Codex conversation may not dynamically load newly installed MCP
  tools.
- A new Codex session should pick up the new MCP server from
  `/home/lab109/.codex/config.toml`.

## 10. Environment Notes For Next Assistant

Working directory is usually:

- `/home/lab109/song`

Project directory:

- `/home/lab109/song/isaac_acoustic_research`

Important environment behavior:

- Some normal commands fail inside sandbox with:
  `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`
- When that happens, rerun important commands with escalation.
- This occurred for `git`, `python3`, `git status`, `ls -l`, and build scripts.

File ownership issue:

- Some project files are not owned by the current user.
- Direct `apply_patch` into project may fail.
- Known workaround:
  1. copy project file to temp file under `/home/lab109/song`
  2. edit temp file with `apply_patch`
  3. use Docker UID 1234 to copy back:

```bash
docker run --rm \
  -v /home/lab109/song:/host \
  -u 1234:1234 \
  --entrypoint cp \
  nvcr.io/nvidia/isaac-sim:6.0.0 \
  /host/TEMP_FILE \
  /host/isaac_acoustic_research/TARGET_FILE
```

This workaround was used repeatedly and works.

Approved / useful commands seen in prior work:

- `make ur10-ee-acoustic`
- `make ch201-sim-proxy`
- `docker run ... nvcr.io/nvidia/isaac-sim:6.0.0 ...`
- `/home/lab109/.local/bin/codebase-memory-mcp cli ...`
- `./scripts/build.sh` inside `codebase-memory-mcp-pro`

## 11. Recommended Next Work

Highest priority:

1. Create `CH201_REAL_LOGGER_SPEC.md`.
   - Define future real-sensor logger fields.
   - Include timestamp, target distance, CH201 measured distance, valid echo,
     signal strength/confidence if available, UR10 joint state, TCP pose,
     sensor-to-flange transform, material, angle, temperature/environment notes.

2. Obtain and verify CH201 datasheet / SDK.
   - Verify range.
   - Verify interface.
   - Verify output fields.
   - Verify whether confidence or signal-strength is exposed.
   - Verify whether raw waveform-like data is exposed. Assume no until proven.

3. Add missing method metadata.
   - target size
   - target material
   - target surface angle
   - scene coordinates
   - RTX center frequency
   - bandwidth
   - pulse configuration
   - ray parameters
   - warm-up frames
   - capture frame
   - threshold definition
   - Docker image digest
   - script revision / commit equivalent
   - determinism/random-seed controls

4. Citation verification.
   - Verify A01-A11.
   - Create BibTeX.
   - Replace placeholder citations only after source-level verification.

5. Decide whether to add a broader simulation-only factor experiment before
   hardware arrives.
   Candidate factors:
   - target material
   - target angle
   - occlusion
   - near/far geometry
   - sensor mounting offset

## 12. What Not To Do

Do not:

- claim CH201 validation is complete
- claim CH201 raw waveform equals RTX Acoustic GMO
- claim `peak_index` is physical ToF
- claim five simulator reruns are independent physical samples
- treat PyRoomAcoustics as RTX Acoustic ground truth
- run `codebase-memory-mcp update`
- enable auto-index blindly on large directories
- overwrite project files without respecting ownership workaround

## 13. Useful Quick Commands

Index current thesis project:

```bash
/home/lab109/.local/bin/codebase-memory-mcp cli index_repository \
  '{"repo_path":"/home/lab109/song/isaac_acoustic_research"}'
```

List indexed projects:

```bash
/home/lab109/.local/bin/codebase-memory-mcp cli list_projects
```

Search project graph:

```bash
/home/lab109/.local/bin/codebase-memory-mcp cli search_graph \
  '{"project":"home-lab109-song-isaac_acoustic_research","name_pattern":".*CH201.*|.*UR10.*","limit":10}'
```

Get architecture:

```bash
/home/lab109/.local/bin/codebase-memory-mcp cli get_architecture \
  '{"project":"home-lab109-song-isaac_acoustic_research"}'
```

Check MCP config:

```bash
rg -n "codebase-memory-mcp" \
  /home/lab109/.codex/config.toml \
  /home/lab109/.codex/AGENTS.md \
  /home/lab109/.claude/.mcp.json \
  /home/lab109/.claude.json \
  /home/lab109/.openclaw/openclaw.json
```

Rebuild fork if needed:

```bash
cd /home/lab109/song/codebase-memory-mcp-pro
git pull
./scripts/build.sh
cp build/c/codebase-memory-mcp /home/lab109/.local/bin/codebase-memory-mcp
```

## 14. Best Next Assistant Opening

Start by saying:

> I read `NEXT_CONVERSATION_HANDOFF.md`. The project is currently at a
> simulation-only thesis draft stage after Major Revision. The next best step is
> to create `CH201_REAL_LOGGER_SPEC.md` and verify CH201 datasheet/SDK fields,
> while keeping RTX Acoustic GMO claims bounded to simulation feature response.

Then proceed with CH201 logger spec or citation verification, depending on the
user's request.

## 15. Update: Experiment 4 RTX x PyRoomAcoustics Implemented

Date: 2026-06-23

Experiment 4 has been implemented as a formal cross-model characterization
pipeline. The thesis positioning is now:

> RTX Acoustic provides robot ultrasonic sensing simulation features, while
> PyRoomAcoustics provides an interpretable RIR/RT60/early-reflection reference
> under a documented shared shoebox-style geometry. The comparison is feature
> trend characterization, not validation and not ground truth matching.

New scripts:

- `scripts/experiment_4_pra_reference.py`
  - Reads/integrates the external project location:
    `/home/lab109/下載/ai-pyroomacoustics-main/backend/server.py`
  - Uses direct PyRoomAcoustics APIs instead of importing the FastAPI app,
    because the external backend imports web/OpenAI dependencies at module load.
  - Default geometry policy: `formal_ur10_expanded_reference_room`
  - Default room: `4.5 m x 3.0 m x 2.8 m`
  - Default receiver: `[1.08, 1.5, 1.0]`
  - Default distances: `0.5, 1.0, 1.5, 2.0, 2.5, 3.0 m`
  - The 4.5 m x-dimension is intentional: the formal UR10 RTX receiver at
    `x=1.08` plus the 3.0 m source distance would exceed a strict 4.0 m room.

- `scripts/analyze_experiment_4_rtx_pra.py`
  - Reads formal RTX UR10-context features from
    `outputs/ur10_ee_raw_gmo/features/ur10_ee_repeatability_features.csv`.
  - Filters to `repeat_001` through `repeat_005`, excluding pilot/smoke rows.
  - Aggregates RTX features by distance and signal way.
  - Joins them with PRA features by target distance.
  - Computes Spearman trend/cross-model correlations and labels each feature
    pair as `trend_agreement`, `trend_disagreement`, or
    `no_clear_monotonic_relation`.

New Make targets:

```bash
make experiment-4-pra-reference
make experiment-4-rtx-pra
make experiment-4
```

Generated Experiment 4 outputs:

- `outputs/experiment_4_pra_reference/pra_reference_features.csv`
- `outputs/experiment_4_pra_reference/PRA_REFERENCE_REPORT.md`
- `outputs/experiment_4_rtx_pra_comparison/feature_comparison.csv`
- `outputs/experiment_4_rtx_pra_comparison/correlation_summary.csv`
- `outputs/experiment_4_rtx_pra_comparison/trend_label_summary.csv`
- `outputs/experiment_4_rtx_pra_comparison/EXPERIMENT_4_RTX_PRA_REPORT.md`
- `outputs/experiment_4_rtx_pra_comparison/exp4_distance_vs_rtx_peak_value.png`
- `outputs/experiment_4_rtx_pra_comparison/exp4_distance_vs_pra_rir_peak_abs.png`
- `outputs/experiment_4_rtx_pra_comparison/exp4_rtx_peak_vs_pra_rir_peak.png`
- `outputs/experiment_4_rtx_pra_comparison/exp4_rtx_energy_vs_pra_early_energy.png`

Observed Experiment 4 trend summary:

- PRA RIR abs peak decreases monotonically with distance:
  `pra_distance_rho = -1.0` for the peak feature.
- PRA direct delay increases monotonically with distance:
  `pra_distance_rho = 1.0`.
- RTX signal way 1 peak/energy increase with distance, while PRA RIR
  peak/early energy decrease, producing `trend_disagreement`.
- RTX signal way 1 threshold-index proxy agrees directionally with PRA direct
  delay, producing `trend_agreement`.
- RTX signal way 0 feature pairs are mostly `no_clear_monotonic_relation`.

Interpretation to preserve in thesis:

- PyRoomAcoustics is an interpretable room-acoustics reference baseline.
- PyRoomAcoustics is not RTX Acoustic ground truth.
- RTX GMO peak/amplitude is not calibrated pressure.
- RTX GMO peak/threshold index is not physical ToF.
- Disagreement is an informative result because the two simulators model
  different sensing regimes.

Verification performed:

```bash
/home/lab109/song/venvs/isaac_acoustic_pyroom/bin/python -B -c "for p in ['scripts/experiment_4_pra_reference.py','scripts/analyze_experiment_4_rtx_pra.py']: compile(open(p, encoding='utf-8').read(), p, 'exec'); print('compile-ok')"
make experiment-4
```

Both completed successfully. Four generated PNGs were also checked by loading
with `matplotlib.image.imread`; all had shape `(768, 1024, 4)` and non-empty
pixel ranges.

Codebase-memory was re-indexed with MCP, but the indexer reported that
`scripts/` was excluded in fast mode. Do not assume the graph can find the new
Experiment 4 Python functions unless the indexer configuration is changed.

## 16. Updated Recommended Next Work

Highest priority now:

1. Integrate Experiment 4 into `THESIS_MANUSCRIPT_DRAFT.md`.
   - Add RQ3.
   - Add Experiment 4 method section.
   - Add trend-label results table.
   - Add the four Experiment 4 figures from `THESIS_FIGURE_MANIFEST.md`.
   - Keep wording as cross-model characterization, not validation.

2. Verify citations and build BibTeX.
   - Candidate sources A01-A10 still need metadata and claim-level verification.
   - Official sources S01/S02/A11 are stronger anchors but still need final
     reference formatting.

3. Create `CH201_REAL_LOGGER_SPEC.md`.
   - This remains important for the future-work validation protocol.
   - Do not claim CH201 validation is complete.

4. Decide whether to run a strict `4.0 m x 3.0 m x 2.8 m` proposal-geometry PRA
   sensitivity check.
   - If done, use a receiver/target convention that keeps all sources inside
     the room, and report it as sensitivity analysis rather than the formal
     UR10-aligned Experiment 4.

## 17. Updated Best Next Assistant Opening

Start by saying:

> I read `NEXT_CONVERSATION_HANDOFF.md`. Experiment 4 has now been implemented:
> PyRoomAcoustics is connected as an interpretable RIR/RT60 reference baseline,
> and RTX/PRA trend comparison outputs are available under
> `outputs/experiment_4_*`. The next best step is to integrate RQ3 and
> Experiment 4 into `THESIS_MANUSCRIPT_DRAFT.md`, then finish citation
> verification and the CH201 real-logger spec.

## 18. Update: Isaac GUI Base Environment Debug World

Date: 2026-06-23

The old UR10 EE capture USDA files should not be used as the visual base
environment for geometry claims. They can load in Isaac Sim, but the UR10 asset
appears in an invalid lying/floor pose and the scene may carry capture-time
Replicator/syntheticdata state. Treat those files as capture artifacts, not as
the canonical GUI geometry environment.

New clean debug scene:

- `scenes/ur10_ee_debug_world/ur10_ee_debug_1m.usda`
- `scenes/ur10_ee_debug_world/UR10_EE_DEBUG_WORLD_REPORT.md`
- generator: `scripts/build_ur10_ee_debug_world.py`
- GUI launcher: `scripts/open_ur10_ee_scene_gui.sh`
- make targets: `make ur10-ee-debug-world`, `make isaac-gui-ur10-ee-scene`

Purpose:

- viewer/debug geometry only
- separates base-environment inspection from RTX Acoustic capture
- contains room geometry, referenced UR10 asset, expected flange marker, blue
  acoustic sensor marker, red 1 m target marker, and sensor-to-target axis
- hides two walls and the ceiling for easier GUI inspection
- intentionally contains no Replicator writer or GMO/syntheticdata graph

Verification performed:

```bash
make ur10-ee-debug-world
/home/lab109/song/venvs/isaac_acoustic_pyroom/bin/python -c 'import ast,pathlib; ast.parse(pathlib.Path("scripts/build_ur10_ee_debug_world.py").read_text()) ; print("syntax-ok")'
```

Isaac headless loader verification also passed with:

```text
stage-open True
/World True Xform
/World/ur10 True Xform
/World/expected_ee_acoustic_setup/sensor_body True Cube
/World/expected_ee_acoustic_setup/target True Cube
/World/room/floor True Cube
```

How to open from the host graphical desktop terminal:

```bash
cd /home/lab109/song/isaac_acoustic_research
make ur10-ee-debug-world
make isaac-gui-ur10-ee-scene
```

By default the launcher opens Isaac Sim empty for stability. After the GUI is
ready, use `File > Open` and select:

```text
/workspace/isaac_acoustic_research/scenes/ur10_ee_debug_world/ur10_ee_debug_1m.usda
```

If the ARM timing crash appears again (`TSC ran backwards`), retry with:

```bash
CPUSET=19 make isaac-gui-ur10-ee-scene
```

`AUTO_OPEN_SCENE=1 make isaac-gui-ur10-ee-scene` exists, but manual File > Open
is currently the more stable path.

Interpretation boundary:

- This debug world proves the USD base environment can be generated and opened.
- It does not prove RTX Acoustic capture is running.
- It does not prove the sensor is rigidly parented to UR10 `tool0`.
- It does not yet fix the UR10 default asset pose.
- It should be used as the new foundation before regenerating formal UR10 EE
  capture scenes.

Immediate next engineering step:

1. Fix or replace the UR10 visual/kinematic base so the manipulator appears in a
   valid upright pose.
2. Apply the intended joint positions in USD/articulation, not only as metadata.
3. Identify and validate the real flange/tool frame.
4. Parent the acoustic sensor mount to the validated tool frame.
5. Only then regenerate formal RTX Acoustic capture scenes.

## 19. Current Base Environment Fix: Articulated UR10 EE Debug World

The previous pure USD debug world is no longer the preferred GUI base scene.
It was useful for isolating room/target/sensor objects, but it still referenced
the UR10 asset in its flat default import pose.

A new Isaac-authored articulated debug world has been added and verified:

```text
scenes/ur10_ee_articulated_debug/ur10_ee_articulated_debug_1m.usda
scenes/ur10_ee_articulated_debug/UR10_EE_ARTICULATED_DEBUG_REPORT.md
scripts/build_ur10_ee_articulated_debug_world.py
```

This scene is generated through Isaac Sim's articulation runtime before export.
It sets the UR10 joints, places the base in the room, parents a blue debug
acoustic sensor cube under the `wrist_3_link` candidate, and places a red target
1 m along the sensor/tool forward direction.

Verified on 2026-06-23:

```text
make ur10-ee-articulated-debug-world: PASS
Isaac headless stage open: PASS
/World/ur10: present
/World/room/floor: present
/World/target: present
/World/ur10/.../wrist_3_link/ee_acoustic_sensor_body: present
UR10 bbox size: [0.750295, 0.438461, 0.80383]
Tool position: [1.19874, 1.65843, 0.577482]
Sensor position: [1.19918, 1.738, 0.569275]
Target position: [1.2047, 2.73271, 0.466686]
Sensor-target distance: 1 m
```

The GUI launcher now defaults to this articulated scene:

```bash
cd /home/lab109/song/isaac_acoustic_research
make isaac-gui-ur10-ee-scene
```

By default the launcher opens Isaac Sim empty for stability. After the GUI is
ready, use `File > Open` and select:

```text
/workspace/isaac_acoustic_research/scenes/ur10_ee_articulated_debug/ur10_ee_articulated_debug_1m.usda
```

If the ARM timing crash appears again (`TSC ran backwards`), retry with:

```bash
CPUSET=19 make isaac-gui-ur10-ee-scene
```

Interpretation boundary:

- This fixes the basic visual/geometry environment enough for GUI inspection.
- It is still a debug world, not an RTX Acoustic GMO capture scene.
- The sensor is parented under the `wrist_3_link` candidate; the exact UR10
  `tool0`/flange frame still needs final validation before formal capture.
- The old `scenes/ur10_ee_raw_gmo/*.usda` files should not be used as visual
  evidence of a valid UR10 end-effector setup.

Next engineering step:

1. Open this articulated scene in GUI and visually confirm UR10, sensor, target,
   and room geometry.
2. Validate the exact UR10 flange/tool frame instead of relying only on
   `wrist_3_link`.
3. Regenerate the formal RTX Acoustic capture scenes using this articulated pose
   and a parented sensor mount.

## 20. Hard Rule: Use Only the Current Isaac Sim 6.0 RTX Acoustic Method

As of 2026-06-24, the formal thesis implementation must follow the current
Isaac Sim 6.0 RTX Acoustic documentation. Do not continue formal development
from old ultrasonic / legacy RTX sensor workflows.

Canonical local policy file:

```text
RTX_ACOUSTIC_OFFICIAL_METHOD.md
```

Official references:

```text
https://docs.isaacsim.omniverse.nvidia.com/latest/sensors/isaacsim_sensors_rtx_acoustic.html
https://docs.isaacsim.omniverse.nvidia.com/latest/migration_guides/isaac_sim_6_0/sensors_rtx_to_experimental_rtx.html
https://docs.isaacsim.omniverse.nvidia.com/latest/sensors/isaacsim_sensors_rtx_annotators.html
https://docs.isaacsim.omniverse.nvidia.com/latest/sensors/isaacsim_sensors_rtx_materials.html
https://docs.omniverse.nvidia.com/kit/docs/omni.sensors.nv.acoustic/3.0.0/acoustic_extension.html
```

Formal implementation must use:

- `isaacsim.sensors.experimental.rtx.Acoustic`
- `isaacsim.sensors.experimental.rtx.AcousticSensor`
- `OmniAcoustic` prims with `OmniSensorGenericAcousticWpmAPI`
- multi-apply sensor mounts and receiver groups
- `generic-model-output` annotator
- `parse_generic_model_output_data`

Do not use as formal method:

- `IsaacSensorCreateRtxUltrasonic`
- deprecated `isaacsim.sensors.rtx` creation APIs
- old raw-GMO pointer reader patterns
- visual cube markers as evidence of a functional acoustic sensor
- removed CSV material-map workflows

The current articulated UR10 scene is still geometry/debug only. The blue cube
marks the intended end-effector sensor body location, but it is not a functional
RTX Acoustic sensor. The next code step must create an official-method minimal
smoke test that places a real `OmniAcoustic` / `AcousticSensor` at the validated
UR10 tool frame and verifies non-empty parsed GMO output.

## 21. Update: Official RTX Acoustic UR10 Smoke Test Status

Date: 2026-06-24

The official-method smoke test has been implemented, but it does not yet pass
GMO runtime validation.

Implemented files/targets:

```text
scripts/official_rtx_acoustic_ur10_smoke.py
results/official_rtx_acoustic_smoke/OFFICIAL_RTX_ACOUSTIC_UR10_SMOKE_REPORT.md
results/official_rtx_acoustic_smoke/official_rtx_acoustic_ur10_smoke_summary.json
scenes/rtx_acoustic_official_smoke/ur10_official_acoustic_smoke.usda
make official-rtx-acoustic-smoke
```

What now works:

- The script opens the articulated UR10 debug scene.
- The visual debug sensor marker is deactivated.
- A real official `OmniAcoustic` prim is created under the current
  `wrist_3_link` candidate path:
  `/World/ur10/Geometry/base_link/shoulder_link/upper_arm_link/forearm_link/wrist_1_link/wrist_2_link/wrist_3_link/official_rtx_acoustic`
- The prim type is `OmniAcoustic`.
- The prim has `OmniSensorGenericAcousticWpmAPI` plus WPM acoustic sensor mount,
  receiver group, and firing sequence schemas.
- `AcousticSensor` creates a render product at a path similar to
  `/Render/OmniverseKit/HydraTextures/rtx_sensor_*`.
- The script writes a JSON and Markdown diagnostic report.

What does not work yet:

- No non-empty parsed GenericModelOutput frame is produced.
- Direct `sensor.get_data("generic-model-output")` returns a buffer every frame,
  but `parse_generic_model_output_data` yields empty data and Isaac logs
  invalid GMO magic-number warnings.
- The Replicator writer callback was not invoked in the 120-frame diagnostic
  run (`writer_calls = 0`).
- Adding `rep.orchestrator.step()` inside the frame loop caused the run to hang
  and was reverted.
- NVIDIA's own `create_acoustic_basic.py --test` example also ran without
  printing "First data received" on this DGX Spark / Isaac Sim 6.0 container,
  so this may be a platform/headless/runtime issue rather than only a UR10 scene
  issue.

Current interpretation:

- The project now proves official-method sensor authoring in the UR10 scene.
- It does not yet prove official-method acoustic GMO capture.
- Do not claim the new smoke test validates a functional acoustic sensor until
  `first_gmo_data` is non-null.
- Keep old legacy raw-GMO results as historical data only; do not mix them into
  the new official-method claim.

Next engineering step:

1. Create an isolated official minimal runtime probe, separate from UR10, that
   copies NVIDIA's `create_acoustic_basic.py` but records writer callbacks,
   direct annotator metadata, raw buffer type/shape/device, render product path,
   and parse result for more frames.
2. Run that probe in the same Isaac Sim 6.0 container.
3. If the minimal official probe also cannot produce non-empty GMO, document it
   as an Isaac Sim 6.0 DGX Spark/headless runtime blocker and test GUI/non-headless
   or NVIDIA-recommended launch flags.
4. Only after the minimal official probe passes should the UR10-mounted official
   smoke test be promoted from authoring smoke to full runtime smoke.

## 22. Update: Isolated Official RTX Acoustic Runtime Probe Also Fails

Date: 2026-06-24

An isolated non-UR10 runtime probe was added and run to separate the official RTX
Acoustic runtime issue from the UR10 scene geometry.

New files/target:

```text
scripts/official_rtx_acoustic_runtime_probe.py
make official-rtx-acoustic-runtime-probe
results/official_rtx_acoustic_runtime_probe/OFFICIAL_RTX_ACOUSTIC_RUNTIME_PROBE_REPORT.md
results/official_rtx_acoustic_runtime_probe/official_rtx_acoustic_runtime_probe_summary.json
scenes/rtx_acoustic_official_probe/minimal_official_acoustic_probe.usda
```

Run result:

```text
Status: FAIL
sensor prim type: OmniAcoustic
OmniSensorGenericAcousticWpmAPI: present
render product path: /Render/OmniverseKit/HydraTextures/rtx_sensor_*
writer_calls: 0
direct_poll_frames: 120
direct_empty_frames: 120
first_gmo_data: null
raw direct samples: warp.array(shape=(0,), dtype=uint8, device=cpu)
```

Interpretation:

- The failure is reproducible even without UR10.
- Official `Acoustic` authoring succeeds, but the `GenericModelOutput` runtime
  path is returning empty buffers in this Isaac Sim 6.0 headless Docker setup.
- This strengthens the hypothesis that the blocker is platform/headless/runtime
  configuration rather than UR10 geometry.
- Continue to avoid old Ultrasonic/legacy APIs as formal method.

Recommended next debug path:

1. Run the minimal probe in GUI/non-headless mode or with NVIDIA-recommended RTX
   sensor launch settings.
2. Check whether any extra Acoustic/Replicator extension or setting is required
   for `GenericModelOutput` writer callbacks in Isaac Sim 6.0 on DGX Spark ARM64.
3. If GUI/non-headless produces non-empty GMO, port that launch/config path back
   to the UR10 smoke test.
4. If GUI/non-headless also fails, document as an Isaac Sim 6.0 DGX Spark RTX
   Acoustic runtime limitation and keep formal thesis claims at authoring/
   environment/pipeline-readiness level until NVIDIA support or a runtime fix is
   available.

## 23. Update: GUI Runtime Probe Launcher Added

Date: 2026-06-24

A GUI/non-headless launcher was added for the isolated official RTX Acoustic
runtime probe. This is the next debug path after the headless runtime probe
returned zero-length GMO buffers.

New/updated files:

```text
scripts/official_rtx_acoustic_runtime_probe.py
scripts/run_official_rtx_acoustic_runtime_probe_gui.sh
Makefile
```

New command to run from the host graphical desktop terminal:

```bash
cd /home/lab109/song/isaac_acoustic_research
make official-rtx-acoustic-runtime-probe-gui
```

Useful options:

```bash
FRAMES=240 KEEP_OPEN_SECONDS=60 make official-rtx-acoustic-runtime-probe-gui
CPUSET=19 FRAMES=240 KEEP_OPEN_SECONDS=60 make official-rtx-acoustic-runtime-probe-gui
```

Behavior:

- Uses Docker/X11/xauth settings matching the existing Isaac GUI launcher.
- Runs `official_rtx_acoustic_runtime_probe.py --gui`.
- Writes GUI probe outputs under:
  `results/official_rtx_acoustic_runtime_probe/`
- Exports GUI probe stage to:
  `scenes/rtx_acoustic_official_probe/minimal_official_acoustic_probe_gui.usda`

Interpretation rule:

- If GUI probe produces non-null `first_gmo_data`, port the working GUI/runtime
  config back to the UR10 official smoke test.
- If GUI probe still returns zero-length GMO buffers, treat Isaac Sim 6.0 RTX
  Acoustic GMO runtime on this DGX Spark environment as a current blocker and
  do not claim official runtime capture is complete.

