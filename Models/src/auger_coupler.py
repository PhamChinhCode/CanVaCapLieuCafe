"""3D-printable shaft coupler adapting a 5 mm NEMA 17 shaft to the auger Double-D socket."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.params import TT_SHAFT_FLATS, TT_SHAFT_OD
from lib.system_params import AUGER_COUPLER_LEN, COLOR_COUPLER, NEMA17_SHAFT_DIA


def make_auger_coupler() -> bd.Part:
    """Construct the NEMA 17 (5 mm bore) to yellow_auger (Double-D tang) coupler.

    Local datum:
    - Origin (0, 0, 0): motor-facing end (placed at X = -186.5 mm, 0.5 mm clear of pilot).
    - +Z: points along +X toward yellow_auger (body ends at Z=20.5 -> X=-166.0, 0.5 mm clear
      of yellow_auger front face at -165.5).
    - Tang extends Z = 20.5..31.0 (X = -166.0..-155.5) into yellow_auger's 11.5 mm socket.
    """
    body_od = 18.0
    body_len = AUGER_COUPLER_LEN  # 20.5 mm
    tang_len = 10.5
    bore_depth = 13.5
    bore_dia = NEMA17_SHAFT_DIA + 0.30  # 5.30 mm print clearance around 5.0 mm shaft

    with bd.BuildPart() as bp:
        # 1. Main cylindrical coupler sleeve
        bd.Cylinder(
            radius=body_od / 2.0,
            height=body_len,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )

        # 2. Male Double-D tang engaging yellow_auger socket (0.2 mm radial clearance)
        with bd.BuildSketch(bd.Plane.XY.offset(body_len - 1.0)):
            bd.Circle(radius=(TT_SHAFT_OD - 0.4) / 2.0)  # 5.0 mm OD vs 5.4 mm socket
            bd.Rectangle(TT_SHAFT_OD + 2.0, TT_SHAFT_FLATS - 0.35, mode=bd.Mode.INTERSECT)  # 3.45 vs 3.8
        bd.extrude(amount=tang_len + 1.0)

        # 3. 5 mm NEMA 17 shaft bore
        with bd.Locations((0.0, 0.0, -1.0)):
            bd.Cylinder(
                radius=bore_dia / 2.0,
                height=bore_depth + 1.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

        # 4. M3 radial set-screw hole on sleeve (starts at Y=2.0 inside bore, zero seam touch)
        with bd.Locations(bd.Pos(0.0, 2.0, 7.0) * bd.Rot(-90.0, 0.0, 0.0)):
            bd.Cylinder(
                radius=1.45,
                height=body_od / 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

    part = bp.part
    part.color = bd.Color(*COLOR_COUPLER)
    return label_shape(part, "auger_coupler")


@step(out="../STEP/auger_coupler.step")
@stl(out="../STL/auger_coupler.stl")
def auger_coupler():
    return make_auger_coupler()


if __name__ == "__main__":
    auger_coupler()
