"""Yellow cruciform-shaft auger screw with TT-motor Double-D drive socket."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.params import (
    AUGER_CORE_OD,
    AUGER_FLIGHT_HEIGHT,
    AUGER_FLIGHT_THICKNESS,
    AUGER_FLIGHT_Z_START,
    AUGER_OD,
    AUGER_PITCH,
    AUGER_RIB_OD,
    AUGER_RIB_THICKNESS,
    AUGER_Z_FRONT,
    AUGER_Z_TIP,
    COLOR_YELLOW_AUGER,
    HUB_COLLAR_OD,
    HUB_COLLAR_Z_END,
    HUB_NECK_OD,
    HUB_NECK_Z_END,
    TT_SHAFT_FLATS,
    TT_SHAFT_OD,
    TT_SOCKET_DEPTH,
)


def make_yellow_auger() -> bd.Part:
    """Construct the yellow auger screw solid along the Z axis."""
    nose_r = AUGER_RIB_OD / 2.0
    nose_center_z = AUGER_Z_TIP - nose_r  # 93.0 mm
    shaft_len = nose_center_z - HUB_NECK_Z_END

    r_in = 2.0  # embedded inside core shaft (R = 2.6 mm)
    r_out = AUGER_OD / 2.0
    r_mid = (r_in + r_out) / 2.0
    helix = bd.Helix(
        pitch=AUGER_PITCH,
        height=AUGER_FLIGHT_HEIGHT,
        radius=r_mid,
        center=(0.0, 0.0, AUGER_FLIGHT_Z_START),
    )
    with bd.BuildSketch(bd.Plane.XZ) as blade_sk:
        with bd.Locations((r_mid, AUGER_FLIGHT_Z_START)):
            bd.Rectangle(r_out - r_in, AUGER_FLIGHT_THICKNESS)
    blade = bd.sweep(blade_sk.sketch, path=helix, is_frenet=True)

    with bd.BuildPart() as auger_bp:
        # 1. Drive collar and bearing neck
        with bd.Locations((0.0, 0.0, AUGER_Z_FRONT)):
            bd.Cylinder(
                radius=HUB_COLLAR_OD / 2.0,
                height=HUB_COLLAR_Z_END - AUGER_Z_FRONT,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        with bd.Locations((0.0, 0.0, HUB_COLLAR_Z_END - 0.5)):
            bd.Cylinder(
                radius=HUB_NECK_OD / 2.0,
                height=HUB_NECK_Z_END - HUB_COLLAR_Z_END + 1.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 2. Core shaft + helical flight, then cruciform (+) ribs and rounded nose
        with bd.Locations((0.0, 0.0, HUB_NECK_Z_END - 1.0)):
            bd.Cylinder(
                radius=AUGER_CORE_OD / 2.0,
                height=shaft_len + 1.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        bd.add(blade)
        with bd.BuildSketch(bd.Plane.XY.offset(HUB_NECK_Z_END)):
            bd.Rectangle(AUGER_RIB_OD, AUGER_RIB_THICKNESS)
            bd.Rectangle(AUGER_RIB_THICKNESS, AUGER_RIB_OD)
        bd.extrude(amount=shaft_len)
        with bd.Locations((0.0, 0.0, nose_center_z)):
            bd.Sphere(radius=nose_r)

        # 4. TT gearmotor Double-D drive socket at front face (-Z)
        with bd.BuildSketch(bd.Plane.XY.offset(AUGER_Z_FRONT - 1.0)):
            bd.Circle(radius=TT_SHAFT_OD / 2.0)
            bd.Rectangle(TT_SHAFT_OD + 2.0, TT_SHAFT_FLATS, mode=bd.Mode.INTERSECT)
        bd.extrude(amount=TT_SOCKET_DEPTH + 1.0, mode=bd.Mode.SUBTRACT)

    part = auger_bp.part
    part.color = bd.Color(*COLOR_YELLOW_AUGER)
    return label_shape(part, "yellow_auger")


@step(out="../STEP/yellow_auger.step")
@stl(out="../STL/yellow_auger.stl")
def yellow_auger():
    return make_yellow_auger()


if __name__ == "__main__":
    yellow_auger()
