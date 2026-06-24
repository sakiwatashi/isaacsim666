"""Experiment 4 PyRoomAcoustics reference feature batch.

This script connects the external ai-pyroomacoustics backend project to the
Isaac Acoustic thesis pipeline at the batch-feature level. It does not start
the FastAPI server or use the browser UI. The formal experiment uses direct
PyRoomAcoustics calls so it can run in the existing pyroom research venv without
FastAPI/OpenAI dependencies.
"""

from __future__ import annotations

import argparse
import csv
import os
import time
from pathlib import Path

import numpy as np


DEFAULT_EXTERNAL_ROOT = "/home/lab109/下載/ai-pyroomacoustics-main"
DEFAULT_DISTANCES = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
DEFAULT_ROOM_DIM = [4.5, 3.0, 2.8]
DEFAULT_MIC_POSITION = [1.08, 1.5, 1.0]
DEFAULT_ABSORPTION_LABEL = "medium_absorption"
DEFAULT_ABSORPTION_VALUE = 0.35
FS = 96000

FIELDNAMES = [
    "experiment_id",
    "model_name",
    "external_backend_path",
    "room_dim",
    "geometry_policy",
    "target_distance_m",
    "absorption_label",
    "absorption_value",
    "source_position",
    "mic_position",
    "fs",
    "max_order",
    "ray_tracing",
    "air_absorption",
    "rir_peak_index",
    "rir_peak_value",
    "rir_peak_abs_value",
    "direct_delay_samples",
    "direct_delay_ms",
    "rt60_measured",
    "early_energy_50ms",
    "early_energy_100ms",
    "early_late_energy_ratio",
    "runtime_s",
    "method_note",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Experiment 4 PRA reference features.")
    parser.add_argument("--output-root", default="outputs/experiment_4_pra_reference")
    parser.add_argument(
        "--external-root",
        default=os.environ.get("AI_PYROOMACOUSTICS_ROOT", DEFAULT_EXTERNAL_ROOT),
        help="Path to ai-pyroomacoustics-main. Used for provenance and compatibility checks.",
    )
    parser.add_argument("--geometry-policy", default="formal_ur10_expanded_reference_room")
    parser.add_argument("--room-dim", nargs=3, type=float, default=DEFAULT_ROOM_DIM)
    parser.add_argument("--mic-position", nargs=3, type=float, default=DEFAULT_MIC_POSITION)
    parser.add_argument("--distances", nargs="+", type=float, default=DEFAULT_DISTANCES)
    parser.add_argument("--absorption-label", default=DEFAULT_ABSORPTION_LABEL)
    parser.add_argument("--absorption-value", type=float, default=DEFAULT_ABSORPTION_VALUE)
    parser.add_argument("--max-order", type=int, default=10)
    parser.add_argument("--fs", type=int, default=FS)
    parser.add_argument("--ray-tracing", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--air-absorption", action=argparse.BooleanOptionalAction, default=True)
    return parser.parse_args()


def early_energy(rir: np.ndarray, fs: int, window_ms: float) -> float:
    samples = max(1, int(fs * window_ms / 1000.0))
    return float(np.sum(np.square(rir[:samples])))


def early_late_energy_ratio(rir: np.ndarray, fs: int) -> float:
    early_end = int(0.05 * fs)
    late_end = int(0.20 * fs)
    early = float(np.sum(np.square(rir[:early_end])))
    late = float(np.sum(np.square(rir[early_end:late_end])))
    return early / late if late > 0.0 else float("inf")


def format_vec(values: list[float]) -> str:
    return "[" + ", ".join(f"{value:.9g}" for value in values) + "]"


def validate_external_backend(external_root: Path) -> Path:
    backend_path = external_root / "backend" / "server.py"
    if not backend_path.exists():
        raise SystemExit(f"External PyRoomAcoustics backend not found: {backend_path}")
    return backend_path


def main() -> None:
    args = parse_args()
    output_root = Path(args.output_root)
    output_root.mkdir(parents=True, exist_ok=True)
    backend_path = validate_external_backend(Path(args.external_root))

    try:
        import pyroomacoustics as pra
    except ImportError as exc:
        raise SystemExit(
            "pyroomacoustics is required. Use the project pyroom venv or install pyroomacoustics."
        ) from exc

    rows: list[dict[str, object]] = []
    mic_position = [float(v) for v in args.mic_position]
    room_dim = [float(v) for v in args.room_dim]
    room_dim_str = "x".join(f"{v:g}" for v in room_dim)

    for distance in args.distances:
        start = time.perf_counter()
        source_position = [mic_position[0] + float(distance), mic_position[1], mic_position[2]]
        if any(source_position[i] <= 0.0 or source_position[i] >= room_dim[i] for i in range(3)):
            raise SystemExit(
                f"Source position {source_position} is outside room {room_dim}; "
                "increase --room-dim or change --mic-position."
            )

        room = pra.ShoeBox(
            room_dim,
            fs=args.fs,
            materials=pra.Material(float(args.absorption_value)),
            max_order=args.max_order,
            ray_tracing=bool(args.ray_tracing),
            air_absorption=bool(args.air_absorption),
        )
        room.add_source(source_position)
        room.add_microphone_array(np.array(mic_position, dtype=float).reshape(3, 1))
        room.compute_rir()

        rir = np.asarray(room.rir[0][0], dtype=float)
        rt60_values = np.asarray(room.measure_rt60(), dtype=float)
        abs_values = np.abs(rir)
        peak_index = int(np.argmax(abs_values))
        direct_distance_m = float(np.linalg.norm(np.array(source_position) - np.array(mic_position)))
        c = float(getattr(room, "c", 343.0))
        direct_delay_samples = int(round((direct_distance_m / max(c, 1e-9)) * args.fs))
        direct_delay_ms = 1000.0 * direct_delay_samples / float(args.fs)

        rows.append(
            {
                "experiment_id": f"exp4_pra_distance_{distance:g}m",
                "model_name": "PyRoomAcoustics",
                "external_backend_path": str(backend_path),
                "room_dim": room_dim_str,
                "geometry_policy": args.geometry_policy,
                "target_distance_m": float(distance),
                "absorption_label": args.absorption_label,
                "absorption_value": float(args.absorption_value),
                "source_position": format_vec(source_position),
                "mic_position": format_vec(mic_position),
                "fs": int(args.fs),
                "max_order": int(args.max_order),
                "ray_tracing": bool(args.ray_tracing),
                "air_absorption": bool(args.air_absorption),
                "rir_peak_index": peak_index,
                "rir_peak_value": float(rir[peak_index]),
                "rir_peak_abs_value": float(abs_values[peak_index]),
                "direct_delay_samples": direct_delay_samples,
                "direct_delay_ms": direct_delay_ms,
                "rt60_measured": float(np.nanmean(rt60_values)),
                "early_energy_50ms": early_energy(rir, args.fs, 50.0),
                "early_energy_100ms": early_energy(rir, args.fs, 100.0),
                "early_late_energy_ratio": early_late_energy_ratio(rir, args.fs),
                "runtime_s": time.perf_counter() - start,
                "method_note": (
                    "Batch PRA reference uses direct PyRoomAcoustics calls while recording the "
                    "external ai-pyroomacoustics backend path for integration provenance; no UI, "
                    "GPT recommendation, or audio playback output is used as thesis evidence."
                ),
            }
        )

    csv_path = output_root / "pra_reference_features.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    report_path = output_root / "PRA_REFERENCE_REPORT.md"
    with report_path.open("w", encoding="utf-8") as f:
        f.write("# Experiment 4 PyRoomAcoustics Reference Report\n\n")
        f.write("## Material Passport\n\n")
        f.write("- Origin Skill: experiment-agent\n")
        f.write("- Origin Mode: run\n")
        f.write("- Verification Status: GENERATED\n")
        f.write("- Version Label: exp_result_v1\n\n")
        f.write("## Scope\n\n")
        f.write(
            "This batch provides an interpretable PyRoomAcoustics RIR/RT60 reference under "
            "a documented shared geometry. It is not ground truth for RTX Acoustic.\n\n"
        )
        f.write("## Outputs\n\n")
        f.write(f"- `{csv_path}`\n\n")
        f.write("## Configuration\n\n")
        f.write(f"- external backend path: `{backend_path}`\n")
        f.write(f"- geometry policy: `{args.geometry_policy}`\n")
        f.write(f"- room dim: `{room_dim_str}`\n")
        f.write(f"- mic position: `{format_vec(mic_position)}`\n")
        f.write(f"- absorption: `{args.absorption_label}` = `{args.absorption_value}`\n")
        f.write("- geometry note: the default 4.5 m x-dimension keeps the formal UR10 RTX receiver at x=1.08 m and the 3.0 m target inside the room; rerun with `--room-dim` and `--mic-position` for a strict 4.0 m proposal geometry.\n\n")
        f.write("## Rows\n\n")
        f.write("| Distance m | RIR abs peak | RIR peak index | Direct delay samples | RT60 | Early energy 50 ms |\n")
        f.write("|---:|---:|---:|---:|---:|---:|\n")
        for row in rows:
            f.write(
                f"| {float(row['target_distance_m']):g} | {float(row['rir_peak_abs_value']):.9g} | "
                f"{row['rir_peak_index']} | {row['direct_delay_samples']} | "
                f"{float(row['rt60_measured']):.9g} | {float(row['early_energy_50ms']):.9g} |\n"
            )

    print(f"Experiment 4 PRA reference complete: rows={len(rows)}")
    print(f"Wrote {csv_path}")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()
