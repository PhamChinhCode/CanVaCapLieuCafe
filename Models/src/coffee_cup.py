"""3D-printable coffee dosing container ("hộp đựng") sized for the rotary track."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.system_params import (
    COLOR_CUP,
    CUP_BOTTOM_THICKNESS,
    CUP_HEIGHT,
    CUP_ID,
    CUP_OD,
)


def make_coffee_cup() -> bd.Part:
    """Construct the 3D-printable coffee container with bottom chamfer."""
    r_out = CUP_OD / 2.0
    r_in = CUP_ID / 2.0
    ch = 1.2

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Polyline(
                    (0.0, 0.0),
                    (r_out - ch, 0.0),
                    (r_out, ch),
                    (r_out, CUP_HEIGHT),
                    (r_in, CUP_HEIGHT),
                    (r_in, CUP_BOTTOM_THICKNESS),
                    (0.0, CUP_BOTTOM_THICKNESS),
                    close=True,
                )
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)

    part = bp.part
    part.color = bd.Color(*COLOR_CUP)
    return label_shape(part, "coffee_cup")


@step(out="../STEP/coffee_cup.step")
@stl(out="../STL/coffee_cup.stl")
def coffee_cup():
    return make_coffee_cup()


if __name__ == "__main__":
    coffee_cup()
