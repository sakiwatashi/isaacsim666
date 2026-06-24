"""Single-process RTX Acoustic raw GMO capture for repeatability runs.

This script is intentionally one distance/run per Isaac Sim Python process.
Do not wrap multiple distances or repeat IDs inside one process unless RTX
Acoustic render product teardown has been independently validated.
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
    batch_id: str
    experiment_id: str
    run_id: str
    scene_name: str
    room_dim: tuple[float, float, float]
    sensor_position: tuple[float, float, float]
    target_distance_m: float
    center_frequency_hz: float
    frames: int


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="RTX Acoustic repeatability raw GMO capture.")
    parser.add_argument("--distance", type=float, required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--batch-id", default="repeatability_v1")
    parser.add_argument("--frames", type=int, default=30)
    parser.add_argument("--center-frequency-hz", type=float, default=40000.0)
    parser.add_argument(
        "--output-root",
        default="/workspace/isaac_acoustic_research/outputs/repeatability_raw_gmo",
    )
    parser.add_argument(
        "--scene-root",
        default="/workspace/isaac_acoustic_research/scenes/repeatability_raw_gmo",
    )
    parser.add_argument("--overwrite", action="store_true")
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
    "batch_id",
    "experiment_id",
    "run_id",
    "scene_name",
    "frame_id",
    "target_distance_m",
    "transmitter_id",
    "receiver_id",
    "channel_id",
    "signal_way_index",
    "sample_index",
    "raw_index",
    "amplitude",
    "time_offset_ns",
    "sample_duration_ns",
    "physical_time_s",
    "frame_start_timestamp_ns",
    "frame_end_timestamp_ns",
    "frame_duration_ns",
    "timestamp_ns",
    "num_elements",
    "num_sgws",
    "num_samples_per_sgw",
    "gmo_modality",
    "elements_coords_type",
    "flags",
    "gmo_parse_success",
    "gmo_schema_valid",
    "gmo_magic_valid",
    "metadata_note",
]

SUMMARY_FIELDNAMES = [
    "batch_id",
    "experiment_id",
    "run_id",
    "scene_name",
    "frame_id",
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
    "time_offset_ns",
    "sample_duration_ns",
    "frame_start_timestamp_ns",
    "frame_end_timestamp_ns",
    "frame_duration_ns",
    "timestamp_ns",
    "gmo_modality",
    "elements_coords_type",
    "gmo_schema_valid",
    "gmo_magic_valid",
    "metadata_note",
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


def enum_name(value) -> str:
    return getattr(value, "name", str(value))


def int_or_blank(value) -> int | str:
    try:
        return int(value)
    except Exception:
        return ""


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
    Cube(
        "/World/target",
        positions=np.array((sx + config.target_distance_m, sy, sz), dtype=float),
        scales=np.array([0.3, 0.3, 0.3], dtype=float),
    )
    acoustic = Acoustic(
        "/World/acoustic",
        tick_rate=20.0,
        aux_output_level="BASIC",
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


class RepeatabilityRawGmoWriter(Writer):
    active_config: ExperimentConfig | None = None
    data_received: bool = False
    raw_rows: list[dict[str, float | int | str]] = []
    summary_rows: list[dict[str, float | int | str]] = []
    validation_rows: list[str] = []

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
        cls.validation_rows = []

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

            try:
                gmo = parse_generic_model_output_data(gmo_raw)
            except Exception as exc:
                cls.validation_rows.append(f"parse_error={type(exc).__name__}: {exc}")
                continue

            if gmo.numElements <= 0:
                continue

            config = cls.active_config
            n = int(gmo.numElements)
            tx_ids = np.ctypeslib.as_array(gmo.x, shape=(n,))
            rx_ids = np.ctypeslib.as_array(gmo.y, shape=(n,))
            ch_ids = np.ctypeslib.as_array(gmo.z, shape=(n,))
            amplitudes = np.ctypeslib.as_array(gmo.scalar, shape=(n,))
            time_offsets = np.ctypeslib.as_array(gmo.timeOffsetNs, shape=(n,))
            flags = np.ctypeslib.as_array(gmo.flags, shape=(n,)) if hasattr(gmo, "flags") else np.full(n, "")

            num_sgws = int_or_blank(getattr(gmo, "numSgws", ""))
            num_samples_per_sgw = int_or_blank(getattr(gmo, "numSamplesPerSgw", ""))
            frame_start_ns = int_or_blank(getattr(getattr(gmo, "frameStart", None), "timestampNs", ""))
            frame_end_ns = int_or_blank(getattr(getattr(gmo, "frameEnd", None), "timestampNs", ""))
            frame_duration_ns = (
                frame_end_ns - frame_start_ns if isinstance(frame_start_ns, int) and isinstance(frame_end_ns, int) else ""
            )
            timestamp_ns = int_or_blank(getattr(gmo, "timestampNs", ""))
            modality = enum_name(getattr(gmo, "modality", ""))
            coords_type = enum_name(getattr(gmo, "elementsCoordsType", ""))
            schema_valid = bool(
                n > 0
                and np.all(np.isfinite(amplitudes))
                and (not isinstance(num_samples_per_sgw, int) or num_samples_per_sgw > 0)
            )
            metadata_note = (
                "timeOffsetNs is the signal-way offset reported by GMO; "
                "sample_duration_ns and physical_time_s unavailable until sample timing is verified"
            )

            if not isinstance(num_samples_per_sgw, int) or num_samples_per_sgw <= 0:
                num_samples_per_sgw = n
            if not isinstance(num_sgws, int) or num_sgws <= 0:
                num_sgws = n // num_samples_per_sgw

            for signal_way_index in range(num_sgws):
                start_index = signal_way_index * num_samples_per_sgw
                end_index = min(start_index + num_samples_per_sgw, n)
                if start_index >= n or end_index <= start_index:
                    continue
                raw_indices = np.arange(start_index, end_index)
                amp = amplitudes[start_index:end_index]
                tx_id = float(tx_ids[start_index])
                rx_id = float(rx_ids[start_index])
                ch_id = float(ch_ids[start_index])

                for sample_index, raw_index in enumerate(raw_indices.tolist()):
                    cls.raw_rows.append(
                        {
                            "batch_id": config.batch_id,
                            "experiment_id": config.experiment_id,
                            "run_id": config.run_id,
                            "scene_name": config.scene_name,
                            "frame_id": self.frame_count,
                            "target_distance_m": config.target_distance_m,
                            "transmitter_id": tx_id,
                            "receiver_id": rx_id,
                            "channel_id": ch_id,
                            "signal_way_index": signal_way_index,
                            "sample_index": sample_index,
                            "raw_index": int(raw_index),
                            "amplitude": float(amplitudes[raw_index]),
                            "time_offset_ns": int(time_offsets[start_index]),
                            "sample_duration_ns": "",
                            "physical_time_s": "",
                            "frame_start_timestamp_ns": frame_start_ns,
                            "frame_end_timestamp_ns": frame_end_ns,
                            "frame_duration_ns": frame_duration_ns,
                            "timestamp_ns": timestamp_ns,
                            "num_elements": n,
                            "num_sgws": num_sgws,
                            "num_samples_per_sgw": num_samples_per_sgw,
                            "gmo_modality": modality,
                            "elements_coords_type": coords_type,
                            "flags": int(flags[raw_index]) if str(flags[raw_index]) != "" else "",
                            "gmo_parse_success": True,
                            "gmo_schema_valid": schema_valid,
                            "gmo_magic_valid": "",
                            "metadata_note": metadata_note,
                        }
                    )

                peak_index = int(np.argmax(amp))
                abs_peak_index = int(np.argmax(np.abs(amp)))
                cls.summary_rows.append(
                    {
                        "batch_id": config.batch_id,
                        "experiment_id": config.experiment_id,
                        "run_id": config.run_id,
                        "scene_name": config.scene_name,
                        "frame_id": self.frame_count,
                        "target_distance_m": config.target_distance_m,
                        "transmitter_id": tx_id,
                        "receiver_id": rx_id,
                        "channel_id": ch_id,
                        "signal_way_index": signal_way_index,
                        "num_samples": int(amp.size),
                        "num_elements": n,
                        "num_sgws": num_sgws,
                        "num_samples_per_sgw": num_samples_per_sgw,
                        "amp_min": float(np.min(amp)),
                        "amp_max": float(np.max(amp)),
                        "amp_mean": float(np.mean(amp)),
                        "amp_std": float(np.std(amp)),
                        "peak_index": peak_index,
                        "peak_value": float(amp[peak_index]),
                        "abs_peak_index": abs_peak_index,
                        "abs_peak_value": float(amp[abs_peak_index]),
                        "first_valid_index": 0,
                        "time_offset_ns": int(time_offsets[start_index]),
                        "sample_duration_ns": "",
                        "frame_start_timestamp_ns": frame_start_ns,
                        "frame_end_timestamp_ns": frame_end_ns,
                        "frame_duration_ns": frame_duration_ns,
                        "timestamp_ns": timestamp_ns,
                        "gmo_modality": modality,
                        "elements_coords_type": coords_type,
                        "gmo_schema_valid": schema_valid,
                        "gmo_magic_valid": "",
                        "metadata_note": metadata_note,
                    }
                )

            cls.data_received = True
            print(
                f"[{config.batch_id}/{config.experiment_id}/{config.run_id}] "
                f"data received at frame {self.frame_count}; elements={n}; "
                f"numSgws={num_sgws}; numSamplesPerSgw={num_samples_per_sgw}; "
                f"amplitude=[{amplitudes.min():.6f}, {amplitudes.max():.6f}]"
            )
            break

        self.frame_count += 1


def make_paths(output_root: Path, scene_root: Path, config: ExperimentConfig) -> dict[str, Path]:
    stem = f"{config.experiment_id}_{config.run_id}"
    return {
        "raw": output_root / "raw" / f"{stem}_raw.csv",
        "summary": output_root / "summary" / f"{stem}_summary.csv",
        "scene": scene_root / f"{stem}.usda",
    }


def main() -> None:
    config = ExperimentConfig(
        batch_id=args.batch_id,
        experiment_id=f"exp1_distance_{args.distance:g}m",
        run_id=args.run_id,
        scene_name="shoebox_room_4x3x2p8",
        room_dim=ROOM_DIM,
        sensor_position=SENSOR_POSITION,
        target_distance_m=args.distance,
        center_frequency_hz=args.center_frequency_hz,
        frames=args.frames,
    )
    output_root = ensure_dir(args.output_root)
    scene_root = ensure_dir(args.scene_root)
    ensure_dir(output_root / "raw")
    ensure_dir(output_root / "summary")
    paths = make_paths(output_root, scene_root, config)
    for path in paths.values():
        if path.exists() and not args.overwrite:
            raise SystemExit(f"Refusing to overwrite existing file: {path}")

    rep.WriterRegistry.register(RepeatabilityRawGmoWriter)
    omni.usd.get_context().new_stage()
    simulation_app.update()
    _acoustic, sensor = create_case(config)
    RepeatabilityRawGmoWriter.begin_case(config)
    sensor.attach_writer("RepeatabilityRawGmoWriter")

    timeline = omni.timeline.get_timeline_interface()
    timeline.play()
    start = time.perf_counter()
    for _frame in range(config.frames):
        simulation_app.update()
        if RepeatabilityRawGmoWriter.data_received:
            break
    timeline.stop()

    if not RepeatabilityRawGmoWriter.data_received:
        simulation_app.close()
        raise SystemExit(f"No GenericModelOutput data received after {config.frames} frames.")

    stage = omni.usd.get_context().get_stage()
    stage.Export(str(paths["scene"]))
    write_csv(paths["raw"], RAW_FIELDNAMES, RepeatabilityRawGmoWriter.raw_rows)
    write_csv(paths["summary"], SUMMARY_FIELDNAMES, RepeatabilityRawGmoWriter.summary_rows)
    print(f"Wrote {paths['raw']}")
    print(f"Wrote {paths['summary']}")
    print(f"Wrote {paths['scene']}")
    print(f"Elapsed seconds: {time.perf_counter() - start:.3f}")
    simulation_app.close()


if __name__ == "__main__":
    main()
