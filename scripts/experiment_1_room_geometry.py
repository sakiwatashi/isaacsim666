"""Experiment 1: RTX Acoustic room-geometry benchmark.

Run this script inside the Isaac Sim 6.0 container:

    cd /isaac-sim
    ./python.sh /workspace/isaac_acoustic_research/scripts/experiment_1_room_geometry.py

The script creates a simple 4 m x 3 m x 2.8 m room-like scene, sweeps a
reflecting cube at 1 m, 2 m, and 3 m from the acoustic sensor, parses
GenericModelOutput acoustic signal-way samples, and writes summary CSV files.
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
    scene_name: str
    room_dim: tuple[float, float, float]
    sensor_position: tuple[float, float, float]
    target_distance_m: float
    center_frequency_hz: float = 40000.0
    frames: int = 30


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="RTX Acoustic geometry benchmark.")
    parser.add_argument(
        "--output-root",
        default="/workspace/isaac_acoustic_research/outputs/experiment_1_room_geometry",
        help="Directory for CSV summaries and per-distance artifacts.",
    )
    parser.add_argument(
        "--scene-root",
        default="/workspace/isaac_acoustic_research/scenes/experiment_1_room_geometry",
        help="Directory for exported USDA scenes.",
    )
    parser.add_argument(
        "--distances",
        nargs="+",
        type=float,
        default=[1.0, 2.0, 3.0],
        help="Target distances in meters along +X from the acoustic sensor.",
    )
    parser.add_argument("--frames", type=int, default=30, help="Simulation frames per distance.")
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


def ensure_dir(path: str | Path) -> Path:
    out = Path(path)
    out.mkdir(parents=True, exist_ok=True)
    return out


def create_room(room_dim: tuple[float, float, float]) -> None:
    """Create simple wall/floor/ceiling proxy geometry from thin cubes."""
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


class AcousticSummaryWriter(Writer):
    """Collect the first non-empty GenericModelOutput frame for one distance."""

    active_config: ExperimentConfig | None = None
    data_received: bool = False
    summary_rows: list[dict[str, float | int | str]] = []

    def __init__(self):
        self.data_structure = "renderProduct"
        self.annotators = [rep.annotators.get("GenericModelOutput")]
        self.frame_count = 0

    @classmethod
    def begin_case(cls, config: ExperimentConfig) -> None:
        cls.active_config = config
        cls.data_received = False

    @classmethod
    def reset_rows(cls) -> None:
        cls.summary_rows = []
        cls.data_received = False
        cls.active_config = None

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

            tx_ids = np.ctypeslib.as_array(gmo.x, shape=(gmo.numElements,))
            rx_ids = np.ctypeslib.as_array(gmo.y, shape=(gmo.numElements,))
            ch_ids = np.ctypeslib.as_array(gmo.z, shape=(gmo.numElements,))
            amplitudes = np.ctypeslib.as_array(gmo.scalar, shape=(gmo.numElements,))

            config = cls.active_config
            for tx_id in sorted(np.unique(tx_ids).tolist()):
                for rx_id in sorted(np.unique(rx_ids).tolist()):
                    for ch_id in sorted(np.unique(ch_ids).tolist()):
                        mask = (tx_ids == tx_id) & (rx_ids == rx_id) & (ch_ids == ch_id)
                        amp = amplitudes[mask]
                        if amp.size == 0:
                            continue
                        peak_index = int(np.argmax(np.abs(amp)))
                        peak_value = float(amp[peak_index])
                        cls.summary_rows.append(
                            {
                                "experiment_id": config.experiment_id,
                                "scene_name": config.scene_name,
                                "target_distance_m": config.target_distance_m,
                                "tx_id": float(tx_id),
                                "rx_id": float(rx_id),
                                "channel_id": float(ch_id),
                                "num_elements": int(amp.size),
                                "amp_min": float(np.min(amp)),
                                "amp_max": float(np.max(amp)),
                                "amp_mean": float(np.mean(amp)),
                                "amp_std": float(np.std(amp)),
                                "peak_index": peak_index,
                                "peak_value": peak_value,
                            }
                        )

            cls.data_received = True
            print(
                f"[{config.experiment_id}] data received at frame {self.frame_count}; "
                f"elements={gmo.numElements}; amplitude=[{amplitudes.min():.6f}, {amplitudes.max():.6f}]"
            )
            break

        self.frame_count += 1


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


def write_csv(path: Path, rows: list[dict[str, float | int | str]]) -> None:
    fieldnames = [
        "experiment_id",
        "scene_name",
        "target_distance_m",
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
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    output_root = ensure_dir(args.output_root)
    scene_root = ensure_dir(args.scene_root)
    AcousticSummaryWriter.reset_rows()
    rep.WriterRegistry.register(AcousticSummaryWriter)

    timeline = omni.timeline.get_timeline_interface()
    all_rows: list[dict[str, float | int | str]] = []
    run_start = time.perf_counter()

    for distance in args.distances:
        config = ExperimentConfig(
            experiment_id=f"exp1_distance_{distance:g}m",
            scene_name="shoebox_room_4x3x2p8",
            room_dim=ROOM_DIM,
            sensor_position=SENSOR_POSITION,
            target_distance_m=distance,
            frames=args.frames,
        )
        print(f"Running {config.experiment_id}")
        omni.usd.get_context().new_stage()
        simulation_app.update()
        _acoustic, sensor = create_case(config)
        AcousticSummaryWriter.begin_case(config)
        sensor.attach_writer("AcousticSummaryWriter")
        timeline.play()
        for _frame in range(config.frames):
            simulation_app.update()
            if AcousticSummaryWriter.data_received:
                break
        timeline.stop()

        stage = omni.usd.get_context().get_stage()
        stage.Export(str(scene_root / f"{config.experiment_id}.usda"))
        case_rows = [row for row in AcousticSummaryWriter.summary_rows if row["experiment_id"] == config.experiment_id]
        write_csv(output_root / f"{config.experiment_id}.csv", case_rows)
        all_rows.extend(case_rows)

    write_csv(output_root / "experiment_1_room_geometry_summary.csv", all_rows)
    elapsed_s = time.perf_counter() - run_start
    print(f"Experiment 1 complete: rows={len(all_rows)}, elapsed_s={elapsed_s:.3f}")
    simulation_app.close()


if __name__ == "__main__":
    main()
