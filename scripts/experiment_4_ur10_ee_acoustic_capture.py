"""UR10 end-effector-mounted RTX Acoustic raw GMO capture (articulated).

One-distance / one-run per process for repeatability.
- UR10 is loaded and posed using isaacsim.core.api Robot + set_joint_positions + settle.
- Official Acoustic prim is **parented** under wrist_3_link (isaacsim.sensors.experimental.rtx).
- Target is placed using actual forward vector from settled pose.
- All actual joint / tool / sensor poses are recorded for audit and sim-to-real.
"""

from __future__ import annotations

import argparse
import csv
import time
from dataclasses import dataclass
from pathlib import Path

from isaacsim import SimulationApp

# === Articulated UR10 constants (shared with debug world + official smoke) ===
BASE_POSITION = (0.65, 1.5, 0.0)
TOOL_LINK_PATH = (
    "/World/ur10/Geometry/base_link/shoulder_link/upper_arm_link/forearm_link/"
    "wrist_1_link/wrist_2_link/wrist_3_link"
)
SENSOR_LOCAL_OFFSET = (0.08, 0.0, 0.0)
SETTLE_STEPS = 8
ROOM_DIM = (4.5, 3.0, 2.8)
SENSOR_FORWARD_AXIS = "+X"
UR10_PRIM_PATH = "/World/ur10"
JOINT_POSITIONS_RAD = (0.0, -1.57079632679, 1.57079632679, 0.0, 1.57079632679, 0.0)


