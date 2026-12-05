"""3D-printable central rotary NEMA 17 pedestal drum (Z_local = 0..40.5 -> Z_global = 8..48.5)."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.system_params import (
    BASE_THICKNESS,
    COLOR_STAND,
    NEMA17_BOLT_SPACING,
    NEMA17_PILOT_DIA,
    ROTARY_MOTOR_FACE_Z,
    ROTARY_MOTOR_FLANGE_TOP_Z,
    TRACK_INNER_R,
)


def make_rotary_pedestal() -> bd.Part:
    """Construct the hollow rotary motor pedestal (prints flat upside-down with zero supports)."""
    total_h = ROTARY_MOTOR_FLANGE_TOP_Z - BASE_THICKNESS  # 40.5 mm (Z_global = 8.0..48.5)
    cavity_h = ROTARY_MOTOR_FACE_Z - BASE_THICKNESS  # 38.0 mm (Z_global = 8.0..46.0)
    cavity_r = 31.5  # clears 42.3x42.3 motor corner diagonal (29.9 mm) cleanly

    with bd.BuildPart() as bp:
        # 1. Outer cylindrical drum (R = 37.5 mm, clears 38.0 mm track inner bore by 0.5 mm)
        bd.Cylinder(
            radius=TRACK_INNER_R - 0.5,
            height=total_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )

        # 2. Hollow interior cavity for NEMA 17 motor body (Z_local = -1..38.0)
        with bd.Locations((0.0, 0.0, -1.0)):
            bd.Cylinder(
                radius=cavity_r,
                height=cavity_h + 1.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

        # 3. Cable exit slot along +X at bottom
        with bd.Locations((24.0, 0.0, -1.0)):
            bd.Box(
                32.0,
                18.0,
                16.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

        # 4. Pilot bore (23 mm) & 4x M3 clearance holes through top flange (Z_local = 38.0..40.5)
        with bd.Locations((0.0, 0.0, cavity_h - 1.0)):
            bd.Cylinder(
                radius=(NEMA17_PILOT_DIA + 1.0) / 2.0,
                height=(total_h - cavity_h) + 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

        half_bolt = NEMA17_BOLT_SPACING / 2.0
        for bx in (-half_bolt, half_bolt):
            for by in (-half_bolt, half_bolt):
                with bd.Locations((bx, by, cavity_h - 1.0)):
                    bd.Cylinder(
                        radius=1.7,
                        height=(total_h - cavity_h) + 2.0,
                        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                        mode=bd.Mode.SUBTRACT,
                    )

    part = bp.part
    part.color = bd.Color(*COLOR_STAND)
    return label_shape(part, "rotary_pedestal")


@step(out="../STEP/rotary_pedestal.step")
@stl(out="../STL/rotary_pedestal.stl")
def rotary_pedestal():
    return make_rotary_pedestal()


if __name__ == "__main__":
    rotary_pedestal()
