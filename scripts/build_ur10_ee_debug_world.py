"""Build a clean UR10 end-effector acoustic debug world.

This script creates a viewer/debug USD scene, not a data-capture scene. It is
intended to separate geometry validation from RTX Acoustic/Replicator capture.
The generated world contains a room, UR10 asset reference, expected flange and
sensor markers, target marker, and explicit metadata/checks for the intended
sensor-target geometry.
"""

from __future__ import annotations

import argparse
import math
import os
from pathlib import Path
from textwrap import dedent


DEFAULT_OUTPUT = Path("scenes/ur10_ee_debug_world/ur10_ee_debug_1m.usda")
DEFAULT_REPORT = Path("scenes/ur10_ee_debug_world/UR10_EE_DEBUG_WORLD_REPORT.md")
DEFAULT_UR10_ASSET = Path("assets/ur10/ur10/ur10.usda")
ROOM_DIM = (4.5, 3.0, 2.8)
ROOM_THICKNESS = 0.05
BASE_POSITION = (0.65, 1.5, 0.0)
EXPECTED_FLANGE_POSITION = (1.0, 1.5, 1.0)
SENSOR_OFFSET = (0.08, 0.0, 0.0)
SENSOR_FORWARD_AXIS = "+X"
DEFAULT_DISTANCE = 1.0