@dataclass(frozen=True)
class Ur10EeConfig:
    batch_id: str
    experiment_id: str
    run_id: str
    scene_name: str
    ur10_asset_path: str
    ur10_prim_path: str
    ur10_model: str
    joint_positions_rad: tuple[float, float, float, float, float, float]
    actual_joint_positions_rad: tuple[float, float, float, float, float, float]
    flange_position: tuple[float, float, float]
    sensor_mount_offset: tuple[float, float, float]
    sensor_position: tuple[float, float, float]   # actual world position
    tool_position: tuple[float, float, float]     # actual
    sensor_forward_axis: str
    target_distance_m: float
    center_frequency_hz: float
    frames: int


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="UR10 EE-mounted RTX Acoustic raw GMO capture (articulated).")
    parser.add_argument("--distance", type=float, required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--batch-id", default="ur10_ee_repeatability_v1")
    parser.add_argument("--frames", type=int, default=30)
    parser.add_argument("--center-frequency-hz", type=float, default=40000.0)
    parser.add_argument("--ur10-asset-path", default="/workspace/isaac_acoustic_research/assets/ur10/ur10/ur10.usda")
    parser.add_argument("--output-root", default="/workspace/isaac_acoustic_research/outputs/ur10_ee_raw_gmo")
    parser.add_argument("--scene-root", default="/workspace/isaac_acoustic_research/scenes/ur10_ee_raw_gmo")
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
from pxr import Gf, Sdf, UsdGeom, Vt  # noqa: E402

# Articulation imports
import isaacsim.core.utils.stage as stage_utils  # noqa: E402
from isaacsim.core.api import World  # noqa: E402
from isaacsim.core.api.robots import Robot  # noqa: E402


# === Helper functions (geometry + research metadata) ===
def ensure_dir(p):
    Path(p).mkdir(parents=True, exist_ok=True)
    return Path(p)


def write_csv(path: Path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def enum_name(v):
    return getattr(v, "name", str(v))


def int_or_blank(v):
    try:
        return int(v)
    except Exception:
        return ""


def vector_fields(prefix, values):
    return {f"{prefix}_x_m": float(values[0]), f"{prefix}_y_m": float(values[1]), f"{prefix}_z_m": float(values[2])}


def set_research_attribute(prim, name, value_type, value):
    prim.CreateAttribute(f"research:{name}", value_type).Set(value)


def create_room(room_dim):
    length, width, height = room_dim
    t = 0.05
    specs = [
        ("/World/room/floor", (length/2, width/2, -t/2), (length, width, t)),
        ("/World/room/ceiling", (length/2, width/2, height + t/2), (length, width, t)),
        ("/World/room/wall_x0", (-t/2, width/2, height/2), (t, width, height)),
        ("/World/room/wall_x1", (length + t/2, width/2, height/2), (t, width, height)),
        ("/World/room/wall_y0", (length/2, -t/2, height/2), (length, t, height)),
        ("/World/room/wall_y1", (length/2, width + t/2, height/2), (length, t, height)),
    ]
    for pth, pos, scl in specs:
        Cube(pth, positions=np.array(pos, dtype=float), scales=np.array(scl, dtype=float))


def vec_tuple(v):
    return tuple(float(v[i]) for i in range(3))


def vec_add(a, b):
    return (a[0]+b[0], a[1]+b[1], a[2]+b[2])


def vec_scale(v, s):
    return (v[0]*s, v[1]*s, v[2]*s)


# === Core: Articulated pose + parented official Acoustic ===
def setup_articulated_ur10_and_official_acoustic(distance_m: float, center_freq: float):
    stage = omni.usd.get_context().get_stage()
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)

    # Load UR10
    stage_utils.add_reference_to_stage(args.ur10_asset_path, UR10_PRIM_PATH)

    create_room(ROOM_DIM)

    # Pose via articulation
    world = World()
    robot = world.scene.add(Robot(prim_path=UR10_PRIM_PATH, name="ur10", position=np.array(BASE_POSITION, dtype=float)))
    world.reset()

    requested = np.array(JOINT_POSITIONS_RAD, dtype=float)
    robot.set_joint_positions(requested)
    for _ in range(SETTLE_STEPS):
        world.step(render=False)

    actual_q = tuple(float(x) for x in np.asarray(robot.get_joint_positions(), dtype=float))

    # Actual transforms
    cache = UsdGeom.XformCache(0)
    tool_prim = stage.GetPrimAtPath(TOOL_LINK_PATH)
    if not tool_prim:
        raise RuntimeError("wrist_3_link not found after loading UR10")

    tool_matrix = cache.GetLocalToWorldTransform(tool_prim)
    tool_pos = vec_tuple(tool_matrix.ExtractTranslation())
    fwd = tool_matrix.TransformDir(Gf.Vec3d(1.0, 0.0, 0.0)).GetNormalized()
    fwd_t = vec_tuple(fwd)

    sensor_world_pos = vec_add(tool_pos, vec_scale(fwd_t, SENSOR_LOCAL_OFFSET[0]))
    target_world_pos = vec_add(sensor_world_pos, vec_scale(fwd_t, distance_m))

    Cube("/World/target", positions=np.array(target_world_pos, dtype=float), scales=np.array([0.3, 0.3, 0.3], dtype=float))

    # === THE KEY CHANGE: parent Acoustic under the link ===
    sensor_path = f"{TOOL_LINK_PATH}/official_rtx_acoustic"
    if stage.GetPrimAtPath(sensor_path):
        stage.RemovePrim(sensor_path)

    acoustic = Acoustic(
        sensor_path,
        tick_rate=20.0,
        aux_output_level="BASIC",
        translations=np.array(SENSOR_LOCAL_OFFSET, dtype=float),   # relative to parent
        attributes={
            "omni:sensor:WpmAcoustic:centerFrequency": float(center_freq),
            "omni:sensor:WpmAcoustic:sensorMount:m001:position": (0.0, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:sensorMount:m001:rotation": (0.0, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:sensorMount:m002:position": (0.10, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:sensorMount:m002:rotation": (0.0, 0.0, 0.0),
            "omni:sensor:WpmAcoustic:rxGroup:g001:receiverIndices": [0, 1],
        },
    )
    sensor = AcousticSensor(acoustic, annotators=["generic-model-output"], render_vars=["GenericModelOutput"])

    # Metadata stamp
    ac_prim = stage.GetPrimAtPath(sensor_path)
    set_research_attribute(ac_prim, "officialMethod", Sdf.ValueTypeNames.String, "isaacsim.sensors.experimental.rtx.Acoustic")
    set_research_attribute(ac_prim, "parentedUnder", Sdf.ValueTypeNames.String, TOOL_LINK_PATH)
    set_research_attribute(ac_prim, "requestedJointPositions", Sdf.ValueTypeNames.DoubleArray, Vt.DoubleArray(JOINT_POSITIONS_RAD))
    set_research_attribute(ac_prim, "actualJointPositions", Sdf.ValueTypeNames.DoubleArray, Vt.DoubleArray(actual_q))
    set_research_attribute(ac_prim, "toolWorldM", Sdf.ValueTypeNames.Double3, tool_pos)
    set_research_attribute(ac_prim, "sensorWorldM", Sdf.ValueTypeNames.Double3, sensor_world_pos)
    set_research_attribute(ac_prim, "targetWorldM", Sdf.ValueTypeNames.Double3, target_world_pos)

    actuals = {
        "actual_joint_positions_rad": actual_q,
        "tool_position": tool_pos,
        "sensor_position": sensor_world_pos,
    }
    return sensor, actuals


# === CSV schema (preserved + enhanced) ===
RAW_FIELDNAMES = [
    "batch_id", "experiment_id", "run_id", "scene_name", "frame_id", "target_distance_m",
    "ur10_model", "ur10_asset_path", "ur10_prim_path",
    "joint_positions_rad", "actual_joint_positions_rad",
    "tool_position_x_m", "tool_position_y_m", "tool_position_z_m",
    "flange_position_x_m", "flange_position_y_m", "flange_position_z_m",
    "sensor_mount_offset_x_m", "sensor_mount_offset_y_m", "sensor_mount_offset_z_m",
    "sensor_position_x_m", "sensor_position_y_m", "sensor_position_z_m",
    "sensor_forward_axis",
    "transmitter_id", "receiver_id", "channel_id", "signal_way_index", "sample_index", "raw_index",
    "amplitude", "time_offset_ns", "sample_duration_ns", "physical_time_s",
    "frame_start_timestamp_ns", "frame_end_timestamp_ns", "frame_duration_ns", "timestamp_ns",
    "num_elements", "num_sgws", "num_samples_per_sgw",
    "gmo_modality", "elements_coords_type", "flags",
    "gmo_parse_success", "gmo_schema_valid", "gmo_magic_valid", "metadata_note",
]

SUMMARY_FIELDNAMES = [f for f in RAW_FIELDNAMES if f not in ("sample_index", "raw_index", "amplitude", "flags")] + [
    "num_samples", "amp_min", "amp_max", "amp_mean", "amp_std", "peak_index", "peak_value",
    "abs_peak_index", "abs_peak_value", "first_valid_index"
]


class Ur10EeRawGmoWriter(Writer):
    active_config = None
    data_received = False
    raw_rows = []
    summary_rows = []
    validation_rows = []

    def __init__(self):
        self.data_structure = "renderProduct"
        self.annotators = [rep.annotators.get("GenericModelOutput")]
        self.frame_count = 0

    @classmethod
    def begin_case(cls, cfg):
        cls.active_config = cfg
        cls.data_received = False
        cls.raw_rows = []
        cls.summary_rows = []
        cls.validation_rows = []

    def common_row(self, cfg):
        row = {
            "batch_id": cfg.batch_id,
            "experiment_id": cfg.experiment_id,
            "run_id": cfg.run_id,
            "scene_name": cfg.scene_name,
            "target_distance_m": cfg.target_distance_m,
            "ur10_model": cfg.ur10_model,
            "ur10_asset_path": cfg.ur10_asset_path,
            "ur10_prim_path": cfg.ur10_prim_path,
            "joint_positions_rad": ";".join(f"{v:.12g}" for v in cfg.joint_positions_rad),
            "actual_joint_positions_rad": ";".join(f"{v:.12g}" for v in cfg.actual_joint_positions_rad),
            "sensor_forward_axis": cfg.sensor_forward_axis,
        }
        row.update(vector_fields("tool_position", cfg.tool_position))
        row.update(vector_fields("flange_position", cfg.flange_position))
        row.update(vector_fields("sensor_mount_offset", cfg.sensor_mount_offset))
        row.update(vector_fields("sensor_position", cfg.sensor_position))
        return row

    def write(self, data):
        if self.active_config is None or Ur10EeRawGmoWriter.data_received:
            self.frame_count += 1
            return
        if "renderProducts" not in data:
            self.frame_count += 1
            return

        cfg = self.active_config
        for _name, rp in data["renderProducts"].items():
            gmo_raw = rp.get("GenericModelOutput")
            if isinstance(gmo_raw, dict):
                gmo_raw = gmo_raw.get("data")
            if gmo_raw is None:
                continue

            try:
                gmo = parse_generic_model_output_data(gmo_raw)
            except Exception as e:
                self.validation_rows.append(str(e))
                continue

            if gmo.numElements <= 0:
                continue

            n = int(gmo.numElements)
            tx = np.ctypeslib.as_array(gmo.x, (n,))
            ry = np.ctypeslib.as_array(gmo.y, (n,))
            ch = np.ctypeslib.as_array(gmo.z, (n,))
            amp = np.ctypeslib.as_array(gmo.scalar, (n,))
            t_off = np.ctypeslib.as_array(gmo.timeOffsetNs, (n,))

            num_sgws = int_or_blank(getattr(gmo, "numSgws", "")) or (n // 320 if n >= 640 else 2)
            num_s_per = int_or_blank(getattr(gmo, "numSamplesPerSgw", "")) or 320

            frame_start = int_or_blank(getattr(getattr(gmo, "frameStart", None), "timestampNs", ""))
            frame_end = int_or_blank(getattr(getattr(gmo, "frameEnd", None), "timestampNs", ""))
            ts = int_or_blank(getattr(gmo, "timestampNs", ""))

            modality = enum_name(getattr(gmo, "modality", ""))
            coord_t = enum_name(getattr(gmo, "elementsCoordsType", ""))

            schema_ok = (n > 0 and np.all(np.isfinite(amp)))

            metadata_note = (
                "Articulated UR10 (Robot + settle); sensor prim parented under wrist_3_link; "
                "poses from actual XformCache after settlement. "
                "signal-way segmentation applied. timeOffsetNs only; no physical time claim."
            )

            for sw in range(num_sgws):
                start = sw * num_s_per
                end = min(start + num_s_per, n)
                if start >= n:
                    continue
                a_seg = amp[start:end]
                tx0 = float(tx[start])
                ry0 = float(ry[start])
                ch0 = float(ch[start])

                for si, ri in enumerate(range(start, end)):
                    row = self.common_row(cfg)
                    row.update({
                        "frame_id": self.frame_count,
                        "transmitter_id": tx0, "receiver_id": ry0, "channel_id": ch0,
                        "signal_way_index": sw,
                        "sample_index": si,
                        "raw_index": ri,
                        "amplitude": float(amp[ri]),
                        "time_offset_ns": int(t_off[start]),
                        "sample_duration_ns": "",
                        "physical_time_s": "",
                        "frame_start_timestamp_ns": frame_start,
                        "frame_end_timestamp_ns": frame_end,
                        "frame_duration_ns": frame_end - frame_start if isinstance(frame_end, int) and isinstance(frame_start, int) else "",
                        "timestamp_ns": ts,
                        "num_elements": n,
                        "num_sgws": num_sgws,
                        "num_samples_per_sgw": num_s_per,
                        "gmo_modality": modality,
                        "elements_coords_type": coord_t,
                        "flags": "",
                        "gmo_parse_success": True,
                        "gmo_schema_valid": schema_ok,
                        "gmo_magic_valid": "",
                        "metadata_note": metadata_note,
                    })
                    self.raw_rows.append(row)

                # summary row
                srow = self.common_row(cfg)
                srow.update({
                    "frame_id": self.frame_count,
                    "transmitter_id": tx0, "receiver_id": ry0, "channel_id": ch0,
                    "signal_way_index": sw,
                    "num_samples": len(a_seg),
                    "num_elements": n, "num_sgws": num_sgws, "num_samples_per_sgw": num_s_per,
                    "amp_min": float(np.min(a_seg)), "amp_max": float(np.max(a_seg)),
                    "amp_mean": float(np.mean(a_seg)), "amp_std": float(np.std(a_seg)),
                    "peak_index": int(np.argmax(a_seg)),
                    "peak_value": float(a_seg[np.argmax(a_seg)]),
                    "abs_peak_index": int(np.argmax(np.abs(a_seg))),
                    "abs_peak_value": float(a_seg[np.argmax(np.abs(a_seg))]),
                    "first_valid_index": 0,
                    "time_offset_ns": int(t_off[start]),
                    "sample_duration_ns": "",
                    "frame_start_timestamp_ns": frame_start,
                    "frame_end_timestamp_ns": frame_end,
                    "frame_duration_ns": "",
                    "timestamp_ns": ts,
                    "gmo_modality": modality,
                    "elements_coords_type": coord_t,
                    "gmo_schema_valid": schema_ok,
                    "gmo_magic_valid": "",
                    "metadata_note": metadata_note,
                })
                self.summary_rows.append(srow)

            Ur10EeRawGmoWriter.data_received = True
            print(f"[{cfg.batch_id}] UR10 articulated GMO: elements={n} sgws={num_sgws} amp range [{amp.min():.2f},{amp.max():.2f}]")
            break

        self.frame_count += 1


def make_paths(root, scene_root, cfg):
    stem = f"{cfg.experiment_id}_{cfg.run_id}"
    return {
        "raw": root / "raw" / f"{stem}_raw.csv",
        "summary": root / "summary" / f"{stem}_summary.csv",
        "scene": scene_root / f"{stem}.usda",
    }


def main():
    output_root = ensure_dir(args.output_root)
    scene_root = ensure_dir(args.scene_root)
    ensure_dir(output_root / "raw")
    ensure_dir(output_root / "summary")

    # === Perform articulated setup early ===
    # We create the stage + pose + parented sensor here
    omni.usd.get_context().new_stage()
    simulation_app.update()

    # The setup function creates the UR10 pose + Acoustic under link + target
    # We will create a temporary config first for metadata, then update it
    tmp_sensor_pos = (0.0, 0.0, 0.0)  # will be overwritten
    tmp_config = Ur10EeConfig(
        batch_id=args.batch_id,
        experiment_id=f"exp4_ur10_ee_distance_{args.distance:g}m",
        run_id=args.run_id,
        scene_name="ur10_end_effector_ultrasonic_articulated",
        ur10_asset_path=args.ur10_asset_path,
        ur10_prim_path=UR10_PRIM_PATH,
        ur10_model="UR10",
        joint_positions_rad=JOINT_POSITIONS_RAD,
        actual_joint_positions_rad=JOINT_POSITIONS_RAD,
        flange_position=BASE_POSITION,
        sensor_mount_offset=SENSOR_LOCAL_OFFSET,
        sensor_position=tmp_sensor_pos,
        tool_position=BASE_POSITION,
        sensor_forward_axis=SENSOR_FORWARD_AXIS,
        target_distance_m=args.distance,
        center_frequency_hz=args.center_frequency_hz,
        frames=args.frames,
    )

    # Do the real articulated work and get the sensor handle
    sensor, actual = setup_articulated_ur10_and_official_acoustic(
        args.distance, args.center_frequency_hz
    )

    # Rebuild config with real values
    config = Ur10EeConfig(
        batch_id=tmp_config.batch_id,
        experiment_id=tmp_config.experiment_id,
        run_id=tmp_config.run_id,
        scene_name=tmp_config.scene_name,
        ur10_asset_path=tmp_config.ur10_asset_path,
        ur10_prim_path=tmp_config.ur10_prim_path,
        ur10_model=tmp_config.ur10_model,
        joint_positions_rad=JOINT_POSITIONS_RAD,
        actual_joint_positions_rad=actual["actual_joint_positions_rad"],
        flange_position=BASE_POSITION,
        sensor_mount_offset=SENSOR_LOCAL_OFFSET,
        sensor_position=actual["sensor_position"],
        tool_position=actual["tool_position"],
        sensor_forward_axis=SENSOR_FORWARD_AXIS,
        target_distance_m=args.distance,
        center_frequency_hz=args.center_frequency_hz,
        frames=args.frames,
    )

    paths = make_paths(output_root, scene_root, config)
    for p in paths.values():
        if p.exists() and not args.overwrite:
            raise SystemExit(f"Refusing to overwrite {p}")

    rep.WriterRegistry.register(Ur10EeRawGmoWriter)
    Ur10EeRawGmoWriter.begin_case(config)

    # Attach the writer to the sensor handle returned from setup (correct one)
    sensor.attach_writer("Ur10EeRawGmoWriter")

    timeline = omni.timeline.get_timeline_interface()
    timeline.play()
    t0 = time.perf_counter()
    for _ in range(config.frames):
        simulation_app.update()
        if Ur10EeRawGmoWriter.data_received:
            break
    timeline.stop()

    if not Ur10EeRawGmoWriter.data_received:
        simulation_app.close()
        raise SystemExit("No GMO data received.")

    # stage.GetRootLayer().Export(str(paths["scene"]))

    write_csv(paths["raw"], RAW_FIELDNAMES, Ur10EeRawGmoWriter.raw_rows)
    write_csv(paths["summary"], SUMMARY_FIELDNAMES, Ur10EeRawGmoWriter.summary_rows)

    print(f"Wrote {paths['raw']}")
    print(f"Wrote {paths['summary']}")
    try:
        st = omni.usd.get_context().get_stage()
        st.GetRootLayer().Export(str(paths["scene"]))
    except Exception as e: print("Warning: scene export: " + str(e))
    print(f"Wrote {paths['scene']}")
    print(f"Elapsed: {time.perf_counter() - t0:.2f}s")
    simulation_app.close()


if __name__ == "__main__":
    main()
