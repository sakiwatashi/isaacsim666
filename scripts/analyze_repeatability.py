"""Validate and summarize RTX Acoustic repeatability raw GMO outputs."""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


DISTANCES = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
RUN_IDS = [f"repeat_{i:03d}" for i in range(1, 6)]
THRESHOLD_FRACTION = 0.10

FEATURE_FIELDS = [
    "batch_id",
    "experiment_id",
    "run_id",
    "target_distance_m",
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
    "peak_index",
    "peak_value",
    "abs_peak_index",
    "abs_peak_value",
    "first_valid_index",
    "first_threshold_index",
    "first_threshold_value",
    "threshold_fraction",
    "energy_total",
    "energy_first_50_samples",
    "energy_first_100_samples",
    "energy_first_200_samples",
    "amplitude_sha256",
    "time_offset_ns",
    "sample_duration_ns",
    "physical_time_s_available",
    "gmo_schema_valid",
    "gmo_magic_valid",
    "metadata_note",
]

STATS_FIELDS = [
    "target_distance_m",
    "transmitter_id",
    "receiver_id",
    "channel_id",
    "signal_way_index",
    "feature",
    "run_count",
    "mean",
    "std",
    "cv",
    "min",
    "max",
    "deterministic",
    "unique_checksums",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze RTX repeatability raw GMO outputs.")
    parser.add_argument("--root", default="outputs/repeatability_raw_gmo")
    parser.add_argument("--batch-id", default="repeatability_v1")
    parser.add_argument("--distances", nargs="+", type=float, default=DISTANCES)
    parser.add_argument("--run-ids", nargs="+", default=RUN_IDS)
    parser.add_argument("--threshold-fraction", type=float, default=THRESHOLD_FRACTION)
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


def distance_label(distance: float) -> str:
    return f"{distance:g}"


def expected_stem(distance: float, run_id: str) -> str:
    return f"exp1_distance_{distance:g}m_{run_id}"


def float_or_nan(value: str) -> float:
    try:
        return float(value)
    except Exception:
        return float("nan")


def first_threshold(values: np.ndarray, fraction: float) -> tuple[int | str, float | str]:
    if values.size == 0:
        return "", ""
    abs_peak = float(np.max(np.abs(values)))
    if abs_peak == 0.0 or math.isnan(abs_peak):
        return "", ""
    indices = np.flatnonzero(np.abs(values) >= abs_peak * fraction)
    if indices.size == 0:
        return "", ""
    index = int(indices[0])
    return index, float(values[index])


def amplitude_checksum(values: np.ndarray) -> str:
    normalized = "\n".join(f"{value:.17g}" for value in values)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def validate_expected_files(root: Path, distances: list[float], run_ids: list[str]) -> tuple[list[str], list[Path]]:
    issues: list[str] = []
    raw_paths: list[Path] = []
    for distance in distances:
        for run_id in run_ids:
            stem = expected_stem(distance, run_id)
            raw = root / "raw" / f"{stem}_raw.csv"
            summary = root / "summary" / f"{stem}_summary.csv"
            if not raw.exists():
                issues.append(f"missing raw: {raw}")
            elif raw.stat().st_size == 0:
                issues.append(f"empty raw: {raw}")
            else:
                raw_paths.append(raw)
            if not summary.exists():
                issues.append(f"missing summary: {summary}")
            elif summary.stat().st_size == 0:
                issues.append(f"empty summary: {summary}")
    return issues, raw_paths


def extract_features(raw_paths: list[Path], threshold_fraction: float) -> tuple[list[dict[str, object]], list[str]]:
    features: list[dict[str, object]] = []
    issues: list[str] = []
    required = {
        "batch_id",
        "experiment_id",
        "run_id",
        "target_distance_m",
        "transmitter_id",
        "receiver_id",
        "channel_id",
        "signal_way_index",
        "sample_index",
        "amplitude",
    }
    for path in raw_paths:
        rows = read_csv(path)
        if not rows:
            issues.append(f"raw has no data rows: {path}")
            continue
        missing = required - set(rows[0])
        if missing:
            issues.append(f"raw missing columns {sorted(missing)}: {path}")
            continue
        grouped: dict[tuple[str, str, str, str, str, str, str, str], list[dict[str, str]]] = defaultdict(list)
        for row in rows:
            grouped[
                (
                    row["batch_id"],
                    row["experiment_id"],
                    row["run_id"],
                    row["target_distance_m"],
                    row["transmitter_id"],
                    row["receiver_id"],
                    row["channel_id"],
                    row["signal_way_index"],
                )
            ].append(row)
        for key, group_rows in grouped.items():
            group_rows.sort(key=lambda row: int(row["sample_index"]))
            amplitudes = np.array([float(row["amplitude"]) for row in group_rows], dtype=float)
            first = group_rows[0]
            peak_index = int(np.argmax(amplitudes))
            abs_peak_index = int(np.argmax(np.abs(amplitudes)))
            threshold_index, threshold_value = first_threshold(amplitudes, threshold_fraction)
            batch_id, experiment_id, run_id, distance, tx_id, rx_id, channel_id, signal_way_index = key
            features.append(
                {
                    "batch_id": batch_id,
                    "experiment_id": experiment_id,
                    "run_id": run_id,
                    "target_distance_m": float(distance),
                    "transmitter_id": float(tx_id),
                    "receiver_id": float(rx_id),
                    "channel_id": float(channel_id),
                    "signal_way_index": int(signal_way_index),
                    "num_samples": int(amplitudes.size),
                    "num_elements": int(float_or_nan(first.get("num_elements", ""))),
                    "num_sgws": int(float_or_nan(first.get("num_sgws", ""))),
                    "num_samples_per_sgw": int(float_or_nan(first.get("num_samples_per_sgw", ""))),
                    "amp_min": float(np.min(amplitudes)),
                    "amp_max": float(np.max(amplitudes)),
                    "amp_mean": float(np.mean(amplitudes)),
                    "amp_std": float(np.std(amplitudes)),
                    "peak_index": peak_index,
                    "peak_value": float(amplitudes[peak_index]),
                    "abs_peak_index": abs_peak_index,
                    "abs_peak_value": float(amplitudes[abs_peak_index]),
                    "first_valid_index": 0,
                    "first_threshold_index": threshold_index,
                    "first_threshold_value": threshold_value,
                    "threshold_fraction": threshold_fraction,
                    "energy_total": float(np.sum(np.square(amplitudes))),
                    "energy_first_50_samples": float(np.sum(np.square(amplitudes[:50]))),
                    "energy_first_100_samples": float(np.sum(np.square(amplitudes[:100]))),
                    "energy_first_200_samples": float(np.sum(np.square(amplitudes[:200]))),
                    "amplitude_sha256": amplitude_checksum(amplitudes),
                    "time_offset_ns": first.get("time_offset_ns", ""),
                    "sample_duration_ns": first.get("sample_duration_ns", ""),
                    "physical_time_s_available": bool(first.get("physical_time_s", "")),
                    "gmo_schema_valid": first.get("gmo_schema_valid", ""),
                    "gmo_magic_valid": first.get("gmo_magic_valid", ""),
                    "metadata_note": first.get("metadata_note", ""),
                }
            )
    return features, issues


def aggregate_stats(features: list[dict[str, object]]) -> list[dict[str, object]]:
    metrics = [
        "num_samples",
        "num_elements",
        "peak_value",
        "amp_mean",
        "amp_std",
        "first_threshold_index",
        "energy_total",
        "energy_first_100_samples",
    ]
    grouped: dict[tuple[float, float, float, float, int], list[dict[str, object]]] = defaultdict(list)
    for row in features:
        grouped[
            (
                float(row["target_distance_m"]),
                float(row["transmitter_id"]),
                float(row["receiver_id"]),
                float(row["channel_id"]),
                int(row["signal_way_index"]),
            )
        ].append(row)
    stats: list[dict[str, object]] = []
    for key, rows in sorted(grouped.items()):
        distance, tx_id, rx_id, channel_id, signal_way_index = key
        checksums = {str(row["amplitude_sha256"]) for row in rows}
        for metric in metrics:
            values = np.array([float(row[metric]) for row in rows if row[metric] != ""], dtype=float)
            if values.size == 0:
                continue
            mean = float(np.mean(values))
            std = float(np.std(values, ddof=1)) if values.size > 1 else 0.0
            cv = float(std / abs(mean)) if mean != 0.0 else 0.0
            deterministic = bool(values.size > 0 and np.all(values == values[0]) and len(checksums) == 1)
            stats.append(
                {
                    "target_distance_m": distance,
                    "transmitter_id": tx_id,
                    "receiver_id": rx_id,
                    "channel_id": channel_id,
                    "signal_way_index": signal_way_index,
                    "feature": metric,
                    "run_count": int(values.size),
                    "mean": mean,
                    "std": std,
                    "cv": cv,
                    "min": float(np.min(values)),
                    "max": float(np.max(values)),
                    "deterministic": deterministic,
                    "unique_checksums": len(checksums),
                }
            )
    return stats


def make_plots(root: Path, features: list[dict[str, object]], stats: list[dict[str, object]]) -> None:
    fig_dir = root / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    if features:
        for metric, ylabel, filename in [
            ("peak_value", "Peak amplitude", "peak_amplitude_by_distance.png"),
            ("amp_mean", "Amplitude mean", "amp_mean_by_distance.png"),
            ("first_threshold_index", "First threshold sample index", "first_threshold_index_by_distance.png"),
        ]:
            plt.figure()
            plotted = False
            grouped: dict[tuple[float, float, float, int], list[dict[str, object]]] = defaultdict(list)
            for row in features:
                grouped[
                    (
                        float(row["transmitter_id"]),
                        float(row["receiver_id"]),
                        float(row["channel_id"]),
                        int(row["signal_way_index"]),
                    )
                ].append(row)
            for key, rows_for_way in sorted(grouped.items()):
                tx_id, rx_id, channel_id, signal_way_index = key
                rows = sorted(
                    [row for row in rows_for_way if row[metric] != ""],
                    key=lambda row: (float(row["target_distance_m"]), str(row["run_id"])),
                )
                if not rows:
                    continue
                plt.scatter(
                    [float(row["target_distance_m"]) for row in rows],
                    [float(row[metric]) for row in rows],
                    label=f"tx{tx_id:g}/rx{rx_id:g}/ch{channel_id:g}/sw{signal_way_index}",
                    alpha=0.85,
                )
                plotted = True
            if not plotted:
                plt.close()
                continue
            plt.xlabel("Target distance (m)")
            plt.ylabel(ylabel)
            plt.legend(fontsize="small")
            plt.tight_layout()
            plt.savefig(fig_dir / filename, dpi=160)
            plt.close()

    cv_rows = [
        row
        for row in stats
        if row["feature"] in {"peak_value", "amp_mean", "first_threshold_index"}
    ]
    if cv_rows:
        plt.figure()
        for key in sorted(
            {
                (
                    row["feature"],
                    float(row["transmitter_id"]),
                    float(row["receiver_id"]),
                    float(row["channel_id"]),
                    int(row["signal_way_index"]),
                )
                for row in cv_rows
            }
        ):
            feature, tx_id, rx_id, channel_id, signal_way_index = key
            rows = sorted(
                [
                    row
                    for row in cv_rows
                    if row["feature"] == feature
                    and float(row["transmitter_id"]) == tx_id
                    and float(row["receiver_id"]) == rx_id
                    and float(row["channel_id"]) == channel_id
                    and int(row["signal_way_index"]) == signal_way_index
                ],
                key=lambda row: float(row["target_distance_m"]),
            )
            plt.plot(
                [float(row["target_distance_m"]) for row in rows],
                [float(row["cv"]) for row in rows],
                marker="o",
                label=f"{feature} tx{tx_id:g}/rx{rx_id:g}/ch{channel_id:g}/sw{signal_way_index}",
            )
        plt.xlabel("Target distance (m)")
        plt.ylabel("Coefficient of variation")
        plt.legend(fontsize="x-small")
        plt.tight_layout()
        plt.savefig(fig_dir / "cv_by_feature_distance.png", dpi=160)
        plt.close()


def write_reports(root: Path, issues: list[str], features: list[dict[str, object]], stats: list[dict[str, object]]) -> None:
    validation_dir = root / "validation"
    validation_dir.mkdir(parents=True, exist_ok=True)
    with (validation_dir / "validation_report.txt").open("w", encoding="utf-8") as f:
        f.write("RTX Acoustic repeatability validation\n")
        f.write(f"issues={len(issues)}\n")
        for issue in issues:
            f.write(f"- {issue}\n")
        f.write(f"feature_rows={len(features)}\n")
        f.write(f"stats_rows={len(stats)}\n")

    report_stats = [
        row
        for row in stats
        if row["feature"] in {"peak_value", "amp_mean", "first_threshold_index"}
    ]
    with Path("REPEATABILITY_REPORT.md").open("w", encoding="utf-8") as f:
        f.write("# RTX Acoustic Raw GMO Repeatability Report\n\n")
        f.write("## Scope\n\n")
        f.write("This report summarizes repeatability of RTX Acoustic GenericModelOutput raw samples. ")
        f.write("RTX Acoustic is treated as an ultrasonic robot sensing simulator, not as a general audible room-acoustics engine. ")
        f.write("PyRoomAcoustics is not treated as ground truth for RTX Acoustic.\n\n")
        f.write("## Timing Metadata\n\n")
        f.write("Official Isaac Sim acoustic GMO documentation identifies x/y/z/scalar as transmitter ID, receiver ID, channel ID, and amplitude. ")
        f.write("It also exposes timeOffsetNs as a signal-way offset, plus numSgws and numSamplesPerSgw when BASIC auxiliary data is enabled. ")
        f.write("No verified sample_duration_ns was available in the captured metadata, so sample_index is reported only as an array index.\n\n")
        f.write("## Validation\n\n")
        f.write(f"- Validation issues: {len(issues)}\n")
        f.write(f"- Feature rows: {len(features)}\n")
        f.write(f"- Statistics rows: {len(stats)}\n\n")
        f.write("## Signal-Way Statistics\n\n")
        f.write("| Distance m | Tx | Rx | Channel | Signal way | Feature | Runs | Mean | Std | CV | Deterministic | Unique checksums |\n")
        f.write("|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|---:|\n")
        for row in sorted(
            report_stats,
            key=lambda row: (
                float(row["target_distance_m"]),
                float(row["transmitter_id"]),
                float(row["receiver_id"]),
                float(row["channel_id"]),
                int(row["signal_way_index"]),
                str(row["feature"]),
            ),
        ):
            f.write(
                f"| {float(row['target_distance_m']):g} | {float(row['transmitter_id']):g} | "
                f"{float(row['receiver_id']):g} | {float(row['channel_id']):g} | "
                f"{int(row['signal_way_index'])} | {row['feature']} | {row['run_count']} | "
                f"{float(row['mean']):.9g} | {float(row['std']):.9g} | {float(row['cv']):.9g} | "
                f"{row['deterministic']} | {row['unique_checksums']} |\n"
            )
        f.write("\n## Claim Boundary\n\n")
        f.write("- Verified fact: raw GMO samples were captured and summarized from Isaac Sim outputs.\n")
        f.write("- Observation: repeatability statistics are computed directly from raw amplitude samples.\n")
        f.write("- Inference: stable repeated outputs support deterministic or low-variance simulation behavior for this setup only.\n")
        f.write("- Not verified: sample_index to physical time-of-arrival conversion.\n")


def main() -> None:
    args = parse_args()
    root = Path(args.root)
    issues, raw_paths = validate_expected_files(root, args.distances, args.run_ids)
    features, feature_issues = extract_features(raw_paths, args.threshold_fraction)
    issues.extend(feature_issues)
    stats = aggregate_stats(features)
    write_csv(root / "features" / "repeatability_features.csv", FEATURE_FIELDS, features)
    write_csv(root / "repeatability_summary.csv", STATS_FIELDS, stats)
    make_plots(root, features, stats)
    write_reports(root, issues, features, stats)
    if issues:
        raise SystemExit(f"Validation completed with {len(issues)} issue(s). See {root / 'validation' / 'validation_report.txt'}")
    print(f"Wrote {root / 'features' / 'repeatability_features.csv'}")
    print(f"Wrote {root / 'repeatability_summary.csv'}")
    print(f"Wrote {root / 'validation' / 'validation_report.txt'}")
    print("Wrote REPEATABILITY_REPORT.md")


if __name__ == "__main__":
    main()
