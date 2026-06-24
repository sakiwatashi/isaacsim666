"""Build a CH201-oriented comparison layer from UR10 RTX Acoustic GMO outputs.

This script does not convert RTX Acoustic sample indices into physical time of
flight. It creates a task-level ToF proxy table from known scene geometry and
keeps GMO peak/energy values as simulation features for later feature-level
comparison with a real CH201 dataset.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


DEFAULT_DISTANCES = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
DEFAULT_RUN_IDS = [f"repeat_{i:03d}" for i in range(1, 6)]
DEFAULT_CH201_MIN_RANGE_M = 0.0
DEFAULT_CH201_MAX_RANGE_M = 5.0
DEFAULT_CH201_FOV_DEG = 45.0
DEFAULT_THRESHOLD_FRACTION = 0.10

FEATURE_FIELDS = [
    "sensor_model",
    "sensor_role",
    "comparison_level",
    "batch_id",
    "experiment_id",
    "run_id",
    "target_distance_m",
    "sim_proxy_distance_m",
    "sim_proxy_range_error_m",
    "sim_proxy_detection_expected",
    "target_on_axis",
    "ch201_min_range_m",
    "ch201_max_range_m",
    "ch201_fov_deg",
    "ur10_model",
    "joint_positions_rad",
    "flange_position_x_m",
    "flange_position_y_m",
    "flange_position_z_m",
    "sensor_mount_offset_x_m",
    "sensor_mount_offset_y_m",
    "sensor_mount_offset_z_m",
    "sensor_position_x_m",
    "sensor_position_y_m",
    "sensor_position_z_m",
    "sensor_forward_axis",
    "transmitter_id",
    "receiver_id",
    "channel_id",
    "signal_way_index",
    "num_samples",
    "num_elements",
    "num_sgws",
    "num_samples_per_sgw",
    "amp_min",
    "amp_max",
    "amp_mean",
    "amp_std",
    "abs_peak_index",
    "abs_peak_value",
    "first_threshold_index",
    "first_threshold_value",
    "threshold_fraction",
    "energy_total",
    "energy_first_50_samples",
    "energy_first_100_samples",
    "amplitude_sha256",
    "time_offset_ns",
    "sample_duration_ns",
    "physical_time_s_available",
    "method_note",
]

STATS_FIELDS = [
    "sensor_model",
    "target_distance_m",
    "signal_way_index",
    "feature",
    "run_count",
    "mean",
    "std",
    "cv",
    "min",
    "max",
]

REAL_TEMPLATE_FIELDS = [
    "sensor_model",
    "sensor_serial",
    "experiment_id",
    "run_id",
    "target_distance_m",
    "measured_distance_m",
    "range_error_m",
    "valid_echo",
    "signal_strength",
    "timestamp_sensor_ns",
    "timestamp_host_ns",
    "ur10_model",
    "joint_positions_rad",
    "tcp_position_x_m",
    "tcp_position_y_m",
    "tcp_position_z_m",
    "tcp_orientation",
    "sensor_mount_offset_x_m",
    "sensor_mount_offset_y_m",
    "sensor_mount_offset_z_m",
    "target_material",
    "target_on_axis",
    "notes",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create CH201 ToF baseline proxy outputs from UR10 GMO raw CSV files.")
    parser.add_argument("--ur10-root", default="outputs/ur10_ee_raw_gmo")
    parser.add_argument("--output-root", default="outputs/ch201_sim_proxy")
    parser.add_argument("--distances", nargs="+", type=float, default=DEFAULT_DISTANCES)
    parser.add_argument("--run-ids", nargs="+", default=DEFAULT_RUN_IDS)
    parser.add_argument("--threshold-fraction", type=float, default=DEFAULT_THRESHOLD_FRACTION)
    parser.add_argument("--ch201-min-range-m", type=float, default=DEFAULT_CH201_MIN_RANGE_M)
    parser.add_argument("--ch201-max-range-m", type=float, default=DEFAULT_CH201_MAX_RANGE_M)
    parser.add_argument("--ch201-fov-deg", type=float, default=DEFAULT_CH201_FOV_DEG)
    return parser.parse_args()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def distance_stem(distance: float, run_id: str) -> str:
    return f"exp4_ur10_ee_distance_{distance:g}m_{run_id}"


def expected_raw_paths(root: Path, distances: list[float], run_ids: list[str]) -> tuple[list[Path], list[str]]:
    raw_paths: list[Path] = []
    issues: list[str] = []
    for distance in distances:
        for run_id in run_ids:
            path = root / "raw" / f"{distance_stem(distance, run_id)}_raw.csv"
            if not path.exists():
                issues.append(f"missing raw csv: {path}")
                continue
            if path.stat().st_size == 0:
                issues.append(f"empty raw csv: {path}")
                continue
            raw_paths.append(path)
    return raw_paths, issues


def first_threshold(values: np.ndarray, fraction: float) -> tuple[int | str, float | str]:
    if values.size == 0:
        return "", ""
    abs_peak = float(np.max(np.abs(values)))
    if abs_peak == 0.0 or math.isnan(abs_peak):
        return "", ""
    matches = np.flatnonzero(np.abs(values) >= abs_peak * fraction)
    if matches.size == 0:
        return "", ""
    index = int(matches[0])
    return index, float(values[index])


def amplitude_checksum(values: np.ndarray) -> str:
    normalized = "\n".join(f"{value:.17g}" for value in values)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def feature_rows_from_raw(
    raw_paths: list[Path],
    threshold_fraction: float,
    ch201_min_range_m: float,
    ch201_max_range_m: float,
    ch201_fov_deg: float,
) -> tuple[list[dict[str, object]], list[str]]:
    required = {
        "batch_id",
        "experiment_id",
        "run_id",
        "target_distance_m",
        "ur10_model",
        "joint_positions_rad",
        "sensor_forward_axis",
        "transmitter_id",
        "receiver_id",
        "channel_id",
        "signal_way_index",
        "sample_index",
        "amplitude",
    }
    vector_columns = [
        "flange_position_x_m",
        "flange_position_y_m",
        "flange_position_z_m",
        "sensor_mount_offset_x_m",
        "sensor_mount_offset_y_m",
        "sensor_mount_offset_z_m",
        "sensor_position_x_m",
        "sensor_position_y_m",
        "sensor_position_z_m",
    ]
    features: list[dict[str, object]] = []
    issues: list[str] = []
    for raw_path in raw_paths:
        rows = read_csv(raw_path)
        if not rows:
            issues.append(f"raw csv has no rows: {raw_path}")
            continue
        missing = required - set(rows[0])
        if missing:
            issues.append(f"raw csv missing columns {sorted(missing)}: {raw_path}")
            continue
        grouped: dict[tuple[str, str, str, str], list[dict[str, str]]] = defaultdict(list)
        for row in rows:
            grouped[
                (
                    row["experiment_id"],
                    row["run_id"],
                    row["target_distance_m"],
                    row["signal_way_index"],
                )
            ].append(row)
        for (_experiment_id, _run_id, _distance, _signal_way_index), group_rows in sorted(grouped.items()):
            group_rows.sort(key=lambda row: int(row["sample_index"]))
            first = group_rows[0]
            amplitudes = np.array([float(row["amplitude"]) for row in group_rows], dtype=float)
            target_distance_m = float(first["target_distance_m"])
            abs_peak_index = int(np.argmax(np.abs(amplitudes)))
            threshold_index, threshold_value = first_threshold(amplitudes, threshold_fraction)
            within_range = ch201_min_range_m <= target_distance_m <= ch201_max_range_m
            row: dict[str, object] = {
                "sensor_model": "TDK InvenSense EV_MOD_CH201-00-01 / CH201",
                "sensor_role": "real ToF ultrasonic baseline candidate",
                "comparison_level": "task_and_feature_level_not_waveform_ground_truth",
                "batch_id": first["batch_id"],
                "experiment_id": first["experiment_id"],
                "run_id": first["run_id"],
                "target_distance_m": target_distance_m,
                "sim_proxy_distance_m": target_distance_m,
                "sim_proxy_range_error_m": 0.0,
                "sim_proxy_detection_expected": bool(within_range and amplitudes.size > 0 and np.max(np.abs(amplitudes)) > 0.0),
                "target_on_axis": True,
                "ch201_min_range_m": ch201_min_range_m,
                "ch201_max_range_m": ch201_max_range_m,
                "ch201_fov_deg": ch201_fov_deg,
                "ur10_model": first["ur10_model"],
                "joint_positions_rad": first["joint_positions_rad"],
                "sensor_forward_axis": first["sensor_forward_axis"],
                "transmitter_id": float(first["transmitter_id"]),
                "receiver_id": float(first["receiver_id"]),
                "channel_id": float(first["channel_id"]),
                "signal_way_index": int(first["signal_way_index"]),
                "num_samples": int(amplitudes.size),
                "num_elements": int(float(first.get("num_elements", 0))),
                "num_sgws": int(float(first.get("num_sgws", 0))),
                "num_samples_per_sgw": int(float(first.get("num_samples_per_sgw", 0))),
                "amp_min": float(np.min(amplitudes)),
                "amp_max": float(np.max(amplitudes)),
                "amp_mean": float(np.mean(amplitudes)),
                "amp_std": float(np.std(amplitudes)),
                "abs_peak_index": abs_peak_index,
                "abs_peak_value": float(amplitudes[abs_peak_index]),
                "first_threshold_index": threshold_index,
                "first_threshold_value": threshold_value,
                "threshold_fraction": threshold_fraction,
                "energy_total": float(np.sum(np.square(amplitudes))),
                "energy_first_50_samples": float(np.sum(np.square(amplitudes[:50]))),
                "energy_first_100_samples": float(np.sum(np.square(amplitudes[:100]))),
                "amplitude_sha256": amplitude_checksum(amplitudes),
                "time_offset_ns": first.get("time_offset_ns", ""),
                "sample_duration_ns": first.get("sample_duration_ns", ""),
                "physical_time_s_available": bool(first.get("physical_time_s", "")),
                "method_note": (
                    "sim_proxy_distance_m is the known scene distance, not a distance inferred from GMO peak_index; "
                    "GMO sample indices remain array indices because sample duration is unavailable/unverified."
                ),
            }
            for column in vector_columns:
                row[column] = first.get(column, "")
            features.append(row)
    return features, issues


def aggregate_stats(features: list[dict[str, object]]) -> list[dict[str, object]]:
    metrics = [
        "sim_proxy_distance_m",
        "sim_proxy_range_error_m",
        "abs_peak_value",
        "amp_mean",
        "amp_std",
        "first_threshold_index",
        "energy_total",
    ]
    grouped: dict[tuple[float, int], list[dict[str, object]]] = defaultdict(list)
    for row in features:
        grouped[(float(row["target_distance_m"]), int(row["signal_way_index"]))].append(row)
    stats: list[dict[str, object]] = []
    for (distance, signal_way_index), rows in sorted(grouped.items()):
        for metric in metrics:
            values = [float(row[metric]) for row in rows if row[metric] != ""]
            if not values:
                continue
            arr = np.array(values, dtype=float)
            mean = float(np.mean(arr))
            std = float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0
            cv = float(std / abs(mean)) if mean != 0.0 else 0.0
            stats.append(
                {
                    "sensor_model": "TDK InvenSense EV_MOD_CH201-00-01 / CH201",
                    "target_distance_m": distance,
                    "signal_way_index": signal_way_index,
                    "feature": metric,
                    "run_count": int(arr.size),
                    "mean": mean,
                    "std": std,
                    "cv": cv,
                    "min": float(np.min(arr)),
                    "max": float(np.max(arr)),
                }
            )
    return stats


def write_real_template(output_root: Path) -> None:
    template_path = output_root / "schemas" / "ch201_real_measurement_template.csv"
    example = {
        "sensor_model": "TDK InvenSense EV_MOD_CH201-00-01 / CH201",
        "sensor_serial": "",
        "experiment_id": "real_ur10_ch201_distance_1m",
        "run_id": "repeat_001",
        "target_distance_m": 1.0,
        "measured_distance_m": "",
        "range_error_m": "",
        "valid_echo": "",
        "signal_strength": "",
        "timestamp_sensor_ns": "",
        "timestamp_host_ns": "",
        "ur10_model": "UR10",
        "joint_positions_rad": "",
        "tcp_position_x_m": "",
        "tcp_position_y_m": "",
        "tcp_position_z_m": "",
        "tcp_orientation": "",
        "sensor_mount_offset_x_m": "",
        "sensor_mount_offset_y_m": "",
        "sensor_mount_offset_z_m": "",
        "target_material": "flat_rigid_board",
        "target_on_axis": True,
        "notes": "Fill from real CH201 logger; distance output is a ToF baseline, not raw waveform ground truth.",
    }
    write_csv(template_path, REAL_TEMPLATE_FIELDS, [example])


def make_plots(output_root: Path, stats: list[dict[str, object]]) -> None:
    fig_dir = output_root / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    if not stats:
        return
    for metric, ylabel, filename in [
        ("abs_peak_value", "RTX acoustic abs peak value", "sim_abs_peak_by_distance.png"),
        ("energy_total", "RTX acoustic signal energy", "sim_energy_by_distance.png"),
        ("first_threshold_index", "First threshold sample index", "sim_first_threshold_index_by_distance.png"),
    ]:
        rows_for_metric = [row for row in stats if row["feature"] == metric]
        if not rows_for_metric:
            continue
        plt.figure()
        plotted = False
        for signal_way_index in sorted({int(row["signal_way_index"]) for row in rows_for_metric}):
            rows = sorted(
                [row for row in rows_for_metric if int(row["signal_way_index"]) == signal_way_index],
                key=lambda row: float(row["target_distance_m"]),
            )
            if not rows:
                continue
            plt.errorbar(
                [float(row["target_distance_m"]) for row in rows],
                [float(row["mean"]) for row in rows],
                yerr=[float(row["std"]) for row in rows],
                marker="o",
                capsize=3,
                label=f"signal_way {signal_way_index}",
            )
            plotted = True
        if not plotted:
            plt.close()
            continue
        plt.xlabel("Target distance (m)")
        plt.ylabel(ylabel)
        plt.legend()
        plt.tight_layout()
        plt.savefig(fig_dir / filename, dpi=160)
        plt.close()


def write_report(output_root: Path, features: list[dict[str, object]], stats: list[dict[str, object]], issues: list[str]) -> None:
    validation_dir = output_root / "validation"
    validation_dir.mkdir(parents=True, exist_ok=True)
    with (validation_dir / "validation_report.txt").open("w", encoding="utf-8") as f:
        f.write("CH201 simulation proxy validation\n")
        f.write(f"issues={len(issues)}\n")
        for issue in issues:
            f.write(f"- {issue}\n")
        f.write(f"feature_rows={len(features)}\n")
        f.write(f"stats_rows={len(stats)}\n")

    report_path = output_root / "CH201_SIM_PROXY_REPORT.md"
    with report_path.open("w", encoding="utf-8") as f:
        f.write("# CH201 Simulation Proxy Report\n\n")
        f.write("## Scope\n\n")
        f.write("This report maps the existing UR10 end-effector RTX Acoustic outputs to a CH201-oriented comparison layer. ")
        f.write("The CH201 is treated as a real ToF ultrasonic baseline candidate. ")
        f.write("It is not treated as raw waveform ground truth for RTX Acoustic GenericModelOutput.\n\n")
        f.write("## Validation\n\n")
        f.write(f"- Validation issues: {len(issues)}\n")
        f.write(f"- Feature rows: {len(features)}\n")
        f.write(f"- Statistics rows: {len(stats)}\n\n")
        f.write("## Method Boundary\n\n")
        f.write("- `sim_proxy_distance_m` is copied from the known scene geometry.\n")
        f.write("- `sim_proxy_distance_m` is not inferred from `peak_index`, `abs_peak_index`, or `first_threshold_index`.\n")
        f.write("- GMO peak and energy values are retained as simulation features only.\n")
        f.write("- Real CH201 measurements should be compared at task/repeatability level first: distance error, valid echo rate, and run-to-run variation.\n")
        f.write("- No waveform-level equivalence claim is supported by this proxy output.\n\n")
        f.write("## Repeatability Summary\n\n")
        f.write("| Distance m | Signal way | Feature | Runs | Mean | Std | CV |\n")
        f.write("|---:|---:|---|---:|---:|---:|---:|\n")
        summary_rows = [
            row
            for row in stats
            if row["feature"] in {"abs_peak_value", "energy_total", "first_threshold_index"}
        ]
        for row in sorted(summary_rows, key=lambda row: (float(row["target_distance_m"]), int(row["signal_way_index"]), str(row["feature"]))):
            f.write(
                f"| {float(row['target_distance_m']):g} | {int(row['signal_way_index'])} | "
                f"{row['feature']} | {row['run_count']} | {float(row['mean']):.9g} | "
                f"{float(row['std']):.9g} | {float(row['cv']):.9g} |\n"
            )
        f.write("\n")
        f.write("## Signal-Way Features\n\n")
        f.write("| Distance m | Signal way | Run | Sim proxy distance m | Abs peak | First threshold index | Energy |\n")
        f.write("|---:|---:|---|---:|---:|---:|---:|\n")
        rows = sorted(
            features,
            key=lambda row: (float(row["target_distance_m"]), int(row["signal_way_index"]), str(row["run_id"])),
        )
        for row in rows:
            f.write(
                f"| {float(row['target_distance_m']):g} | {int(row['signal_way_index'])} | {row['run_id']} | "
                f"{float(row['sim_proxy_distance_m']):g} | {float(row['abs_peak_value']):.9g} | "
                f"{row['first_threshold_index']} | {float(row['energy_total']):.9g} |\n"
            )


def main() -> None:
    args = parse_args()
    ur10_root = Path(args.ur10_root)
    output_root = Path(args.output_root)
    raw_paths, issues = expected_raw_paths(ur10_root, args.distances, args.run_ids)
    features, feature_issues = feature_rows_from_raw(
        raw_paths,
        args.threshold_fraction,
        args.ch201_min_range_m,
        args.ch201_max_range_m,
        args.ch201_fov_deg,
    )
    issues.extend(feature_issues)
    stats = aggregate_stats(features)
    write_csv(output_root / "features" / "ch201_sim_proxy_features.csv", FEATURE_FIELDS, features)
    write_csv(output_root / "ch201_sim_proxy_summary.csv", STATS_FIELDS, stats)
    write_real_template(output_root)
    make_plots(output_root, stats)
    write_report(output_root, features, stats, issues)
    if issues:
        raise SystemExit(f"Validation completed with {len(issues)} issue(s). See {output_root / 'validation' / 'validation_report.txt'}")
    print(f"Wrote {output_root / 'features' / 'ch201_sim_proxy_features.csv'}")
    print(f"Wrote {output_root / 'ch201_sim_proxy_summary.csv'}")
    print(f"Wrote {output_root / 'schemas' / 'ch201_real_measurement_template.csv'}")
    print(f"Wrote {output_root / 'CH201_SIM_PROXY_REPORT.md'}")


if __name__ == "__main__":
    main()
