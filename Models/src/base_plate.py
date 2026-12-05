"""Flat base platform ("base_plate", Z = 0..8 mm) supporting all modular sub-assemblies."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.system_params import (
    BASE_THICKNESS,
    BASE_X_MAX,
    BASE_X_MIN,
    BASE_Y_MAX,
    BASE_Y_MIN,
    COLOR_BASE,
    NEMA17_FRAME,
    ROTARY_MOTOR_Z_REAR,
    STAND_LEG_X_LEFT,
    STAND_LEG_X_RIGHT,
    STAND_LEG_Y_OFFSET,
)


def make_base_plate() -> bd.Part:
    """Construct the flat base platform with NEMA 17 recess pocket and stand bolt holes."""
    base_w = BASE_X_MAX - BASE_X_MIN
    base_d = BASE_Y_MAX - BASE_Y_MIN
    base_cx = (BASE_X_MIN + BASE_X_MAX) / 2.0
    base_cy = (BASE_Y_MIN + BASE_Y_MAX) / 2.0

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            with bd.Locations((base_cx, base_cy)):
                bd.RectangleRounded(base_w, base_d, 10.0)
        bd.extrude(amount=BASE_THICKNESS)

        # 2 mm deep central pocket for rotary NEMA 17 (Z = 6.0..8.0)
        with bd.Locations((0.0, 0.0, ROTARY_MOTOR_Z_REAR)):
            bd.Box(
                NEMA17_FRAME + 2.0,
                NEMA17_FRAME + 2.0,
                BASE_THICKNESS - ROTARY_MOTOR_Z_REAR + 1.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

        # 4x M4 mounting holes for elevated auger stand
        for sx in (STAND_LEG_X_LEFT, STAND_LEG_X_RIGHT):
            for sy in (-STAND_LEG_Y_OFFSET - 5.0, STAND_LEG_Y_OFFSET + 5.0):
                with bd.Locations((sx, sy, -1.0)):
                    bd.Cylinder(
                        radius=2.25,
                        height=BASE_THICKNESS + 2.0,
                        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                        mode=bd.Mode.SUBTRACT,
                    )

    part = bp.part
    part.color = bd.Color(*COLOR_BASE)
    return label_shape(part, "base_plate")


@step(out="../STEP/base_plate.step")
@stl(out="../STL/base_plate.stl")
def base_plate():
    return make_base_plate()


if __name__ == "__main__":
    base_plate()
