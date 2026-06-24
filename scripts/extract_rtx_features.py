"""Extract reproducible RTX Acoustic features from raw GMO CSV files."""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


FEATURE_FIELDNAMES = [
    "experiment_id",
    "run_id",
    "scene_name",
    "target_distance_m",
    "tx_id",
    "rx_id",
    "channel_id",
    "num_samples",
    "amp_min",
    "amp_max",
    "amp_mean",
    "amp_std",
    "peak_index",
    "peak_value",
    "abs_peak_index",
    "abs_peak_value",
    "first_threshold_index",
    "first_threshold_value",
    "threshold_fraction",
    "energy_total",
    "energy_first_50_samples",
    "energy_first_100_samples",
    "energy_first_200_samples",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract RTX features from raw GMO CSV files.")
    parser.add_argument("raw_csv", nargs="+", help="Raw GMO CSV files from experiment_1_raw_gmo_capture.py.")
    parser.add_argument(
        "--output-csv",
        default="outputs/experiment_1_raw_gmo/rtx_features.csv",
        help="Output feature CSV path.",
    )
    parser.add_argument(
        "--threshold-fraction",
        type=float,
        default=0.10,
        help="Fraction of abs peak used for first-threshold index.",
    )
    return parser.parse_args()


def read_rows(paths: list[str]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for path in paths:
        with Path(path).open("r", newline="", encoding="utf-8") as f:
            rows.extend(csv.DictReader(f))
    return rows


def energy(values: np.ndarray, count: int | None = None) -> float:
    window = values if count is None else values[:count]
    return float(np.sum(np.square(window)))


def first_threshold(values: np.ndarray, threshold_fraction: float) -> tuple[int | None, float | None]:
    if values.size == 0:
        return None, None
    abs_values = np.abs(values)
    abs_peak = float(np.max(abs_values))
    if abs_peak == 0.0 or math.isnan(abs_peak):
        return None, None
    threshold = abs_peak * threshold_fraction
    indices = np.flatnonzero(abs_values >= threshold)
    if indices.size == 0:
        return None, None
    index = int(indices[0])
    return index, float(values[index])


def extract_features(rows: list[dict[str, str]], threshold_fraction: float) -> list[dict[str, float | int | str]]:
    grouped: dict[tuple[str, str, str, str, str, str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        key = (
            row["experiment_id"],
            row["run_id"],
            row["scene_name"],
            row["target_distance_m"],
            row["tx_id"],
            row["rx_id"],
            row["channel_id"],
        )
        grouped[key].append(row)

    feature_rows: list[dict[str, float | int | str]] = []
    for key, group_rows in sorted(grouped.items(), key=lambda item: item[0]):
        group_rows.sort(key=lambda row: int(row["sample_index"]))
        amplitudes = np.array([float(row["amplitude"]) for row in group_rows], dtype=float)
        peak_index = int(np.argmax(amplitudes))
        abs_peak_index = int(np.argmax(np.abs(amplitudes)))
        threshold_index, threshold_value = first_threshold(amplitudes, threshold_fraction)
        experiment_id, run_id, scene_name, distance, tx_id, rx_id, channel_id = key
        feature_rows.append(
            {
                "experiment_id": experiment_id,
                "run_id": run_id,
                "scene_name": scene_name,
                "target_distance_m": float(distance),
                "tx_id": float(tx_id),
                "rx_id": float(rx_id),
                "channel_id": float(channel_id),
                "num_samples": int(amplitudes.size),
                "amp_min": float(np.min(amplitudes)),
                "amp_max": float(np.max(amplitudes)),
                "amp_mean": float(np.mean(amplitudes)),
                "amp_std": float(np.std(amplitudes)),
                "peak_index": peak_index,
                "peak_value": float(amplitudes[peak_index]),
                "abs_peak_index": abs_peak_index,
                "abs_peak_value": float(amplitudes[abs_peak_index]),
                "first_threshold_index": "" if threshold_index is None else threshold_index,
                "first_threshold_value": "" if threshold_value is None else threshold_value,
                "threshold_fraction": threshold_fraction,
                "energy_total": energy(amplitudes),
                "energy_first_50_samples": energy(amplitudes, 50),
                "energy_first_100_samples": energy(amplitudes, 100),
                "energy_first_200_samples": energy(amplitudes, 200),
            }
        )
    return feature_rows


def write_csv(path: Path, rows: list[dict[str, float | int | str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FEATURE_FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    args = parse_args()
    if not 0.0 < args.threshold_fraction <= 1.0:
        raise SystemExit("--threshold-fraction must be in the range (0, 1].")
    rows = read_rows(args.raw_csv)
    if not rows:
        raise SystemExit("No raw GMO rows found.")
    feature_rows = extract_features(rows, args.threshold_fraction)
    if not feature_rows:
        raise SystemExit("No feature rows generated.")
    output_csv = Path(args.output_csv)
    write_csv(output_csv, feature_rows)
    print(f"Wrote {output_csv}")
    print(f"Feature rows: {len(feature_rows)}")


if __name__ == "__main__":
    main()
