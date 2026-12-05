"""3D-printable coffee bean hopper ("bồn chứa") fitting onto the 17 mm auger spout."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.params import SPOUT_ID, SPOUT_OD
from lib.system_params import (
    COLOR_HOPPER,
    HOPPER_CONE_Z_BOT,
    HOPPER_CONE_Z_TOP,
    HOPPER_NECK_Z_BOT,
    HOPPER_TOP_OD,
    HOPPER_TOP_Z,
    HOPPER_WALL,
)


def make_hopper() -> bd.Part:
    """Construct the slip-fit conical coffee hopper (local Z=0 at neck bottom)."""
    h_cone_bot = HOPPER_CONE_Z_BOT - HOPPER_NECK_Z_BOT  # 13.0 mm
    h_cone_top = HOPPER_CONE_Z_TOP - HOPPER_NECK_Z_BOT  # 64.0 mm
    h_top = HOPPER_TOP_Z - HOPPER_NECK_Z_BOT  # 90.0 mm

    r_slip_in = (SPOUT_OD + 0.3) / 2.0  # 8.65 mm slip fit over 17.0 mm spout
    r_flow_in = SPOUT_ID / 2.0  # 7.0 mm matches spout bore
    r_neck_out = r_slip_in + 2.4  # 11.05 mm
    r_top_out = HOPPER_TOP_OD / 2.0
    r_top_in = r_top_out - HOPPER_WALL
    stop_z = 11.0  # stops cleanly on top rim of 17 mm spout

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Polyline(
                    (r_slip_in, 0.0),
                    (r_neck_out, 0.0),
                    (r_neck_out, h_cone_bot),
                    (r_top_out, h_cone_top),
                    (r_top_out, h_top),
                    (r_top_in, h_top),
                    (r_top_in, h_cone_top),
                    (r_flow_in, h_cone_bot + 2.0),
                    (r_flow_in, stop_z),
                    (r_slip_in, stop_z),
                    close=True,
                )
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)

    part = bp.part
    part.color = bd.Color(*COLOR_HOPPER)
    return label_shape(part, "hopper")


@step(out="../STEP/hopper.step")
@stl(out="../STL/hopper.stl")
def hopper():
    return make_hopper()


if __name__ == "__main__":
    hopper()
