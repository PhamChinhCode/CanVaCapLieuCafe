"""3D-printable 4-pocket rotary indexing starwheel ("đĩa xoay bàn tròn").

Local datum:
- Origin (0, 0, 0): bottom-center of motor shaft hub (placed at Z_global = STARWHEEL_HUB_Z_BOT = 49.5).
- Arms span Z_local = 6.0..16.0 mm (Z_global = 55.5..65.5 mm), clearing the 54.0 mm track
  floor by 1.5 mm and the 67.5 mm overhead exit diverter rail by 2.0 mm.
"""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.system_params import (
    COLOR_STARWHEEL,
    CUP_OD,
    CUP_PITCH_RADIUS,
    NEMA17_SHAFT_DIA,
    STARWHEEL_ARM_THICKNESS,
    STARWHEEL_HUB_R,
    STARWHEEL_HUB_Z_BOT,
    STARWHEEL_OUTER_R,
    STARWHEEL_Z_BOT,
)


def make_rotary_starwheel() -> bd.Part:
    """Construct the 4-pocket indexing starwheel without phantom builder bodies."""
    z_arm_bot = STARWHEEL_Z_BOT - STARWHEEL_HUB_Z_BOT  # 6.0 mm
    arm_t = STARWHEEL_ARM_THICKNESS  # 10.0 mm
    pocket_r = (CUP_OD + 3.0) / 2.0  # 24.5 mm (1.5 mm radial clearance around 46 mm cup)
    shaft_bore = NEMA17_SHAFT_DIA + 0.30  # 5.30 mm print clearance around 5.0 mm shaft

    with bd.BuildPart() as bp:
        # 1. Central hub mounting onto NEMA 17 shaft (R=12.0 clears M3 screws at R=21.9)
        bd.Cylinder(
            radius=STARWHEEL_HUB_R,
            height=z_arm_bot + arm_t,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )

        # 2. Starwheel disc (Z_local = 6.0..16.0 -> Z_global = 55.5..65.5)
        with bd.Locations((0.0, 0.0, z_arm_bot)):
            bd.Cylinder(
                radius=STARWHEEL_OUTER_R,
                height=arm_t,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 3. Cut 4 U-shaped cup pockets at 0, 90, 180, 270 deg
        for px, py, rot_deg in (
            (0.0, CUP_PITCH_RADIUS, 0.0),
            (-CUP_PITCH_RADIUS, 0.0, 90.0),
            (0.0, -CUP_PITCH_RADIUS, 180.0),
            (CUP_PITCH_RADIUS, 0.0, 270.0),
        ):
            with bd.Locations((px, py, z_arm_bot - 1.0)):
                bd.Cylinder(
                    radius=pocket_r,
                    height=arm_t + 2.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    mode=bd.Mode.SUBTRACT,
                )
            with bd.Locations(bd.Rot(0.0, 0.0, rot_deg) * bd.Pos(0.0, CUP_PITCH_RADIUS + 20.0, z_arm_bot - 1.0)):
                bd.Box(
                    2.0 * pocket_r,
                    40.0,
                    arm_t + 2.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    mode=bd.Mode.SUBTRACT,
                )

        # 4. Lightening / clearance cutouts between arms at 45, 135, 225, 315 deg
        for deg in (45.0, 135.0, 225.0, 315.0):
            with bd.Locations(bd.Rot(0.0, 0.0, deg) * bd.Pos(0.0, 54.0, z_arm_bot - 1.0)):
                bd.Cylinder(
                    radius=13.0,
                    height=arm_t + 2.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    mode=bd.Mode.SUBTRACT,
                )

        # 5. Central 5 mm motor shaft bore & M3 set-screw hole
        with bd.Locations((0.0, 0.0, -1.0)):
            bd.Cylinder(
                radius=shaft_bore / 2.0,
                height=13.5,  # shaft tip reaches Z_global=60.8 -> Z_local=11.3
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

        with bd.Locations(bd.Pos(0.0, 0.0, 3.0) * bd.Rot(0.0, 90.0, 45.0) * bd.Pos(0.0, 0.0, 2.0)):
            bd.Cylinder(
                radius=1.45,
                height=STARWHEEL_HUB_R,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

    part = bp.part
    part.color = bd.Color(*COLOR_STARWHEEL)
    return label_shape(part, "rotary_starwheel")


@step(out="../STEP/rotary_starwheel.step")
@stl(out="../STL/rotary_starwheel.stl")
def rotary_starwheel():
    return make_rotary_starwheel()


if __name__ == "__main__":
    rotary_starwheel()
