"""Experiment 2: PyRoomAcoustics shoebox baseline.

This script mirrors the geometry sweep used by the RTX Acoustic experiment with
an interpretable PyRoomAcoustics room model. It does not attempt waveform-level
validation; it extracts shared trend features for comparison.
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

import numpy as np


ROOM_DIM = [4.0, 3.0, 2.8]
SENSOR_POSITION = [1.0, 1.5, 1.0]
FS = 96000


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="PyRoomAcoustics baseline for Experiment 2.")
    parser.add_argument(
        "--output-root",
        default="outputs/experiment_2_pyroom_baseline",
        help="Output directory for CSV and optional arrays.",
    )
    parser.add_argument("--distances", nargs="+", type=float, default=[1.0, 2.0, 3.0])
    parser.add_argument("--rt60-target", type=float, default=0.5)
    return parser.parse_args()


def early_energy(rir: np.ndarray, fs: int, window_ms: float) -> float:
    samples = max(1, int(fs * window_ms / 1000.0))
    return float(np.sum(np.square(rir[:samples])))


def main() -> None:
    args = parse_args()
    output_root = Path(args.output_root)
    output_root.mkdir(parents=True, exist_ok=True)

    try:
        import pyroomacoustics as pra
    except ImportError as exc:
        raise SystemExit(
            "pyroomacoustics is required. Install with: python -m pip install pyroomacoustics"
        ) from exc

    rows = []
    start = time.perf_counter()
    absorption, max_order = pra.inverse_sabine(args.rt60_target, ROOM_DIM)

    for distance in args.distances:
        source_position = [SENSOR_POSITION[0] + distance, SENSOR_POSITION[1], SENSOR_POSITION[2]]
        mic_position = SENSOR_POSITION
        room = pra.ShoeBox(
            ROOM_DIM,
            fs=FS,
            materials=pra.Material(absorption),
            max_order=max_order,
            air_absorption=True,
            ray_tracing=True,
        )
        room.add_source(source_position)
        room.add_microphone_array(np.array(mic_position, dtype=float).reshape(3, 1))
        room.compute_rir()

        rir = np.asarray(room.rir[0][0], dtype=float)
        rt60_values = np.asarray(room.measure_rt60(), dtype=float)
        peak_index = int(np.argmax(np.abs(rir)))
        rows.append(
            {
                "experiment_id": f"exp2_distance_{distance:g}m",
                "room_dim": "4.0x3.0x2.8",
                "source_position": repr(source_position),
                "mic_position": repr(mic_position),
                "target_distance_m": distance,
                "rt60_target": args.rt60_target,
                "rt60_measured": float(np.nanmean(rt60_values)),
                "rir_peak_index": peak_index,
                "rir_peak_value": float(rir[peak_index]),
                "early_energy_50ms": early_energy(rir, FS, 50.0),
                "early_energy_100ms": early_energy(rir, FS, 100.0),
            }
        )

    csv_path = output_root / "experiment_2_pyroom_baseline_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "experiment_id",
            "room_dim",
            "source_position",
            "mic_position",
            "target_distance_m",
            "rt60_target",
            "rt60_measured",
            "rir_peak_index",
            "rir_peak_value",
            "early_energy_50ms",
            "early_energy_100ms",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Experiment 2 complete: rows={len(rows)}, elapsed_s={time.perf_counter() - start:.3f}")
    print(f"Wrote {csv_path}")


if __name__ == "__main__":
    main()
