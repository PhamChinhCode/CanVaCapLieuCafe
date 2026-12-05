"""3D-printable support column holding the rotary track ring (Z_local = 0..40 mm)."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.system_params import BASE_THICKNESS, COLOR_STAND, TRACK_FLOOR_THICKNESS, TRACK_FLOOR_Z


def make_track_pillar() -> bd.Part:
    """Construct a vertical support pillar spanning from base_plate to rotary_track_ring."""
    pillar_h = (TRACK_FLOOR_Z - TRACK_FLOOR_THICKNESS) - BASE_THICKNESS  # 40.0 mm

    with bd.BuildPart() as bp:
        bd.Cylinder(
            radius=7.0,
            height=pillar_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        # Bottom foot flange for glue/bolt seating
        bd.Cylinder(
            radius=10.5,
            height=3.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )

    part = bp.part
    part.color = bd.Color(*COLOR_STAND)
    return label_shape(part, "track_pillar")


@step(out="../STEP/track_pillar.step")
@stl(out="../STL/track_pillar.stl")
def track_pillar():
    return make_track_pillar()


if __name__ == "__main__":
    track_pillar()
