"""3D-printable circular track ring ("băng tròn", R_inner=38..R_outer=96, Z_local=0..26 mm)."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.system_params import (
    CHUTE_CHANNEL_WIDTH,
    COLOR_TRACK,
    TRACK_FLOOR_THICKNESS,
    TRACK_INNER_R,
    TRACK_OUTER_R,
    TRACK_WALL_HEIGHT,
    TRACK_WALL_THICKNESS,
)


def make_rotary_track_ring() -> bd.Part:
    """Construct the flat-bottomed circular track ring (support-free 3D print).

    Local datum:
    - Origin (0, 0, 0): center of bottom face (placed at Z_global = 48.0 mm).
    - Top sliding surface is at Z_local = 6.0 mm (Z_global = 54.0 mm).
    """
    with bd.BuildPart() as bp:
        # 1. Annular sliding floor (R = 38..92, Z_local = 0..6.0)
        bd.Cylinder(
            radius=TRACK_OUTER_R,
            height=TRACK_FLOOR_THICKNESS,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )

        # 2. Outer retaining wall (R = 92..96, Z_local = 0..26.0)
        bd.Cylinder(
            radius=TRACK_OUTER_R + TRACK_WALL_THICKNESS,
            height=TRACK_FLOOR_THICKNESS + TRACK_WALL_HEIGHT,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        with bd.Locations((0.0, 0.0, TRACK_FLOOR_THICKNESS)):
            bd.Cylinder(
                radius=TRACK_OUTER_R,
                height=TRACK_WALL_HEIGHT + 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

        # 3. Open central bore (R = 38.0 mm) through entire ring so central hub/screws clear 100%
        with bd.Locations((0.0, 0.0, -1.0)):
            bd.Cylinder(
                radius=TRACK_INNER_R,
                height=TRACK_FLOOR_THICKNESS + TRACK_WALL_HEIGHT + 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

        # 4. Open +Y entry & -Y exit slots through outer retaining wall (Z_local = 6.0..28.0)
        for y_pos in (TRACK_OUTER_R, -TRACK_OUTER_R):
            with bd.Locations((0.0, y_pos, TRACK_FLOOR_THICKNESS)):
                bd.Box(
                    CHUTE_CHANNEL_WIDTH,
                    20.0,
                    TRACK_WALL_HEIGHT + 4.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    mode=bd.Mode.SUBTRACT,
                )

    part = bp.part
    part.color = bd.Color(*COLOR_TRACK)
    return label_shape(part, "rotary_track_ring")


@step(out="../STEP/rotary_track_ring.step")
@stl(out="../STL/rotary_track_ring.stl")
def rotary_track_ring():
    return make_rotary_track_ring()


if __name__ == "__main__":
    rotary_track_ring()
