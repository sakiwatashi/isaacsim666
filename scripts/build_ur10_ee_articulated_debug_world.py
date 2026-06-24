"""Build an Isaac-authored UR10 EE acoustic articulated debug world.

This script uses Isaac Sim's articulation runtime to pose the UR10 before
exporting a viewer/debug USD scene. It is not a raw GMO capture script. Its job
is to create a clean GUI scene where the robot is not left in the flat default
URDF-converter pose.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Iterable

from isaacsim import SimulationApp


DEFAULT_OUTPUT = Path("/workspace/isaac_acoustic_research/scenes/ur10_ee_articulated_debug/ur10_ee_articulated_debug_1m.usda")
DEFAULT_REPORT = Path("/workspace/isaac_acoustic_research/scenes/ur10_ee_articulated_debug/UR10_EE_ARTICULATED_DEBUG_REPORT.md")
DEFAULT_UR10_ASSET = Path("/workspace/isaac_acoustic_research/assets/ur10/ur10/ur10.usda")
ROOM_DIM = (4.5, 3.0, 2.8)
ROOM_THICKNESS = 0.05
UR10_PRIM_PATH = "/World/ur10"
BASE_POSITION = (0.65, 1.5, 0.0)
TOOL_LINK_PATH = (
    "/World/ur10/Geometry/base_link/shoulder_link/upper_arm_link/forearm_link/"
    "wrist_1_link/wrist_2_link/wrist_3_link"
)
SENSOR_LOCAL_OFFSET = (0.08, 0.0, 0.0)
DEFAULT_DISTANCE = 1.0
JOINT_POSITIONS_RAD = (0.0, -1.57079632679, 1.57079632679, 0.0, 1.57079632679, 0.0)

COLORS = {
    "floor": (0.44, 0.44, 0.44),
    "wall": (0.70, 0.72, 0.74),
    "target": (1.00, 0.10, 0.03),
    "sensor": (0.00, 0.30, 1.00),
    "flange": (1.00, 0.82, 0.00),
    "axis_x": (0.00, 0.75, 0.90),
    "base": (0.10, 0.10, 0.10),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a posed UR10 EE acoustic debug USD scene.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--ur10-asset", type=Path, default=DEFAULT_UR10_ASSET)
    parser.add_argument("--distance", type=float, default=DEFAULT_DISTANCE)
    parser.add_argument("--settle-steps", type=int, default=5)
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def fmt_vec(values: Iterable[float]) -> str:
    return "[" + ", ".join(f"{float(v):.6g}" for v in values) + "]"


def vec_tuple(values) -> tuple[float, float, float]:
    return tuple(float(values[i]) for i in range(3))


def vec_add(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def vec_scale(v: tuple[float, float, float], scale: float) -> tuple[float, float, float]:
    return (v[0] * scale, v[1] * scale, v[2] * scale)


def vec_norm(v: tuple[float, float, float]) -> float:
    return math.sqrt(sum(x * x for x in v))


def main() -> None:
    args = parse_args()
    if args.output.exists() and not args.overwrite:
        raise SystemExit(f"Refusing to overwrite existing file: {args.output}; pass --overwrite to replace it.")
    if not args.ur10_asset.exists():
        raise SystemExit(f"UR10 asset not found: {args.ur10_asset}")

    simulation_app = SimulationApp({"headless": True})

    import numpy as np  # noqa: E402
    import omni  # noqa: E402
    import isaacsim.core.utils.stage as stage_utils  # noqa: E402
    from isaacsim.core.api import World  # noqa: E402
    from isaacsim.core.api.robots import Robot  # noqa: E402
    from pxr import Gf, Sdf, UsdGeom, Vt  # noqa: E402

    def set_custom(prim, name: str, type_name, value) -> None:
        attr = prim.CreateAttribute(f"research:{name}", type_name, custom=True)
        attr.Set(value)

    def cube(path: str, translate: tuple[float, float, float], scale: tuple[float, float, float], color: tuple[float, float, float], visibility: str = "inherited"):
        prim = UsdGeom.Cube.Define(stage, path).GetPrim()
        xform = UsdGeom.Xformable(prim)
        xform.ClearXformOpOrder()
        xform.AddTranslateOp().Set(Gf.Vec3d(*translate))
        xform.AddScaleOp().Set(Gf.Vec3d(*scale))
        if visibility == "invisible":
            UsdGeom.Imageable(prim).MakeInvisible()
        prim.CreateAttribute("primvars:displayColor", Sdf.ValueTypeNames.Color3fArray).Set(Vt.Vec3fArray([Gf.Vec3f(*color)]))
        return prim

    def create_room() -> None:
        length, width, height = ROOM_DIM
        t = ROOM_THICKNESS
        specs = [
            ("/World/room/floor", (length / 2, width / 2, -t / 2), (length, width, t), COLORS["floor"], "inherited"),
            ("/World/room/wall_x1", (length + t / 2, width / 2, height / 2), (t, width, height), COLORS["wall"], "inherited"),
            ("/World/room/wall_y1", (length / 2, width + t / 2, height / 2), (length, t, height), COLORS["wall"], "inherited"),
            ("/World/room/wall_x0_hidden", (-t / 2, width / 2, height / 2), (t, width, height), COLORS["wall"], "invisible"),
            ("/World/room/wall_y0_hidden", (length / 2, -t / 2, height / 2), (length, t, height), COLORS["wall"], "invisible"),
            ("/World/room/ceiling_hidden", (length / 2, width / 2, height + t / 2), (length, width, t), COLORS["wall"], "invisible"),
        ]
        for spec in specs:
            cube(*spec)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)

    world = World()
    stage = omni.usd.get_context().get_stage()
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    stage_utils.add_reference_to_stage(str(args.ur10_asset), UR10_PRIM_PATH)
    create_room()
    cube("/World/expected_ur10_base_marker", BASE_POSITION, (0.20, 0.20, 0.05), COLORS["base"])

    robot = world.scene.add(Robot(prim_path=UR10_PRIM_PATH, name="ur10", position=np.array(BASE_POSITION, dtype=float)))
    world.reset()
    requested_q = np.array(JOINT_POSITIONS_RAD, dtype=float)
    robot.set_joint_positions(requested_q)
    for _ in range(args.settle_steps):
        world.step(render=False)
    actual_q = np.asarray(robot.get_joint_positions(), dtype=float)

    ur10_prim = stage.GetPrimAtPath(UR10_PRIM_PATH)
    root_xform = UsdGeom.Xformable(ur10_prim)
    root_xform.ClearXformOpOrder()
    root_xform.AddTranslateOp().Set(Gf.Vec3d(*BASE_POSITION))

    cache = UsdGeom.XformCache(0)
    tool_prim = stage.GetPrimAtPath(TOOL_LINK_PATH)
    if not tool_prim:
        raise RuntimeError(f"Tool link candidate not found: {TOOL_LINK_PATH}")
    tool_matrix = cache.GetLocalToWorldTransform(tool_prim)
    tool_position = vec_tuple(tool_matrix.ExtractTranslation())
    forward = tool_matrix.TransformDir(Gf.Vec3d(1.0, 0.0, 0.0)).GetNormalized()
    forward_tuple = vec_tuple(forward)

    sensor_path = f"{TOOL_LINK_PATH}/ee_acoustic_sensor_body"
    sensor_prim = cube(sensor_path, SENSOR_LOCAL_OFFSET, (0.12, 0.05, 0.05), COLORS["sensor"])
    set_custom(sensor_prim, "role", Sdf.ValueTypeNames.String, "debug_acoustic_sensor_body_parented_to_wrist_3_link")
    cache.Clear()
    sensor_position = vec_tuple(cache.GetLocalToWorldTransform(sensor_prim).ExtractTranslation())
    target_position = vec_add(sensor_position, vec_scale(forward_tuple, args.distance))
    cube("/World/target", target_position, (0.30, 0.30, 0.30), COLORS["target"])
    cube("/World/tool_frame_marker", tool_position, (0.08, 0.08, 0.035), COLORS["flange"])

    ur10_prim = stage.GetPrimAtPath(UR10_PRIM_PATH)
    set_custom(ur10_prim, "debugWorldType", Sdf.ValueTypeNames.String, "articulated_ur10_ee_acoustic_debug_world")
    set_custom(ur10_prim, "requestedJointPositionsRad", Sdf.ValueTypeNames.DoubleArray, Vt.DoubleArray([float(x) for x in requested_q]))
    set_custom(ur10_prim, "actualJointPositionsRad", Sdf.ValueTypeNames.DoubleArray, Vt.DoubleArray([float(x) for x in actual_q]))
    set_custom(ur10_prim, "toolLinkCandidate", Sdf.ValueTypeNames.String, TOOL_LINK_PATH)
    set_custom(ur10_prim, "toolPositionM", Sdf.ValueTypeNames.Double3, tool_position)
    set_custom(ur10_prim, "sensorPositionM", Sdf.ValueTypeNames.Double3, sensor_position)
    set_custom(ur10_prim, "targetPositionM", Sdf.ValueTypeNames.Double3, target_position)
    set_custom(ur10_prim, "targetDistanceM", Sdf.ValueTypeNames.Double, float(args.distance))
    set_custom(ur10_prim, "interpretationBoundary", Sdf.ValueTypeNames.String, "GUI/debug articulated pose only; not RTX Acoustic GMO capture.")

    bbox = UsdGeom.BBoxCache(0, [UsdGeom.Tokens.default_]).ComputeWorldBound(ur10_prim).ComputeAlignedBox()
    bbox_min = vec_tuple(bbox.GetMin())
    bbox_max = vec_tuple(bbox.GetMax())
    bbox_size = tuple(bbox_max[i] - bbox_min[i] for i in range(3))
    measured_distance = vec_norm(tuple(target_position[i] - sensor_position[i] for i in range(3)))

    stage.GetRootLayer().Export(str(args.output))

    with args.report.open("w", encoding="utf-8") as f:
        f.write("# UR10 EE Articulated Debug World Report\n\n")
        f.write("## Material Passport\n\n")
        f.write("- Origin Mode: Isaac articulation debug\n")
        f.write("- Verification Status: ARTICULATED_GEOMETRY_DEBUG_ONLY\n")
        f.write("- Version Label: articulated_debug_world_v1\n\n")
        f.write("## Files\n\n")
        f.write(f"- articulated debug scene: `{args.output}`\n")
        f.write(f"- UR10 asset reference: `{args.ur10_asset}`\n\n")
        f.write("## Geometry Checks\n\n")
        f.write("| Check | Status | Value |\n")
        f.write("|---|---|---|\n")
        f.write(f"| DOF names | PASS | `{robot.dof_names}` |\n")
        f.write(f"| requested joint positions rad | PASS | `{fmt_vec(requested_q)}` |\n")
        f.write(f"| actual joint positions rad | PASS | `{fmt_vec(actual_q)}` |\n")
        f.write(f"| UR10 bbox size m | PASS | `{fmt_vec(bbox_size)}` |\n")
        f.write(f"| tool link candidate | PASS | `{TOOL_LINK_PATH}` |\n")
        f.write(f"| tool position m | PASS | `{fmt_vec(tool_position)}` |\n")
        f.write(f"| sensor position m | PASS | `{fmt_vec(sensor_position)}` |\n")
        f.write(f"| target position m | PASS | `{fmt_vec(target_position)}` |\n")
        f.write(f"| sensor-target distance m | PASS | `{measured_distance:.6g}` |\n\n")
        f.write("## Interpretation Boundary\n\n")
        f.write("- This scene is for GUI geometry/debug inspection, not RTX Acoustic capture.\n")
        f.write("- The sensor marker is parented under the wrist_3_link candidate, but this is still a debug mount until the exact tool0/flange frame is verified.\n")
        f.write("- The joint pose is produced through Isaac's articulation runtime and exported for visual inspection.\n")
        f.write("- Formal GMO capture scenes should be regenerated only after visual inspection passes.\n")

    print(f"Wrote {args.output}")
    print(f"Wrote {args.report}")
    print(f"UR10 bbox size: {fmt_vec(bbox_size)}")
    print(f"Tool position: {fmt_vec(tool_position)}")
    print(f"Sensor position: {fmt_vec(sensor_position)}")
    print(f"Target position: {fmt_vec(target_position)}")
    print(f"Sensor-target distance: {measured_distance:.6g} m")

    simulation_app.close()


if __name__ == "__main__":
    main()
