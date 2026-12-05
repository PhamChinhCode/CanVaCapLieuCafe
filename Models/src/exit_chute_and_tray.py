"""3D-printable exit ramp ("thanh dẫn hướng") and product collection tray ("vùng chứa sản phẩm")."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.system_params import (
    BASE_THICKNESS,
    CHUTE_CHANNEL_WIDTH,
    COLOR_CHUTE,
    RAIL_HEIGHT,
    RAIL_THICKNESS,
    TRACK_FLOOR_THICKNESS,
    TRACK_FLOOR_Z,
    TRAY_DEPTH,
    TRAY_WALL_H,
    TRAY_WIDTH,
    TRAY_X_CENTER,
    TRAY_Y_CENTER,
)


def make_exit_chute_and_tray() -> bd.Part:
    """Construct the sloped exit guide rails and product tray (flat on base_plate Z=8.0)."""
    y_ramp_start = -96.3  # 0.3 mm clear outside R=96 track outer wall
    y_ramp_end = -134.0
    z_base = BASE_THICKNESS  # 8.0 mm
    track_floor_bot = TRACK_FLOOR_Z - TRACK_FLOOR_THICKNESS - z_base  # 40.0 mm local
    track_floor_top = TRACK_FLOOR_Z - z_base  # 46.0 mm local
    rail_x_off = CHUTE_CHANNEL_WIDTH / 2.0 + RAIL_THICKNESS / 2.0  # 27.0 mm

    with bd.BuildPart() as bp:
        # 1. Sloped exit ramp floor (Y = -93..-134)
        with bd.BuildPart() as ramp_bp:
            with bd.BuildSketch(bd.Plane.XZ.offset(-y_ramp_start)):
                with bd.Locations((0.0, track_floor_bot)):
                    bd.Rectangle(
                        CHUTE_CHANNEL_WIDTH + 2.0 * RAIL_THICKNESS,
                        TRACK_FLOOR_THICKNESS,
                        align=(bd.Align.CENTER, bd.Align.MIN),
                    )
            with bd.BuildSketch(bd.Plane.XZ.offset(-y_ramp_end)):
                with bd.Locations((0.0, 0.0)):
                    bd.Rectangle(
                        CHUTE_CHANNEL_WIDTH + 2.0 * RAIL_THICKNESS,
                        TRACK_FLOOR_THICKNESS,
                        align=(bd.Align.CENTER, bd.Align.MIN),
                    )
            bd.loft()
        bd.add(ramp_bp.part)

        # 2. Exit side guide rails ("thanh dẫn hướng") along same slope
        for rx in (-rail_x_off, rail_x_off):
            with bd.BuildPart() as rail_bp:
                with bd.BuildSketch(bd.Plane.XZ.offset(-y_ramp_start)):
                    with bd.Locations((rx, track_floor_top - 0.5)):
                        bd.Rectangle(
                            RAIL_THICKNESS,
                            RAIL_HEIGHT + 0.5,
                            align=(bd.Align.CENTER, bd.Align.MIN),
                        )
                with bd.BuildSketch(bd.Plane.XZ.offset(-y_ramp_end)):
                    with bd.Locations((rx, TRACK_FLOOR_THICKNESS - 0.5)):
                        bd.Rectangle(
                            RAIL_THICKNESS,
                            RAIL_HEIGHT + 0.5,
                            align=(bd.Align.CENTER, bd.Align.MIN),
                        )
                bd.loft()
            bd.add(rail_bp.part)

        # 3. Product collection tray ("vùng chứa sản phẩm", Z_local = 0..18)
        with bd.Locations((TRAY_X_CENTER, TRAY_Y_CENTER, 0.0)):
            bd.Box(
                TRAY_WIDTH,
                TRAY_DEPTH,
                TRAY_WALL_H,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        with bd.Locations((TRAY_X_CENTER, TRAY_Y_CENTER + 4.0, 4.0)):
            bd.Box(
                TRAY_WIDTH - 8.0,
                TRAY_DEPTH,
                TRAY_WALL_H + 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

    part = bp.part
    part.color = bd.Color(*COLOR_CHUTE)
    return label_shape(part, "exit_chute_and_tray")


@step(out="../STEP/exit_chute_and_tray.step")
@stl(out="../STL/exit_chute_and_tray.stl")
def exit_chute_and_tray():
    return make_exit_chute_and_tray()


if __name__ == "__main__":
    exit_chute_and_tray()
