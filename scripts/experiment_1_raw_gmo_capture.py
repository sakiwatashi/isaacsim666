"""Single-distance RTX Acoustic raw GMO capture.

Run one distance per fresh Isaac Sim Python process:

    cd /isaac-sim
    ./python.sh /workspace/isaac_acoustic_research/scripts/experiment_1_raw_gmo_capture.py --distance 1.5

This script preserves per-sample GenericModelOutput records for later feature
extraction. It intentionally avoids the multi-distance loop because the RTX
Acoustic render product/writer state has shown stale-output behavior across
stage resets in a single Isaac Sim process.
"""

from __future__ import annotations

import argparse
import csv
import time
from dataclasses import dataclass
from pathlib import Path

from isaacsim import SimulationApp


@dataclass(frozen=True)
class ExperimentConfig:
    experiment_id: str
    run_id: str
    scene_name: str
    room_dim: tuple[float, float, float]
    sensor_position: tuple[float, float, float]
    target_distance_m: float
    center_frequency_hz: float
    frames: int


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Single-distance RTX Acoustic raw GMO capture.")
    parser.add_argument("--distance", type=float, required=True, help="Target distance in meters along +X.")
    parser.add_argument("--frames", type=int, default=30, help="Maximum simulation frames to wait for data.")
    parser.add_argument("--center-frequency-hz", type=float, default=40000.0)
    parser.add_argument(
        "--run-id",
        default=None,
        help="Repeat/run identifier. Defaults to a timestamp to avoid overwriting prior captures.",
    )
    parser.add_argument(
        "--output-root",
        default="/workspace/isaac_acoustic_research/outputs/experiment_1_raw_gmo",
        help="Directory for raw and summary CSV files.",
    )
    parser.add_argument(
        "--scene-root",
        default="/workspace/isaac_acoustic_research/scenes/experiment_1_raw_gmo",
        help="Directory for exported USDA scenes.",
    )
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing output files.")
    return parser.parse_args()


args = parse_args()
simulation_app = SimulationApp({"headless": True})

import numpy as np  # noqa: E402
import omni  # noqa: E402
import omni.replicator.core as rep  # noqa: E402
from isaacsim.core.experimental.objects import Cube  # noqa: E402
from isaacsim.sensors.experimental.rtx import Acoustic, AcousticSensor, parse_generic_model_output_data  # noqa: E402
from omni.replicator.core import Writer  # noqa: E402


ROOM_DIM = (4.0, 3.0, 2.8)
SENSOR_POSITION = (1.0, 1.5, 1.0)

RAW_FIELDNAMES = [
    "experiment_id",
    "run_id",
    "scene_name",
    "frame",
    "target_distance_m",
    "tx_id",
    "rx_id",
    "channel_id",
    "sample_index",
    "raw_index",
    "amplitude",
]

SUMMARY_FIELDNAMES = [
    "experiment_id",
    "run_id",
    "scene_name",
    "target_distance_m",
    "frame",
    "tx_id",
    "rx_id",
    "channel_id",
    "num_elements",
    "amp_min",
    "amp_max",
    "amp_mean",
    "amp_std",
    "peak_index",
    "peak_value",
    "abs_peak_index",
    "abs_peak_value",
]


def ensure_dir(path: str | Path) -> Path:
    out = Path(path)
    out.mkdir(parents=True, exist_ok=True)
    return out


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, float | int | str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def create_room(room_dim: tuple[float, float, float]) -> None:
    length, width, height = room_dim
    thickness = 0.05
    wall_specs = [
        ("/World/room/floor", (length / 2, width / 2, -thickness / 2), (length, width, thickness)),
        ("/World/room/ceiling", (length / 2, width / 2, height + thickness / 2), (length, width, thickness)),
        ("/World/room/wall_x0", (-thickness / 2, width / 2, height / 2), (thickness, width, height)),
        ("/World/room/wall_x1", (length + thickness / 2, width / 2, height / 2), (thickness, width, height)),
        ("/World/room/wall_y0", (length / 2, -thickness / 2, height / 2), (length, thickness, height)),
        ("/World/room/wall_y1", (length / 2, width + thickness / 2, height / 2), (length, thickness, height)),
    ]
    for path, position, scale in wall_specs:
        Cube(path, positions=np.array(position, dtype=float), scales=np.array(scale, dtype=float))


