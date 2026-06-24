"""Compare RTX Acoustic and PyRoomAcoustics feature trends.

Inputs:
  outputs/experiment_1_room_geometry/experiment_1_room_geometry_summary.csv
  outputs/experiment_2_pyroom_baseline/experiment_2_pyroom_baseline_summary.csv

Outputs:
  outputs/analysis/feature_comparison.csv
  outputs/analysis/*.png
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze shared RTX/PRA acoustic features.")
    parser.add_argument(
        "--rtx-csv",
        default="outputs/experiment_1_room_geometry/experiment_1_room_geometry_summary.csv",
    )
    parser.add_argument(
        "--pra-csv",
        default="outputs/experiment_2_pyroom_baseline/experiment_2_pyroom_baseline_summary.csv",
    )
    parser.add_argument("--output-root", default="outputs/analysis")
    return parser.parse_args()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def spearman(x: list[float], y: list[float]) -> float:
    if len(x) != len(y) or len(x) < 2:
        return float("nan")
    try:
        from scipy.stats import spearmanr

        result = spearmanr(x, y)
        return float(result.correlation)
    except Exception:
        return float("nan")


def main() -> None:
    args = parse_args()
    out = Path(args.output_root)
    out.mkdir(parents=True, exist_ok=True)

    rtx_rows = read_csv(Path(args.rtx_csv))
    pra_rows = read_csv(Path(args.pra_csv))

    # Legacy pilot outputs used an invalid 639/1 receiver split before the
    # formal signal-way segmentation fix. For one-row-per-distance pilot plots,
    # choose the row with the largest num_elements and record the selection.
    rtx_by_distance = {}
    for row in rtx_rows:
        distance = float(row["target_distance_m"])
        current = rtx_by_distance.get(distance)
        row_elements = int(float(row.get("num_elements", 0)))
        current_elements = int(float(current.get("num_elements", 0))) if current is not None else -1
        if current is None or row_elements > current_elements:
            rtx_by_distance[distance] = row

    pra_by_distance = {float(row["target_distance_m"]): row for row in pra_rows}
    distances = sorted(set(rtx_by_distance) & set(pra_by_distance))

    comparison_rows = []
    for distance in distances:
        rtx = rtx_by_distance[distance]
        pra = pra_by_distance[distance]
        comparison_rows.append(
            {
                "target_distance_m": distance,
                "rtx_selected_tx_id": float(rtx["tx_id"]),
                "rtx_selected_rx_id": float(rtx["rx_id"]),
                "rtx_selected_channel_id": float(rtx["channel_id"]),
                "rtx_selected_num_elements": int(float(rtx["num_elements"])),
                "rtx_selection_note": "largest_num_elements_legacy_pilot_row",
                "rtx_peak_index": int(float(rtx["peak_index"])),
                "rtx_peak_value": float(rtx["peak_value"]),
                "rtx_amp_mean": float(rtx["amp_mean"]),
                "rtx_amp_std": float(rtx["amp_std"]),
                "pra_rir_peak_index": int(float(pra["rir_peak_index"])),
                "pra_rir_peak_value": float(pra["rir_peak_value"]),
                "pra_rt60_measured": float(pra["rt60_measured"]),
                "pra_early_energy_50ms": float(pra["early_energy_50ms"]),
                "pra_early_energy_100ms": float(pra["early_energy_100ms"]),
            }
        )

    comparison_csv = out / "feature_comparison.csv"
    fieldnames = list(comparison_rows[0].keys()) if comparison_rows else [
        "target_distance_m",
        "rtx_selected_tx_id",
        "rtx_selected_rx_id",
        "rtx_selected_channel_id",
        "rtx_selected_num_elements",
        "rtx_selection_note",
        "rtx_peak_index",
        "rtx_peak_value",
        "rtx_amp_mean",
        "rtx_amp_std",
        "pra_rir_peak_index",
        "pra_rir_peak_value",
        "pra_rt60_measured",
        "pra_early_energy_50ms",
        "pra_early_energy_100ms",
    ]
    with comparison_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(comparison_rows)

    distances_f = [row["target_distance_m"] for row in comparison_rows]
    rtx_peaks = [row["rtx_peak_value"] for row in comparison_rows]
    pra_energy = [row["pra_early_energy_50ms"] for row in comparison_rows]
    rho = spearman(rtx_peaks, pra_energy)

    with (out / "correlation_summary.txt").open("w", encoding="utf-8") as f:
        f.write("Spearman correlation: RTX peak value vs PRA early energy 50 ms\n")
        f.write("RTX row selection: largest num_elements per distance; legacy pilot comparison only\n")
        f.write("Do not treat early 639/1 receiver split outputs as formal GMO signal-way segmentation.\n")
        f.write(f"rho={rho if not math.isnan(rho) else 'nan'}\n")
        f.write(f"n={len(comparison_rows)}\n")

    try:
        import matplotlib.pyplot as plt

        if comparison_rows:
            plt.figure()
            plt.plot(distances_f, rtx_peaks, marker="o")
            plt.xlabel("Target distance (m)")
            plt.ylabel("RTX peak value")
            plt.title("RTX Acoustic distance vs peak value")
            plt.tight_layout()
            plt.savefig(out / "rtx_distance_vs_peak.png", dpi=160)
            plt.close()

            plt.figure()
            plt.plot(distances_f, pra_energy, marker="o")
            plt.xlabel("Target distance (m)")
            plt.ylabel("PRA early energy 50 ms")
            plt.title("PyRoomAcoustics distance vs early energy")
            plt.tight_layout()
            plt.savefig(out / "pra_distance_vs_early_energy.png", dpi=160)
            plt.close()

            plt.figure()
            plt.scatter(rtx_peaks, pra_energy)
            plt.xlabel("RTX peak value")
            plt.ylabel("PRA early energy 50 ms")
            plt.title("RTX-PRA shared feature trend")
            plt.tight_layout()
            plt.savefig(out / "rtx_pra_feature_scatter.png", dpi=160)
            plt.close()
    except ImportError:
        print("matplotlib not installed; skipped PNG plots.")

    print(f"Wrote {comparison_csv}")
    print(f"Wrote {out / 'correlation_summary.txt'}")


if __name__ == "__main__":
    main()
