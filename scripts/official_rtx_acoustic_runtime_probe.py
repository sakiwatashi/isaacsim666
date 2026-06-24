"""Official Isaac Sim 6.0 RTX Acoustic minimal runtime probe.

This isolates the current official RTX Acoustic runtime from the UR10 scene. It
uses only `isaacsim.sensors.experimental.rtx.Acoustic`, `AcousticSensor`, the
`GenericModelOutput` annotator/writer path, and `parse_generic_model_output_data`.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from isaacsim import SimulationApp

PROJECT_ROOT = Path("/workspace/isaac_acoustic_research")
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "results/official_rtx_acoustic_runtime_probe"
DEFAULT_OUTPUT_STAGE = PROJECT_ROOT / "scenes/rtx_acoustic_official_probe/minimal_official_acoustic_probe.usda"

OFFICIAL_DOCS = (
    "https://docs.isaacsim.omniverse.nvidia.com/latest/sensors/isaacsim_sensors_rtx_acoustic.html",
    "https://docs.isaacsim.omniverse.nvidia.com/latest/migration_guides/isaac_sim_6_0/sensors_rtx_to_experimental_rtx.html",
    "https://docs.isaacsim.omniverse.nvidia.com/latest/sensors/isaacsim_sensors_rtx_annotators.html",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a minimal official RTX Acoustic runtime probe.")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--output-stage", type=Path, default=DEFAULT_OUTPUT_STAGE)
    parser.add_argument("--frames", type=int, default=120)
    parser.add_argument("--tick-rate", type=float, default=20.0)
    parser.add_argument("--center-frequency", type=float, default=40000.0)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--gui", action="store_true", help="Run SimulationApp in non-headless GUI mode.")
    parser.add_argument("--keep-open-seconds", type=float, default=0.0, help="Keep the GUI open after writing reports.")
    parser.add_argument("--max-runtime-seconds", type=float, default=300.0, help="Stop frame loop after this many seconds.")
    parser.add_argument("--progress-interval", type=int, default=10, help="Print frame-loop progress every N frames.")
    parser.add_argument(
        "--max-direct-parse-errors",
        type=int,
        default=3,
        help="Stop direct raw-buffer parsing after this many parser failures.",
    )
    return parser.parse_args()


def token_list_op_items(value: Any) -> list[str]:
    if value is None:
        return []
    for method in ("GetAddedOrExplicitItems", "GetExplicitItems", "GetAddedItems"):
        if hasattr(value, method):
            items = getattr(value, method)()
            if items:
                return [str(x) for x in items]
    try:
        return [str(x) for x in value]
    except TypeError:
        return [str(value)]


def to_jsonable(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(k): to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_jsonable(v) for v in value]
    if hasattr(value, "item"):
        return value.item()
    if isinstance(value, (int, float, str, bool)) or value is None:
        return value
    return str(value)


def summarize_raw(raw: Any) -> dict[str, Any]:
    summary = {"python_type": type(raw).__name__, "repr": repr(raw)[:240]}
    for name in ("shape", "dtype", "device", "size", "ndim"):
        if hasattr(raw, name):
            try:
                summary[name] = str(getattr(raw, name))
            except Exception as exc:  # pragma: no cover - diagnostic only
                summary[name] = f"<error: {exc}>"
    return summary


def main() -> None:
    args = parse_args()
    if args.output_stage.exists() and not args.overwrite:
        raise SystemExit(f"Refusing to overwrite {args.output_stage}; pass --overwrite")

    simulation_app = SimulationApp({"headless": not bool(args.gui)})

    import numpy as np  # noqa: E402
    import omni  # noqa: E402
    import time  # noqa: E402
    import omni.replicator.core as rep  # noqa: E402
    from isaacsim.core.experimental.objects import Cube  # noqa: E402
    from isaacsim.sensors.experimental.rtx import (  # noqa: E402
        Acoustic,
        AcousticSensor,
        parse_generic_model_output_data,
    )
    from omni.replicator.core import Writer  # noqa: E402

    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.output_stage.parent.mkdir(parents=True, exist_ok=True)

    Cube("/World/target", positions=np.array([5.0, 0.0, 0.0]), scales=np.array([2.0, 2.0, 2.0]))
    Cube("/World/target_near", positions=np.array([1.0, 0.0, 0.0]), scales=np.array([0.5, 0.5, 0.5]))

    acoustic = Acoustic(
        "/World/acoustic",
        tick_rate=float(args.tick_rate),
        aux_output_level="BASIC",
        translations=np.array([0.0, 0.0, 1.0]),
        attributes={
            "omni:sensor:WpmAcoustic:centerFrequency": float(args.center_frequency),
            "omni:sensor:WpmAcoustic:sensorMount:m001:position": (0.0, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:sensorMount:m001:rotation": (0.0, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:sensorMount:m002:position": (0.1, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:sensorMount:m002:rotation": (0.0, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:rxGroup:g001:receiverIndices": [0, 1],
        },
    )
    sensor = AcousticSensor(acoustic, annotators=["generic-model-output"], render_vars=["GenericModelOutput"])

    stage = omni.usd.get_context().get_stage()
    acoustic_prim = stage.GetPrimAtPath("/World/acoustic")
    api_schemas = token_list_op_items(acoustic_prim.GetMetadata("apiSchemas"))
    try:
        render_product_path = str(sensor.render_product.GetPath())
    except Exception as exc:  # pragma: no cover - diagnostic only
        render_product_path = f"<unavailable: {exc}>"

    state: dict[str, Any] = {
        "writer_calls": 0,
        "writer_empty_frames": 0,
        "writer_missing_render_products": 0,
        "writer_missing_gmo": 0,
        "writer_parse_errors": [],
        "direct_poll_frames": 0,
        "direct_missing_frames": 0,
        "direct_empty_frames": 0,
        "direct_parse_errors": [],
        "direct_parse_error_count": 0,
        "direct_parse_skipped_after_errors": 0,
        "raw_samples": [],
        "first_gmo_data": None,
        "first_gmo_source": None,
        "frames_seen_by_writer": 0,
        "timed_out": False,
        "raw_zero_length_frames": 0,
    }

    def summarize_gmo(gmo, frame: int) -> dict[str, Any] | None:
        n = int(gmo.numElements)
        if n <= 0:
            return None
        tx_ids = np.ctypeslib.as_array(gmo.x, shape=(n,))
        rx_ids = np.ctypeslib.as_array(gmo.y, shape=(n,))
        ch_ids = np.ctypeslib.as_array(gmo.z, shape=(n,))
        amplitudes = np.ctypeslib.as_array(gmo.scalar, shape=(n,))
        finite = amplitudes[np.isfinite(amplitudes)]
        return {
            "frame": int(frame),
            "num_elements": n,
            "timestamp_ns": int(gmo.timestampNs),
            "unique_transmitter_ids": [int(x) for x in np.unique(tx_ids).tolist()],
            "unique_receiver_ids": [int(x) for x in np.unique(rx_ids).tolist()],
            "unique_channel_ids": [int(x) for x in np.unique(ch_ids).tolist()],
            "amplitude_min": float(np.min(finite)) if finite.size else math.nan,
            "amplitude_max": float(np.max(finite)) if finite.size else math.nan,
            "amplitude_mean": float(np.mean(finite)) if finite.size else math.nan,
            "amplitude_std": float(np.std(finite)) if finite.size else math.nan,
        }

    class OfficialRuntimeProbeWriter(Writer):
        def __init__(self):
            self.data_structure = "renderProduct"
            self.annotators = [rep.annotators.get("GenericModelOutput")]
            self._frame_count = 0

        def write(self, data):
            state["writer_calls"] += 1
            state["frames_seen_by_writer"] = self._frame_count
            if "renderProducts" not in data:
                state["writer_missing_render_products"] += 1
                self._frame_count += 1
                return
            saw_gmo = False
            for _rp_name, rp_data in data["renderProducts"].items():
                gmo_raw = rp_data.get("GenericModelOutput")
                if isinstance(gmo_raw, dict):
                    gmo_raw = gmo_raw.get("data")
                if gmo_raw is None:
                    continue
                saw_gmo = True
                if len(state["raw_samples"]) < 3:
                    state["raw_samples"].append({"source": "writer", **summarize_raw(gmo_raw)})
                try:
                    gmo = parse_generic_model_output_data(gmo_raw)
                except Exception as exc:  # pragma: no cover - diagnostic only
                    if len(state["writer_parse_errors"]) < 5:
                        state["writer_parse_errors"].append(str(exc))
                    continue
                summary = summarize_gmo(gmo, self._frame_count)
                if summary is None:
                    state["writer_empty_frames"] += 1
                    continue
                if state["first_gmo_data"] is None:
                    state["first_gmo_data"] = summary
                    state["first_gmo_source"] = "writer"
            if not saw_gmo:
                state["writer_missing_gmo"] += 1
            self._frame_count += 1

    rep.WriterRegistry.register(OfficialRuntimeProbeWriter)
    sensor.attach_writer("OfficialRuntimeProbeWriter")

    timeline = omni.timeline.get_timeline_interface()
    timeline.play()
    start_time = time.time()
    for frame in range(max(1, int(args.frames))):
        if args.max_runtime_seconds > 0 and time.time() - start_time > float(args.max_runtime_seconds):
            state["timed_out"] = True
            print(f"Probe timeout after {time.time() - start_time:.1f}s at frame {frame}")
            break
        simulation_app.update()
        if args.progress_interval > 0 and frame % int(args.progress_interval) == 0:
            print(
                f"probe frame={frame}/{int(args.frames)} "
                f"direct_empty={state['direct_empty_frames']} "
                f"raw_zero={state['raw_zero_length_frames']} "
                f"writer_calls={state['writer_calls']}"
            )
        if state["first_gmo_data"] is not None:
            break
        state["direct_poll_frames"] += 1
        try:
            raw, _info = sensor.get_data("generic-model-output")
        except Exception as exc:  # pragma: no cover - diagnostic only
            if len(state["direct_parse_errors"]) < 5:
                state["direct_parse_errors"].append(f"get_data: {exc}")
            continue
        if raw is None:
            state["direct_missing_frames"] += 1
            continue
        raw_summary = summarize_raw(raw)
        if len(state["raw_samples"]) < 3:
            state["raw_samples"].append({"source": "direct", **raw_summary})
        if raw_summary.get("size") == "0" or raw_summary.get("shape") == "(0,)":
            state["raw_zero_length_frames"] += 1
            state["direct_empty_frames"] += 1
            continue
        if state["direct_parse_error_count"] >= int(args.max_direct_parse_errors):
            state["direct_parse_skipped_after_errors"] += 1
            continue
        try:
            gmo = parse_generic_model_output_data(raw)
        except Exception as exc:  # pragma: no cover - diagnostic only
            state["direct_parse_error_count"] += 1
            if len(state["direct_parse_errors"]) < 5:
                state["direct_parse_errors"].append(f"parse: {exc}")
            continue
        summary = summarize_gmo(gmo, frame)
        if summary is None:
            state["direct_empty_frames"] += 1
            continue
        state["first_gmo_data"] = summary
        state["first_gmo_source"] = "direct"
        break
    timeline.stop()

    stage.GetRootLayer().Export(str(args.output_stage))

    passed = state["first_gmo_data"] is not None
    summary = {
        "pass": bool(passed),
        "official_docs": OFFICIAL_DOCS,
        "sensor_path": "/World/acoustic",
        "sensor_prim_type": acoustic_prim.GetTypeName(),
        "sensor_api_schemas": api_schemas,
        "render_product_path": render_product_path,
        "frames_requested": int(args.frames),
        "gui_mode": bool(args.gui),
        "keep_open_seconds": float(args.keep_open_seconds),
        "max_runtime_seconds": float(args.max_runtime_seconds),
        "progress_interval": int(args.progress_interval),
        "max_direct_parse_errors": int(args.max_direct_parse_errors),
        **state,
        "output_stage": args.output_stage,
    }

    summary_path = args.output_dir / "official_rtx_acoustic_runtime_probe_summary.json"
    report_path = args.output_dir / "OFFICIAL_RTX_ACOUSTIC_RUNTIME_PROBE_REPORT.md"
    summary_path.write_text(json.dumps(to_jsonable(summary), indent=2, sort_keys=True) + "\n", encoding="utf-8")

    status = "PASS" if passed else "FAIL"
    with report_path.open("w", encoding="utf-8") as f:
        f.write("# Official RTX Acoustic Runtime Probe Report\n\n")
        f.write(f"Status: **{status}**\n\n")
        f.write("This probe isolates NVIDIA's current Isaac Sim 6.0 RTX Acoustic runtime from the UR10 scene.\n\n")
        f.write("## Checks\n\n")
        f.write(f"- sensor prim type: `{summary['sensor_prim_type']}`\n")
        f.write(f"- api schemas: `{api_schemas}`\n")
        f.write(f"- render product path: `{render_product_path}`\n")
        f.write(f"- writer calls: `{state['writer_calls']}`\n")
        f.write(f"- direct poll frames: `{state['direct_poll_frames']}`\n")
        f.write(f"- direct empty frames: `{state['direct_empty_frames']}`\n")
        f.write(f"- raw zero-length frames: `{state['raw_zero_length_frames']}`\n")
        f.write(f"- timed out: `{state['timed_out']}`\n")
        f.write(f"- first GMO source: `{state['first_gmo_source']}`\n")
        f.write(f"- JSON summary: `{summary_path}`\n\n")
        if state["first_gmo_data"] is None:
            f.write("No non-empty parsed GenericModelOutput frame was received.\n")
        else:
            f.write(f"First GMO data: `{state['first_gmo_data']}`\n")

    print(f"Status: {status}")
    print(f"Wrote {report_path}")
    print(f"Wrote {summary_path}")
    print(f"Wrote {args.output_stage}")

    if args.gui and args.keep_open_seconds > 0:
        import time

        deadline = time.time() + float(args.keep_open_seconds)
        while simulation_app.is_running() and time.time() < deadline:
            simulation_app.update()

    simulation_app.close()
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
