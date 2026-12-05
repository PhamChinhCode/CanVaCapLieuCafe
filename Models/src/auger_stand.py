"""3D-printable elevated fixed support stand ("giá đỡ") anchoring the 1 kg load cell.

Local datum:
- Origin (0, 0, 0): at global (LOADCELL_X_MIN=-195.0, 0, BASE_THICKNESS=8.0).
- Top spacer pad holds the load cell's fixed end (X_local = 5, 20 mm; M5 holes).
"""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.system_params import (
    BASE_THICKNESS,
    COLOR_STAND,
    LOADCELL_SPACER_H,
    LOADCELL_X_MIN,
    STAND_BEAM_THICKNESS,
    STAND_LEG_X_LEFT,
    STAND_LEG_X_RIGHT,
    STAND_LEG_Y_OFFSET,
    STAND_TOP_Z,
)


def make_auger_stand() -> bd.Part:
    """Construct the rigid A-frame elevated stand supporting the load cell."""
    z_top = STAND_TOP_Z - BASE_THICKNESS  # 74.3 mm
    z_beam_bot = z_top - STAND_BEAM_THICKNESS  # 66.3 mm

    x_foot_l = STAND_LEG_X_LEFT - LOADCELL_X_MIN  # -10.0 mm
    x_foot_r = STAND_LEG_X_RIGHT - LOADCELL_X_MIN  # +65.0 mm
    y_foot = STAND_LEG_Y_OFFSET  # 42.0 mm

    with bd.BuildPart() as bp:
        # 1. Top crossbeam under fixed end of load cell
        with bd.Locations((13.0, 0.0, z_beam_bot)):
            bd.Box(
                40.0,
                48.0,
                STAND_BEAM_THICKNESS,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 2. Lower 4 mm load-cell spacer boss at fixed end (X_local = 0..27)
        with bd.Locations((13.5, 0.0, z_top - 0.5)):
            bd.Box(
                27.0,
                18.0,
                LOADCELL_SPACER_H + 0.5,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 3. Four splayed A-frame legs lofted cleanly from feet on base to top beam
        leg_configs = [
            (x_foot_l, -y_foot, -1.0, -17.0),
            (x_foot_l, y_foot, -1.0, 17.0),
            (x_foot_r, -y_foot, 25.0, -17.0),
            (x_foot_r, y_foot, 25.0, 17.0),
        ]
        for fx, fy, tx, ty in leg_configs:
            with bd.BuildSketch(bd.Plane.XY.offset(4.0)):
                with bd.Locations((fx, fy)):
                    bd.RectangleRounded(14.0, 12.0, 2.0)
            with bd.BuildSketch(bd.Plane.XY.offset(z_beam_bot + 1.0)):
                with bd.Locations((tx, ty)):
                    bd.RectangleRounded(14.0, 12.0, 2.0)
            bd.loft()

        # 4. Foot flanges & cross-ties on base deck (Z = 0..6.0)
        for fx in (x_foot_l, x_foot_r):
            with bd.Locations((fx, 0.0, 0.0)):
                bd.Box(
                    22.0,
                    2.0 * y_foot + 20.0,
                    6.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )

        # Mid-height horizontal tie brace between front/rear legs for print rigidity
        for tx in (x_foot_l * 0.55 - 0.5, (x_foot_r + 25.0) * 0.5):
            with bd.Locations((tx, 0.0, 34.0)):
                bd.Box(
                    10.0,
                    66.0,
                    6.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )

        # --- Subtractive mounting holes ---
        # 2x M5 fixed-end load-cell holes (X_local = 5, 20)
        for hx in (5.0, 20.0):
            with bd.Locations((hx, 0.0, z_beam_bot - 1.0)):
                bd.Cylinder(
                    radius=2.7,
                    height=STAND_BEAM_THICKNESS + LOADCELL_SPACER_H + 2.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    mode=bd.Mode.SUBTRACT,
                )

        # 4x M4 base mounting holes
        for fx in (x_foot_l, x_foot_r):
            for fy in (-y_foot - 5.0, y_foot + 5.0):
                with bd.Locations((fx, fy, -1.0)):
                    bd.Cylinder(
                        radius=2.25,
                        height=8.0,
                        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                        mode=bd.Mode.SUBTRACT,
                    )

    part = bp.part
    part.color = bd.Color(*COLOR_STAND)
    return label_shape(part, "auger_stand")


@step(out="../STEP/auger_stand.step")
@stl(out="../STL/auger_stand.stl")
def auger_stand():
    return make_auger_stand()


if __name__ == "__main__":
    auger_stand()
