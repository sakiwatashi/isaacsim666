"""Analyze formal RTX Acoustic x PyRoomAcoustics Experiment 4 features."""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


DISTANCES = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
RUN_IDS = [f"repeat_{i:03d}" for i in range(1, 6)]
RTX_METRICS = [
    "peak_value",
    "abs_peak_value",
    "amp_mean",
    "amp_std",
    "energy_total",
    "energy_first_100_samples",
    "first_threshold_index",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze Experiment 4 RTX/PRA cross-model features.")
    parser.add_argument(
        "--rtx-features",
        default="outputs/ur10_ee_raw_gmo/features/ur10_ee_repeatability_features.csv",
    )
    parser.add_argument(
        "--pra-features",
        default="outputs/experiment_4_pra_reference/pra_reference_features.csv",
    )
    parser.add_argument("--output-root", default="outputs/experiment_4_rtx_pra_comparison")
    parser.add_argument("--distances", nargs="+", type=float, default=DISTANCES)
    parser.add_argument("--run-ids", nargs="+", default=RUN_IDS)
    parser.add_argument("--absorption-label", default="medium_absorption")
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


def mean_std_cv(values: list[float]) -> tuple[float, float, float]:
    arr = np.asarray(values, dtype=float)
    mean = float(np.mean(arr)) if arr.size else float("nan")
    std = float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0
    cv = float(std / abs(mean)) if mean != 0.0 and not math.isnan(mean) else float("nan")
    return mean, std, cv


def spearman(x: list[float], y: list[float]) -> tuple[float, float]:
    if len(x) != len(y) or len(x) < 2:
        return float("nan"), float("nan")
    try:
        from scipy.stats import spearmanr

        result = spearmanr(x, y)
        return float(result.correlation), float(result.pvalue)
    except Exception:
        return float("nan"), float("nan")


def monotonic_label(rho: float) -> str:
    if math.isnan(rho) or abs(rho) < 0.7:
        return "no_clear_monotonic_relation"
    return "monotonic_positive" if rho > 0 else "monotonic_negative"


def cross_model_label(rtx_distance_rho: float, pra_distance_rho: float) -> str:
    if (
        math.isnan(rtx_distance_rho)
        or math.isnan(pra_distance_rho)
        or abs(rtx_distance_rho) < 0.7
        or abs(pra_distance_rho) < 0.7
    ):
        return "no_clear_monotonic_relation"
    return "trend_agreement" if rtx_distance_rho * pra_distance_rho > 0 else "trend_disagreement"


def parse_float(value: str | object) -> float:
    try:
        return float(value)
    except Exception:
        return float("nan")


def aggregate_rtx(rows: list[dict[str, str]], distances: list[float], run_ids: list[str]) -> dict[tuple[float, int], dict[str, object]]:
    distance_set = {float(distance) for distance in distances}
    run_id_set = set(run_ids)
    grouped: dict[tuple[float, int], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        distance = parse_float(row.get("target_distance_m", ""))
        run_id = row.get("run_id", "")
        if distance not in distance_set or run_id not in run_id_set:
            continue
        signal_way = int(float(row["signal_way_index"]))
        grouped[(distance, signal_way)].append(row)

    aggregated: dict[tuple[float, int], dict[str, object]] = {}
    for key, group_rows in sorted(grouped.items()):
        first = group_rows[0]
        result: dict[str, object] = {
            "target_distance_m": key[0],
            "signal_way_index": key[1],
            "rtx_run_count": len(group_rows),
            "rtx_ur10_model": first.get("ur10_model", ""),
            "rtx_sensor_position_x_m": first.get("sensor_position_x_m", ""),
            "rtx_sensor_position_y_m": first.get("sensor_position_y_m", ""),
            "rtx_sensor_position_z_m": first.get("sensor_position_z_m", ""),
        }
        for metric in RTX_METRICS:
            metric_values = [parse_float(row.get(metric, "")) for row in group_rows]
            metric_values = [value for value in metric_values if not math.isnan(value)]
            mean, std, cv = mean_std_cv(metric_values)
            result[f"rtx_{metric}_mean"] = mean
            result[f"rtx_{metric}_std"] = std
            result[f"rtx_{metric}_cv"] = cv
        aggregated[key] = result
    return aggregated


def load_pra(rows: list[dict[str, str]], absorption_label: str) -> dict[float, dict[str, str]]:
    by_distance: dict[float, dict[str, str]] = {}
    for row in rows:
        if row.get("absorption_label", "") != absorption_label:
            continue
        by_distance[parse_float(row["target_distance_m"])] = row
    return by_distance


def build_comparison_rows(
    rtx: dict[tuple[float, int], dict[str, object]],
    pra: dict[float, dict[str, str]],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for (distance, _signal_way), rtx_row in sorted(rtx.items()):
        if distance not in pra:
            continue
        pra_row = pra[distance]
        row = dict(rtx_row)
        row.update(
            {
                "pra_model_name": pra_row.get("model_name", "PyRoomAcoustics"),
                "pra_room_dim": pra_row.get("room_dim", ""),
                "pra_geometry_policy": pra_row.get("geometry_policy", ""),
                "pra_absorption_label": pra_row.get("absorption_label", ""),
                "pra_absorption_value": parse_float(pra_row.get("absorption_value", "")),
                "pra_rir_peak_index": parse_float(pra_row.get("rir_peak_index", "")),
                "pra_rir_peak_value": parse_float(pra_row.get("rir_peak_value", "")),
                "pra_rir_peak_abs_value": parse_float(pra_row.get("rir_peak_abs_value", "")),
                "pra_direct_delay_samples": parse_float(pra_row.get("direct_delay_samples", "")),
                "pra_direct_delay_ms": parse_float(pra_row.get("direct_delay_ms", "")),
                "pra_rt60_measured": parse_float(pra_row.get("rt60_measured", "")),
                "pra_early_energy_50ms": parse_float(pra_row.get("early_energy_50ms", "")),
                "pra_early_energy_100ms": parse_float(pra_row.get("early_energy_100ms", "")),
                "pra_early_late_energy_ratio": parse_float(pra_row.get("early_late_energy_ratio", "")),
            }
        )
        rows.append(row)
    return rows


def values(rows: list[dict[str, object]], field: str, signal_way: int | None = None) -> tuple[list[float], list[float]]:
    selected = rows
    if signal_way is not None:
        selected = [row for row in rows if int(row["signal_way_index"]) == signal_way]
    selected = sorted(selected, key=lambda row: float(row["target_distance_m"]))
    x = [float(row["target_distance_m"]) for row in selected]
    y = [float(row[field]) for row in selected]
    return x, y


def add_correlation(
    rows: list[dict[str, object]],
    comparison: str,
    signal_way: int | str,
    x_feature: str,
    y_feature: str,
    x: list[float],
    y: list[float],
    label: str,
    interpretation: str,
) -> None:
    rho, p_value = spearman(x, y)
    rows.append(
        {
            "comparison": comparison,
            "signal_way_index": signal_way,
            "x_feature": x_feature,
            "y_feature": y_feature,
            "rho": rho,
            "p_value": p_value,
            "n": len(x),
            "trend_label": label if label else monotonic_label(rho),
            "interpretation": interpretation,
        }
    )


def make_correlations(comparison_rows: list[dict[str, object]]) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    correlation_rows: list[dict[str, object]] = []
    trend_rows: list[dict[str, object]] = []
    signal_ways = sorted({int(row["signal_way_index"]) for row in comparison_rows})

    pra_metrics = [
        ("pra_rir_peak_abs_value", "PRA RIR abs peak distance trend"),
        ("pra_early_energy_50ms", "PRA early energy 50 ms distance trend"),
        ("pra_direct_delay_samples", "PRA direct delay sample trend"),
    ]
    for metric, interpretation in pra_metrics:
        x, y = values(comparison_rows, metric, signal_way=signal_ways[0])
        add_correlation(correlation_rows, "distance_vs_pra", "all", "target_distance_m", metric, x, y, "", interpretation)

    rtx_metrics = [
        ("rtx_peak_value_mean", "RTX peak value distance trend"),
        ("rtx_energy_total_mean", "RTX energy total distance trend"),
        ("rtx_first_threshold_index_mean", "RTX threshold index distance trend; index-only, not ToF"),
    ]
    distance_rhos: dict[tuple[int | str, str], float] = {}
    for signal_way in signal_ways:
        for metric, interpretation in rtx_metrics:
            x, y = values(comparison_rows, metric, signal_way=signal_way)
            rho, _p_value = spearman(x, y)
            distance_rhos[(signal_way, metric)] = rho
            add_correlation(
                correlation_rows,
                "distance_vs_rtx",
                signal_way,
                "target_distance_m",
                metric,
                x,
                y,
                "",
                interpretation,
            )

    pra_distance_rhos: dict[str, float] = {}
    for metric, _interpretation in pra_metrics:
        x, y = values(comparison_rows, metric, signal_way=signal_ways[0])
        rho, _p_value = spearman(x, y)
        pra_distance_rhos[metric] = rho

    cross_pairs = [
        ("rtx_peak_value_mean", "pra_rir_peak_abs_value"),
        ("rtx_energy_total_mean", "pra_early_energy_50ms"),
        ("rtx_first_threshold_index_mean", "pra_direct_delay_samples"),
    ]
    for signal_way in signal_ways:
        for rtx_metric, pra_metric in cross_pairs:
            selected = sorted(
                [row for row in comparison_rows if int(row["signal_way_index"]) == signal_way],
                key=lambda row: float(row["target_distance_m"]),
            )
            x = [float(row[rtx_metric]) for row in selected]
            y = [float(row[pra_metric]) for row in selected]
            cross_rho, cross_p = spearman(x, y)
            rtx_rho = distance_rhos[(signal_way, rtx_metric)]
            pra_rho = pra_distance_rhos[pra_metric]
            label = cross_model_label(rtx_rho, pra_rho)
            interpretation = (
                "Cross-model feature trend characterization; disagreement is informative "
                "and is not treated as validation failure."
            )
            add_correlation(
                correlation_rows,
                "rtx_vs_pra",
                signal_way,
                rtx_metric,
                pra_metric,
                x,
                y,
                label,
                interpretation,
            )
            trend_rows.append(
                {
                    "signal_way_index": signal_way,
                    "rtx_feature": rtx_metric,
                    "pra_feature": pra_metric,
                    "rtx_distance_rho": rtx_rho,
                    "pra_distance_rho": pra_rho,
                    "cross_model_rho": cross_rho,
                    "cross_model_p_value": cross_p,
                    "n": len(x),
                    "trend_label": label,
                    "interpretation": interpretation,
                }
            )

    return correlation_rows, trend_rows


def make_plots(output_root: Path, rows: list[dict[str, object]]) -> list[Path]:
    try:
        import matplotlib.pyplot as plt
    except Exception:
        return []

    output_root.mkdir(parents=True, exist_ok=True)
    figure_paths: list[Path] = []
    signal_ways = sorted({int(row["signal_way_index"]) for row in rows})

    plt.figure()
    for signal_way in signal_ways:
        x, y = values(rows, "rtx_peak_value_mean", signal_way=signal_way)
        plt.plot(x, y, marker="o", label=f"RTX signal way {signal_way}")
    plt.xlabel("Target distance (m)")
    plt.ylabel("RTX peak value mean")
    plt.title("Experiment 4 RTX peak value by distance")
    plt.legend()
    plt.tight_layout()
    path = output_root / "exp4_distance_vs_rtx_peak_value.png"
    plt.savefig(path, dpi=160)
    plt.close()
    figure_paths.append(path)

    x, y = values(rows, "pra_rir_peak_abs_value", signal_way=signal_ways[0])
    plt.figure()
    plt.plot(x, y, marker="o")
    plt.xlabel("Target distance (m)")
    plt.ylabel("PRA RIR abs peak")
    plt.title("Experiment 4 PRA RIR peak by distance")
    plt.tight_layout()
    path = output_root / "exp4_distance_vs_pra_rir_peak_abs.png"
    plt.savefig(path, dpi=160)
    plt.close()
    figure_paths.append(path)

    plt.figure()
    for signal_way in signal_ways:
        selected = sorted(
            [row for row in rows if int(row["signal_way_index"]) == signal_way],
            key=lambda row: float(row["target_distance_m"]),
        )
        plt.scatter(
            [float(row["rtx_peak_value_mean"]) for row in selected],
            [float(row["pra_rir_peak_abs_value"]) for row in selected],
            label=f"signal way {signal_way}",
        )
    plt.xlabel("RTX peak value mean")
    plt.ylabel("PRA RIR abs peak")
    plt.title("Experiment 4 RTX peak vs PRA RIR peak")
    plt.legend()
    plt.tight_layout()
    path = output_root / "exp4_rtx_peak_vs_pra_rir_peak.png"
    plt.savefig(path, dpi=160)
    plt.close()
    figure_paths.append(path)

    plt.figure()
    for signal_way in signal_ways:
        selected = sorted(
            [row for row in rows if int(row["signal_way_index"]) == signal_way],
            key=lambda row: float(row["target_distance_m"]),
        )
        plt.scatter(
            [float(row["rtx_energy_total_mean"]) for row in selected],
            [float(row["pra_early_energy_50ms"]) for row in selected],
            label=f"signal way {signal_way}",
        )
    plt.xlabel("RTX energy total mean")
    plt.ylabel("PRA early energy 50 ms")
    plt.title("Experiment 4 RTX energy vs PRA early energy")
    plt.legend()
    plt.tight_layout()
    path = output_root / "exp4_rtx_energy_vs_pra_early_energy.png"
    plt.savefig(path, dpi=160)
    plt.close()
    figure_paths.append(path)

    return figure_paths


def write_report(
    path: Path,
    comparison_rows: list[dict[str, object]],
    correlation_rows: list[dict[str, object]],
    trend_rows: list[dict[str, object]],
    figure_paths: list[Path],
    args: argparse.Namespace,
) -> None:
    with path.open("w", encoding="utf-8") as f:
        f.write("# Experiment 4 RTX x PyRoomAcoustics Report\n\n")
        f.write("## Material Passport\n\n")
        f.write("- Origin Skill: experiment-agent\n")
        f.write("- Origin Mode: validate\n")
        f.write("- Verification Status: ANALYZED\n")
        f.write("- Version Label: validation_v1\n\n")
        f.write("## Scope\n\n")
        f.write(
            "This report characterizes feature-trend relationships between formal RTX Acoustic "
            "UR10-context GMO outputs and a PyRoomAcoustics RIR reference. PyRoomAcoustics is "
            "not treated as ground truth for RTX Acoustic.\n\n"
        )
        f.write("## Inputs\n\n")
        f.write(f"- RTX features: `{args.rtx_features}`\n")
        f.write(f"- PRA features: `{args.pra_features}`\n")
        f.write(f"- absorption label: `{args.absorption_label}`\n\n")
        f.write("## Output Summary\n\n")
        f.write(f"- comparison rows: `{len(comparison_rows)}`\n")
        f.write(f"- correlation rows: `{len(correlation_rows)}`\n")
        f.write(f"- trend label rows: `{len(trend_rows)}`\n\n")
        f.write("## Trend Labels\n\n")
        f.write("| Signal way | RTX feature | PRA feature | RTX rho | PRA rho | Cross rho | Label |\n")
        f.write("|---:|---|---|---:|---:|---:|---|\n")
        for row in trend_rows:
            f.write(
                f"| {row['signal_way_index']} | {row['rtx_feature']} | {row['pra_feature']} | "
                f"{float(row['rtx_distance_rho']):.6g} | {float(row['pra_distance_rho']):.6g} | "
                f"{float(row['cross_model_rho']):.6g} | {row['trend_label']} |\n"
            )
        f.write("\n## Figures\n\n")
        for figure_path in figure_paths:
            f.write(f"- `{figure_path}`\n")
        f.write("\n## Interpretation Boundary\n\n")
        f.write("- RTX peak/amplitude features are simulation feature responses, not calibrated pressure.\n")
        f.write("- RTX index features are array indices, not physical time-of-flight.\n")
        f.write("- PRA RIR features are interpretable room-acoustics references, not RTX ground truth.\n")
        f.write("- Trend disagreement is a valid characterization result.\n")


def main() -> None:
    args = parse_args()
    output_root = Path(args.output_root)
    output_root.mkdir(parents=True, exist_ok=True)

    rtx_rows = read_csv(Path(args.rtx_features))
    pra_rows = read_csv(Path(args.pra_features))
    rtx = aggregate_rtx(rtx_rows, args.distances, args.run_ids)
    pra = load_pra(pra_rows, args.absorption_label)
    comparison_rows = build_comparison_rows(rtx, pra)
    if not comparison_rows:
        raise SystemExit("No overlapping RTX/PRA comparison rows were produced.")

    correlation_rows, trend_rows = make_correlations(comparison_rows)
    figure_paths = make_plots(output_root, comparison_rows)

    comparison_fields = list(comparison_rows[0].keys())
    correlation_fields = [
        "comparison",
        "signal_way_index",
        "x_feature",
        "y_feature",
        "rho",
        "p_value",
        "n",
        "trend_label",
        "interpretation",
    ]
    trend_fields = [
        "signal_way_index",
        "rtx_feature",
        "pra_feature",
        "rtx_distance_rho",
        "pra_distance_rho",
        "cross_model_rho",
        "cross_model_p_value",
        "n",
        "trend_label",
        "interpretation",
    ]

    write_csv(output_root / "feature_comparison.csv", comparison_fields, comparison_rows)
    write_csv(output_root / "correlation_summary.csv", correlation_fields, correlation_rows)
    write_csv(output_root / "trend_label_summary.csv", trend_fields, trend_rows)
    write_report(
        output_root / "EXPERIMENT_4_RTX_PRA_REPORT.md",
        comparison_rows,
        correlation_rows,
        trend_rows,
        figure_paths,
        args,
    )

    print(f"Experiment 4 RTX/PRA analysis complete: comparison_rows={len(comparison_rows)}")
    print(f"Wrote {output_root}")


if __name__ == "__main__":
    main()