def create_case(config: ExperimentConfig) -> tuple[Acoustic, AcousticSensor]:
    create_room(config.room_dim)
    sx, sy, sz = config.sensor_position
    target_position = (sx + config.target_distance_m, sy, sz)
    Cube(
        "/World/target",
        positions=np.array(target_position, dtype=float),
        scales=np.array([0.3, 0.3, 0.3], dtype=float),
    )
    acoustic = Acoustic(
        "/World/acoustic",
        tick_rate=20.0,
        translations=np.array(config.sensor_position, dtype=float),
        attributes={
            "omni:sensor:WpmAcoustic:centerFrequency": config.center_frequency_hz,
            "omni:sensor:WpmAcoustic:sensorMount:m001:position": (0.0, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:sensorMount:m001:rotation": (0.0, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:sensorMount:m002:position": (0.1, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:sensorMount:m002:rotation": (0.0, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:rxGroup:g001:receiverIndices": [0, 1],
        },
    )
    return acoustic, AcousticSensor(acoustic, annotators=[])


class RawGmoWriter(Writer):
    active_config: ExperimentConfig | None = None
    data_received: bool = False
    raw_rows: list[dict[str, float | int | str]] = []
    summary_rows: list[dict[str, float | int | str]] = []

    def __init__(self):
        self.data_structure = "renderProduct"
        self.annotators = [rep.annotators.get("GenericModelOutput")]
        self.frame_count = 0

    @classmethod
    def begin_case(cls, config: ExperimentConfig) -> None:
        cls.active_config = config
        cls.data_received = False
        cls.raw_rows = []
        cls.summary_rows = []

    def write(self, data):
        cls = type(self)
        if cls.active_config is None or cls.data_received:
            self.frame_count += 1
            return
        if "renderProducts" not in data:
            self.frame_count += 1
            return

        for _rp_name, rp_data in data["renderProducts"].items():
            gmo_raw = rp_data.get("GenericModelOutput")
            if isinstance(gmo_raw, dict):
                gmo_raw = gmo_raw.get("data")
            if gmo_raw is None:
                continue

            gmo = parse_generic_model_output_data(gmo_raw)
            if gmo.numElements <= 0:
                continue

            config = cls.active_config
            tx_ids = np.ctypeslib.as_array(gmo.x, shape=(gmo.numElements,))
            rx_ids = np.ctypeslib.as_array(gmo.y, shape=(gmo.numElements,))
            ch_ids = np.ctypeslib.as_array(gmo.z, shape=(gmo.numElements,))
            amplitudes = np.ctypeslib.as_array(gmo.scalar, shape=(gmo.numElements,))

            for tx_id in sorted(np.unique(tx_ids).tolist()):
                for rx_id in sorted(np.unique(rx_ids).tolist()):
                    for ch_id in sorted(np.unique(ch_ids).tolist()):
                        mask = (tx_ids == tx_id) & (rx_ids == rx_id) & (ch_ids == ch_id)
                        raw_indices = np.flatnonzero(mask)
                        amp = amplitudes[mask]
                        if amp.size == 0:
                            continue

                        for sample_index, raw_index in enumerate(raw_indices.tolist()):
                            cls.raw_rows.append(
                                {
                                    "experiment_id": config.experiment_id,
                                    "run_id": config.run_id,
                                    "scene_name": config.scene_name,
                                    "frame": self.frame_count,
                                    "target_distance_m": config.target_distance_m,
                                    "tx_id": float(tx_id),
                                    "rx_id": float(rx_id),
                                    "channel_id": float(ch_id),
                                    "sample_index": sample_index,
                                    "raw_index": int(raw_index),
                                    "amplitude": float(amplitudes[raw_index]),
                                }
                            )

                        peak_index = int(np.argmax(amp))
                        abs_peak_index = int(np.argmax(np.abs(amp)))
                        cls.summary_rows.append(
                            {
                                "experiment_id": config.experiment_id,
                                "run_id": config.run_id,
                                "scene_name": config.scene_name,
                                "target_distance_m": config.target_distance_m,
                                "frame": self.frame_count,
                                "tx_id": float(tx_id),
                                "rx_id": float(rx_id),
                                "channel_id": float(ch_id),
                                "num_elements": int(amp.size),
                                "amp_min": float(np.min(amp)),
                                "amp_max": float(np.max(amp)),
                                "amp_mean": float(np.mean(amp)),
                                "amp_std": float(np.std(amp)),
                                "peak_index": peak_index,
                                "peak_value": float(amp[peak_index]),
                                "abs_peak_index": abs_peak_index,
                                "abs_peak_value": float(amp[abs_peak_index]),
                            }
                        )

            cls.data_received = True
            print(
                f"[{config.experiment_id}/{config.run_id}] data received at frame {self.frame_count}; "
                f"elements={gmo.numElements}; amplitude=[{amplitudes.min():.6f}, {amplitudes.max():.6f}]"
            )
            break

        self.frame_count += 1


def output_paths(output_root: Path, config: ExperimentConfig) -> tuple[Path, Path]:
    stem = f"{config.experiment_id}_{config.run_id}"
    return output_root / f"{stem}_raw.csv", output_root / f"{stem}_summary.csv"


def main() -> None:
    run_id = args.run_id or time.strftime("run_%Y%m%d_%H%M%S")
    config = ExperimentConfig(
        experiment_id=f"exp1_distance_{args.distance:g}m",
        run_id=run_id,
        scene_name="shoebox_room_4x3x2p8",
        room_dim=ROOM_DIM,
        sensor_position=SENSOR_POSITION,
        target_distance_m=args.distance,
        center_frequency_hz=args.center_frequency_hz,
        frames=args.frames,
    )
    output_root = ensure_dir(args.output_root)
    scene_root = ensure_dir(args.scene_root)
    raw_csv, summary_csv = output_paths(output_root, config)
    scene_path = scene_root / f"{config.experiment_id}_{config.run_id}.usda"

    for path in (raw_csv, summary_csv, scene_path):
        if path.exists() and not args.overwrite:
            raise SystemExit(f"Refusing to overwrite existing file: {path}")

    rep.WriterRegistry.register(RawGmoWriter)
    omni.usd.get_context().new_stage()
    simulation_app.update()
    _acoustic, sensor = create_case(config)
    RawGmoWriter.begin_case(config)
    sensor.attach_writer("RawGmoWriter")

    timeline = omni.timeline.get_timeline_interface()
    timeline.play()
    start = time.perf_counter()
    for _frame in range(config.frames):
        simulation_app.update()
        if RawGmoWriter.data_received:
            break
    timeline.stop()

    if not RawGmoWriter.data_received:
        simulation_app.close()
        raise SystemExit(f"No GenericModelOutput data received after {config.frames} frames.")

    stage = omni.usd.get_context().get_stage()
    stage.Export(str(scene_path))
    write_csv(raw_csv, RAW_FIELDNAMES, RawGmoWriter.raw_rows)
    write_csv(summary_csv, SUMMARY_FIELDNAMES, RawGmoWriter.summary_rows)
    print(f"Wrote {raw_csv}")
    print(f"Wrote {summary_csv}")
    print(f"Wrote {scene_path}")
    print(f"Elapsed seconds: {time.perf_counter() - start:.3f}")
    simulation_app.close()


if __name__ == "__main__":
    main()
