"""Experiment 3: PyRoomAcoustics absorption sensitivity.

This first-stage material experiment keeps geometry fixed and uses
PyRoomAcoustics absorption coefficients as an interpretable proxy for
low/medium/high absorption behavior.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np


ROOM_DIM = [4.0, 3.0, 2.8]
SENSOR_POSITION = [1.0, 1.5, 1.0]
SOURCE_POSITION = [3.0, 1.5, 1.0]
FS = 96000
ABSORPTION_CASES = [
    ("low_absorption", 0.10),
    ("medium_absorption", 0.35),
    ("high_absorption", 0.70),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="PyRoomAcoustics absorption sensitivity.")
    parser.add_argument(
        "--output-root",
        default="outputs/experiment_3_absorption_sensitivity",
        help="Output directory for CSV results.",
    )
    parser.add_argument("--max-order", type=int, default=10)
    return parser.parse_args()


def energy_ratio(rir: np.ndarray, fs: int) -> float:
    early = np.sum(np.square(rir[: int(0.05 * fs)]))
    late = np.sum(np.square(rir[int(0.05 * fs) : int(0.20 * fs)]))
    return float(early / late) if late > 0 else float("inf")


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
    for label, absorption in ABSORPTION_CASES:
        room = pra.ShoeBox(
            ROOM_DIM,
            fs=FS,
            materials=pra.Material(absorption),
            max_order=args.max_order,
            air_absorption=True,
            ray_tracing=True,
        )
        room.add_source(SOURCE_POSITION)
        room.add_microphone_array(np.array(SENSOR_POSITION, dtype=float).reshape(3, 1))
        room.compute_rir()

        rir = np.asarray(room.rir[0][0], dtype=float)
        rt60_values = np.asarray(room.measure_rt60(), dtype=float)
        rows.append(
            {
                "experiment_id": f"exp3_{label}",
                "absorption_label": label,
                "absorption_coefficient": absorption,
                "rt60_measured": float(np.nanmean(rt60_values)),
                "rir_peak_index": int(np.argmax(np.abs(rir))),
                "rir_peak_value": float(rir[int(np.argmax(np.abs(rir)))]),
                "early_energy_50ms": float(np.sum(np.square(rir[: int(0.05 * FS)]))),
                "early_energy_100ms": float(np.sum(np.square(rir[: int(0.10 * FS)]))),
                "early_late_energy_ratio": energy_ratio(rir, FS),
            }
        )

    csv_path = output_root / "experiment_3_absorption_sensitivity_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "experiment_id",
            "absorption_label",
            "absorption_coefficient",
            "rt60_measured",
            "rir_peak_index",
            "rir_peak_value",
            "early_energy_50ms",
            "early_energy_100ms",
            "early_late_energy_ratio",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Experiment 3 complete: rows={len(rows)}")
    print(f"Wrote {csv_path}")


if __name__ == "__main__":
    main()
