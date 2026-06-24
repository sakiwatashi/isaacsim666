"""Open a requested USD stage after Isaac Sim GUI startup.

This file is used with `isaac-sim.sh --exec`. Passing a `.usd/.usda` file as
`isaac-sim.sh <file>` is interpreted by Kit as an app config on Isaac Sim 6.0,
which can crash before a valid UsdStage exists.
"""

from __future__ import annotations

import asyncio
import os

import carb
import omni.kit.app
import omni.usd
from pxr import Gf, UsdGeom


HIDDEN_FOR_VIEWING = [
    "/World/room/ceiling",
    "/World/room/wall_x0",
    "/World/room/wall_y0",
]

VIEW_COLORS = {
    "/World/room/floor": (0.55, 0.55, 0.55),
    "/World/room/wall_x1": (0.72, 0.72, 0.72),
    "/World/room/wall_y1": (0.72, 0.72, 0.72),
    "/World/target": (1.0, 0.15, 0.05),
    "/World/ur10_ee_acoustic_mount/flange_marker": (1.0, 0.85, 0.05),
    "/World/ur10_ee_acoustic_mount/sensor_body": (0.0, 0.35, 1.0),
}

DISABLE_VIEWER_NOISE = [
    "/Render/PostProcess",
    "/Replicator",
]


def set_visibility(stage, path: str, visible: bool) -> None:
    prim = stage.GetPrimAtPath(path)
    if not prim:
        carb.log_warn(f"Viewer helper could not find prim for visibility: {path}")
        return
    imageable = UsdGeom.Imageable(prim)
    if visible:
        imageable.MakeVisible()
    else:
        imageable.MakeInvisible()


def set_display_color(stage, path: str, color: tuple[float, float, float]) -> None:
    prim = stage.GetPrimAtPath(path)
    if not prim:
        carb.log_warn(f"Viewer helper could not find prim for color: {path}")
        return
    gprim = UsdGeom.Gprim(prim)
    if not gprim:
        carb.log_warn(f"Viewer helper prim is not a Gprim: {path}")
        return
    gprim.CreateDisplayColorAttr([Gf.Vec3f(*color)])


def make_viewer_friendly(stage) -> None:
    for path in DISABLE_VIEWER_NOISE:
        prim = stage.GetPrimAtPath(path)
        if prim:
            prim.SetActive(False)
            carb.log_info(f"Viewer helper deactivated noisy capture graph: {path}")

    for path in HIDDEN_FOR_VIEWING:
        set_visibility(stage, path, False)
        carb.log_info(f"Viewer helper hid room shell prim: {path}")

    for path, color in VIEW_COLORS.items():
        set_display_color(stage, path, color)
        carb.log_info(f"Viewer helper colored prim: {path} -> {color}")


async def open_requested_stage() -> None:
    scene_path = os.environ.get("ISAAC_SCENE")
    if not scene_path:
        carb.log_error("ISAAC_SCENE is not set; no stage will be opened.")
        return

    app = omni.kit.app.get_app()
    for _ in range(10):
        await app.next_update_async()

    carb.log_info(f"Opening requested Isaac scene: {scene_path}")
    context = omni.usd.get_context()
    try:
        result = await context.open_stage_async(scene_path)
        carb.log_info(f"open_stage_async returned: {result}")
        stage = context.get_stage()
        if stage:
            make_viewer_friendly(stage)
        else:
            carb.log_error("Stage is still None after open_stage_async.")
    except Exception as exc:  # noqa: BLE001 - this runs inside Kit startup.
        carb.log_error(f"Failed to open requested Isaac scene {scene_path}: {exc}")


asyncio.ensure_future(open_requested_stage())