COLORS = {
    "floor": (0.44, 0.44, 0.44),
    "wall": (0.70, 0.72, 0.74),
    "target": (1.00, 0.10, 0.03),
    "sensor": (0.00, 0.30, 1.00),
    "flange": (1.00, 0.82, 0.00),
    "axis_x": (0.00, 0.75, 0.90),
    "axis_y": (0.10, 0.75, 0.20),
    "axis_z": (0.90, 0.20, 0.90),
    "base": (0.10, 0.10, 0.10),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build UR10 EE acoustic debug USD world.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--ur10-asset", type=Path, default=DEFAULT_UR10_ASSET)
    parser.add_argument("--distance", type=float, default=DEFAULT_DISTANCE)
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def vec_add(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def vec_sub(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def norm(v: tuple[float, float, float]) -> float:
    return math.sqrt(sum(x * x for x in v))


def fmt_vec(values: tuple[float, float, float]) -> str:
    return f"({values[0]:.9g}, {values[1]:.9g}, {values[2]:.9g})"


def fmt_arr(values: tuple[float, float, float]) -> str:
    return f"[{values[0]:.9g}, {values[1]:.9g}, {values[2]:.9g}]"


def rel_asset_path(output_path: Path, asset_path: Path) -> str:
    output_dir = output_path.resolve().parent
    return os.path.relpath(asset_path.resolve(), output_dir).replace(os.sep, "/")


def cube_block(path: str, translate: tuple[float, float, float], scale: tuple[float, float, float], color: tuple[float, float, float], extra: str = "") -> str:
    return f'''    def Cube "{path}"
    {{
        color3f[] primvars:displayColor = [{fmt_vec(color)}]
        double3 xformOp:translate = {fmt_vec(translate)}
        double3 xformOp:scale = {fmt_vec(scale)}
        uniform token[] xformOpOrder = ["xformOp:translate", "xformOp:scale"]
{extra.rstrip()}
    }}
'''


def room_blocks() -> str:
    length, width, height = ROOM_DIM
    t = ROOM_THICKNESS
    specs = [
        ("floor", (length / 2, width / 2, -t / 2), (length, width, t), COLORS["floor"], ""),
        ("wall_x1", (length + t / 2, width / 2, height / 2), (t, width, height), COLORS["wall"], ""),
        ("wall_y1", (length / 2, width + t / 2, height / 2), (length, t, height), COLORS["wall"], ""),
        (
            "wall_x0_hidden",
            (-t / 2, width / 2, height / 2),
            (t, width, height),
            COLORS["wall"],
            '        token visibility = "invisible"',
        ),
        (
            "wall_y0_hidden",
            (length / 2, -t / 2, height / 2),
            (length, t, height),
            COLORS["wall"],
            '        token visibility = "invisible"',
        ),
        (
            "ceiling_hidden",
            (length / 2, width / 2, height + t / 2),
            (length, width, t),
            COLORS["wall"],
            '        token visibility = "invisible"',
        ),
    ]
    blocks = ['    def Xform "room"\n    {\n']
    for name, translate, scale, color, extra in specs:
        blocks.append(cube_block(name, translate, scale, color, extra))
    blocks.append("    }\n")
    return "".join(blocks)


def build_usda(output_path: Path, ur10_asset_path: Path, distance: float) -> tuple[str, dict[str, object]]:
    sensor_position = vec_add(EXPECTED_FLANGE_POSITION, SENSOR_OFFSET)
    target_position = (sensor_position[0] + distance, sensor_position[1], sensor_position[2])
    measured_distance = norm(vec_sub(target_position, sensor_position))
    aligned = abs(target_position[1] - sensor_position[1]) < 1e-9 and abs(target_position[2] - sensor_position[2]) < 1e-9
    asset_ref = rel_asset_path(output_path, ur10_asset_path)

    checks = {
        "sensor_position": sensor_position,
        "target_position": target_position,
        "target_distance_m": distance,
        "computed_distance_m": measured_distance,
        "distance_error_m": abs(measured_distance - distance),
        "forward_axis_aligned": aligned,
        "ur10_asset_pose_status": "WARN: referenced UR10 asset default pose is not yet validated as an upright manipulator pose",
        "sensor_parenting_status": "WARN: sensor marker is placed at expected EE pose, not yet kinematically parented to UR10 tool frame",
    }

    sensor_to_target_mid = (sensor_position[0] + distance / 2, sensor_position[1], sensor_position[2])

    text = dedent(
        f'''\
        #usda 1.0
        (
            defaultPrim = "World"
            metersPerUnit = 1
            upAxis = "Z"
            customLayerData = {{
                string creator = "scripts/build_ur10_ee_debug_world.py"
                string purpose = "viewer_debug_geometry_not_capture"
            }}
        )

        def Xform "World"
        {{
            custom string research:worldType = "ur10_ee_acoustic_debug_world"
            custom string research:verificationStatus = "GEOMETRY_DEBUG_ONLY"
            custom string research:interpretationBoundary = "This scene validates visual geometry only; it is not an RTX Acoustic capture scene."
            custom double research:targetDistanceM = {distance:.9g}
            custom double3 research:expectedFlangePositionM = {fmt_vec(EXPECTED_FLANGE_POSITION)}
            custom double3 research:sensorPositionM = {fmt_vec(sensor_position)}
            custom double3 research:targetPositionM = {fmt_vec(target_position)}
            custom string research:sensorForwardAxis = "{SENSOR_FORWARD_AXIS}"

        {room_blocks()}

            def Xform "ur10" (
                prepend references = @{asset_ref}@
            )
            {{
                custom string research:poseStatus = "UNDER_REVIEW: root reference is visible, but upright manipulator pose must be fixed with articulation or import-orientation validation."
                double3 xformOp:translate = {fmt_vec(BASE_POSITION)}
                quatf xformOp:orient = (1, 0, 0, 0)
                double3 xformOp:scale = (1, 1, 1)
                uniform token[] xformOpOrder = ["xformOp:translate", "xformOp:orient", "xformOp:scale"]
            }}

            def Xform "expected_ee_acoustic_setup"
            {{
                custom string research:role = "expected end-effector acoustic geometry independent of current UR10 asset pose"
                custom string research:parentingStatus = "DEBUG_ONLY: markers are spatial references, not rigid joints."
        {cube_block('flange_marker', EXPECTED_FLANGE_POSITION, (0.08, 0.08, 0.035), COLORS['flange'])}
        {cube_block('sensor_body', sensor_position, (0.14, 0.06, 0.06), COLORS['sensor'], '        custom string research:role = "expected_acoustic_sensor_body"')}
        {cube_block('target', target_position, (0.30, 0.30, 0.30), COLORS['target'], '        custom string research:role = "target_at_sensor_forward_axis_distance"')}
        {cube_block('sensor_to_target_axis', sensor_to_target_mid, (distance, 0.025, 0.025), COLORS['axis_x'], '        custom string research:role = "sensor_forward_axis_plus_x"')}
        {cube_block('base_marker', BASE_POSITION, (0.20, 0.20, 0.05), COLORS['base'], '        custom string research:role = "intended_ur10_base_location"')}
        {cube_block('z_axis_marker', (EXPECTED_FLANGE_POSITION[0], EXPECTED_FLANGE_POSITION[1], EXPECTED_FLANGE_POSITION[2] / 2), (0.035, 0.035, EXPECTED_FLANGE_POSITION[2]), COLORS['axis_z'], '        custom string research:role = "expected_vertical_reference"')}
            }}
        }}
        '''
    )
    return text.lstrip(), checks


def write_report(report_path: Path, output_path: Path, ur10_asset: Path, checks: dict[str, object]) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("w", encoding="utf-8") as f:
        f.write("# UR10 EE Acoustic Debug World Report\n\n")
        f.write("## Material Passport\n\n")
        f.write("- Origin Skill: experiment-agent\n")
        f.write("- Origin Mode: validate\n")
        f.write("- Verification Status: GEOMETRY_DEBUG_ONLY\n")
        f.write("- Version Label: debug_world_v1\n\n")
        f.write("## Purpose\n\n")
        f.write(
            "This generated USD separates GUI geometry inspection from RTX Acoustic capture. "
            "It is intended to debug the base environment, UR10 asset pose, expected sensor marker, target marker, and room geometry.\n\n"
        )
        f.write("## Files\n\n")
        f.write(f"- debug scene: `{output_path}`\n")
        f.write(f"- UR10 asset reference: `{ur10_asset}`\n\n")
        f.write("## Geometry Checks\n\n")
        f.write("| Check | Status | Value |\n")
        f.write("|---|---|---|\n")
        f.write(f"| sensor position | PASS | `{fmt_arr(checks['sensor_position'])}` |\n")
        f.write(f"| target position | PASS | `{fmt_arr(checks['target_position'])}` |\n")
        f.write(f"| requested target distance | PASS | `{float(checks['target_distance_m']):.6g} m` |\n")
        f.write(f"| computed sensor-target distance | PASS | `{float(checks['computed_distance_m']):.6g} m` |\n")
        f.write(f"| distance error | PASS | `{float(checks['distance_error_m']):.3g} m` |\n")
        f.write(f"| +X forward-axis alignment | {'PASS' if checks['forward_axis_aligned'] else 'FAIL'} | `{checks['forward_axis_aligned']}` |\n")
        f.write(f"| UR10 asset pose | WARN | `{checks['ur10_asset_pose_status']}` |\n")
        f.write(f"| sensor-to-tool parenting | WARN | `{checks['sensor_parenting_status']}` |\n\n")
        f.write("## Interpretation Boundary\n\n")
        f.write("- This scene is not an RTX Acoustic data-capture scene.\n")
        f.write("- It intentionally contains no Replicator writer or syntheticdata graph.\n")
        f.write("- The blue sensor marker is the expected EE sensor pose, not yet proof of rigid attachment to UR10 tool0.\n")
        f.write("- The referenced UR10 asset still needs upright pose / articulation validation before being used as formal UR10 EE evidence.\n\n")
        f.write("## Next Fixes\n\n")
        f.write("1. Validate or correct UR10 root/import orientation.\n")
        f.write("2. Apply joint positions in USD/articulation rather than only recording them as metadata.\n")
        f.write("3. Parent the acoustic sensor mount to the validated tool frame.\n")
        f.write("4. Regenerate formal capture scenes only after the debug world passes visual inspection.\n")


def main() -> None:
    args = parse_args()
    if args.output.exists() and not args.overwrite:
        raise SystemExit(f"Refusing to overwrite existing file: {args.output}; pass --overwrite to replace it.")
    if not args.ur10_asset.exists():
        raise SystemExit(f"UR10 asset not found: {args.ur10_asset}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    text, checks = build_usda(args.output, args.ur10_asset, args.distance)
    args.output.write_text(text, encoding="utf-8")
    write_report(args.report, args.output, args.ur10_asset, checks)
    print(f"Wrote {args.output}")
    print(f"Wrote {args.report}")
    print(f"Computed sensor-target distance: {float(checks['computed_distance_m']):.6g} m")
    print("Warning: UR10 asset pose remains under review; this is a debug world, not a formal capture scene.")


if __name__ == "__main__":
    main()
