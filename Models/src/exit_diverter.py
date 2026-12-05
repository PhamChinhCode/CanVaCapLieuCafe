"""3D-printable overhead exit diverter clip ("gạt hộp đầu ra", Z_global = 67.5..82.0)."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.system_params import COLOR_CHUTE


def make_exit_diverter() -> bd.Part:
    """Construct the snap-on overhead exit diverter arm (2 mm clear above starwheel).

    Local datum:
    - Origin (0, 0, 0): global (0, 0, 67.5) — bottom of diverter arm.
    - Outer clip saddle sits cleanly on top of the R=92..96 track wall at Z_global=74.0
      (Z_local = 6.5..14.5) with an outer retention lip outside R=96.2 mm.
    """
    with bd.BuildPart() as bp:
        # 1. Angled overhead diverter blade strictly inside R=92 track wall (Z_local = 0..14.5)
        with bd.Locations(bd.Pos(48.0, -61.0, 0.0) * bd.Rot(0.0, 0.0, 22.0)):
            bd.Box(
                52.0,
                4.0,
                14.5,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 2. Top bridge resting cleanly above R=92..96 wall (Z_local = 6.6..14.5 -> Z_global = 74.1..82.0)
        with bd.Locations(bd.Pos(81.0, -47.6, 6.6) * bd.Rot(0.0, 0.0, 22.0)):
            bd.Box(
                32.0,
                10.0,
                7.9,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 3. Outer retention lip outside R=96.0 wall (radius ~98 mm at -28 deg)
        with bd.Locations(bd.Pos(96.0, -41.5, -2.0) * bd.Rot(0.0, 0.0, 22.0)):
            bd.Box(
                3.5,
                10.0,
                16.5,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

    part = bp.part
    part.color = bd.Color(*COLOR_CHUTE)
    return label_shape(part, "exit_diverter")


@step(out="../STEP/exit_diverter.step")
@stl(out="../STL/exit_diverter.stl")
def exit_diverter():
    return make_exit_diverter()


if __name__ == "__main__":
    exit_diverter()
