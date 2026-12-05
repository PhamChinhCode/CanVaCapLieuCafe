"""3D-printable floating upper cradle ("auger_cradle") carrying NEMA 17, blue_housing, and hopper.

Mounted solely via two M4 bolts to the sensing end of the 1 kg load cell so the entire
feed assembly weight is measured without mechanical shunting.

Local datum:
- Origin (0, 0, 0): at global (AUGER_CLOSED_END_X=-163.0, 0, CRADLE_Z_BOT=101.5).
"""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.params import BARREL_OD, EAR_HOLE_ID
from lib.system_params import (
    AUGER_AXIS_Z,
    AUGER_CLOSED_END_X,
    AUGER_EAR_X,
    AUGER_MOTOR_FACE_X,
    COLOR_CRADLE,
    CRADLE_Z_BOT,
    CRADLE_Z_TOP,
    LOADCELL_SPACER_H,
    LOADCELL_X_MIN,
    NEMA17_BOLT_SPACING,
    NEMA17_FRAME,
    NEMA17_PILOT_DIA,
)


def make_auger_cradle() -> bd.Part:
    """Construct the floating weighing cradle with clean clearances around motor and ears."""
    z_auger = AUGER_AXIS_Z - CRADLE_Z_BOT  # 26.5 mm
    x_motor = AUGER_MOTOR_FACE_X - AUGER_CLOSED_END_X  # -27.0 mm
    x_ear = AUGER_EAR_X - AUGER_CLOSED_END_X  # +6.0 mm
    x_lc_start = LOADCELL_X_MIN - AUGER_CLOSED_END_X  # -32.0 mm

    deck_t = CRADLE_Z_TOP - CRADLE_Z_BOT  # 5.0 mm (top at Z_global=106.5 < 106.85 motor bottom)
    deck_x_min = x_motor  # -27.0 mm (flush with motor wall rear, clears motor body)
    deck_x_max = x_lc_start + 82.0  # +50.0 mm (covers sensing holes at +28, +43)
    deck_len = deck_x_max - deck_x_min
    deck_cx = (deck_x_min + deck_x_max) / 2.0
    deck_w = 56.0

    wall_t = 6.0  # motor wall spans X_local = -27..-21 (X_global = -190..-184)
    wall_h = z_auger + NEMA17_FRAME / 2.0 + 2.0
    saddle_t = 8.0
    ear_ledge_z_top = z_auger - 7.0  # 19.5 mm -> Z_global = 121.0 (0.25 mm clear below ears)

    with bd.BuildPart() as bp:
        # 1. Bottom deck plate (Z_local = 0..5.0)
        with bd.Locations((deck_cx, 0.0, 0.0)):
            bd.Box(
                deck_len,
                deck_w,
                deck_t,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 2. Upper load-cell spacer pad at sensing end (Z_local = -2.5..0.5 -> Z_global = 99.0..102.0)
        with bd.Locations((x_lc_start + 67.5, 0.0, -LOADCELL_SPACER_H)):
            bd.Box(
                27.0,
                18.0,
                LOADCELL_SPACER_H + 0.5,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 3. Vertical NEMA 17 mounting wall (X_local = -27..-21)
        with bd.Locations((x_motor + wall_t / 2.0, 0.0, deck_t - 0.5)):
            bd.Box(
                wall_t,
                NEMA17_FRAME + 4.0,
                wall_h - deck_t + 0.5,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 4. Forward barrel saddle (Y = +/-17.5, cradles bottom arc without touching ear necks)
        with bd.Locations((x_ear, 0.0, deck_t - 0.5)):
            bd.Box(
                saddle_t,
                35.0,
                z_auger - deck_t - 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 5. Stepped ear-support ledges (Y = +/-19..+/-30, Z_local up to 19.5 -> Z_global=121.0)
        with bd.Locations((x_ear, 0.0, deck_t - 0.5)):
            bd.Box(
                saddle_t,
                60.0,
                ear_ledge_z_top - deck_t + 0.5,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 6. Side stiffening gussets between motor wall front (-21) and saddle (+2)
        gusset_x_min = x_motor + wall_t
        gusset_x_max = x_ear - saddle_t / 2.0 + 1.0
        for sy in (-21.0, 21.0):
            with bd.Locations(((gusset_x_min + gusset_x_max) / 2.0, sy, deck_t - 0.5)):
                bd.Box(
                    gusset_x_max - gusset_x_min,
                    4.0,
                    14.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )

        # --- Subtractive features (strictly via Locations so no phantom bodies form) ---
        # Semicircular cradle bore (0.25 mm radial clearance around 38.5 mm blue_housing)
        with bd.Locations(bd.Pos(x_ear, 0.0, z_auger) * bd.Rot(0.0, 90.0, 0.0)):
            bd.Cylinder(
                radius=(BARREL_OD + 0.5) / 2.0,
                height=saddle_t + 4.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
                mode=bd.Mode.SUBTRACT,
            )

        # Ear mounting pin/bolt holes matching blue_housing ears (Y = +/-23.405)
        for ey in (-23.405, 23.405):
            with bd.Locations((x_ear, ey, -1.0)):
                bd.Cylinder(
                    radius=(EAR_HOLE_ID - 0.2) / 2.0,
                    height=ear_ledge_z_top + 2.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    mode=bd.Mode.SUBTRACT,
                )

        # NEMA 17 pilot bore (23 mm) & 4x M3 clearance holes (3.4 mm)
        with bd.Locations(bd.Pos(x_motor + wall_t / 2.0, 0.0, z_auger) * bd.Rot(0.0, 90.0, 0.0)):
            bd.Cylinder(
                radius=(NEMA17_PILOT_DIA + 1.0) / 2.0,
                height=wall_t + 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
                mode=bd.Mode.SUBTRACT,
            )

        half_bolt = NEMA17_BOLT_SPACING / 2.0
        for by in (-half_bolt, half_bolt):
            for bz in (z_auger - half_bolt, z_auger + half_bolt):
                with bd.Locations(bd.Pos(x_motor + wall_t / 2.0, by, bz) * bd.Rot(0.0, 90.0, 0.0)):
                    bd.Cylinder(
                        radius=1.7,
                        height=wall_t + 2.0,
                        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
                        mode=bd.Mode.SUBTRACT,
                    )

        # 2x M4 load-cell sensing holes (X_lc = 60, 75)
        for lx in (x_lc_start + 60.0, x_lc_start + 75.0):
            with bd.Locations((lx, 0.0, -LOADCELL_SPACER_H - 1.0)):
                bd.Cylinder(
                    radius=2.25,
                    height=LOADCELL_SPACER_H + deck_t + 2.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    mode=bd.Mode.SUBTRACT,
                )

    part = bp.part
    part.color = bd.Color(*COLOR_CRADLE)
    return label_shape(part, "auger_cradle")


@step(out="../STEP/auger_cradle.step")
@stl(out="../STL/auger_cradle.stl")
def auger_cradle():
    return make_auger_cradle()


if __name__ == "__main__":
    auger_cradle()
