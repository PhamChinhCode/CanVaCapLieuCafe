"""3D-printable flat-bottomed entry chute ("đường dẫn hộp vào", Y = 93..165, Z_local = 0..26)."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.system_params import (
    CHUTE_CHANNEL_WIDTH,
    COLOR_CHUTE,
    ENTRY_Y_END,
    RAIL_HEIGHT,
    RAIL_THICKNESS,
    TRACK_FLOOR_THICKNESS,
)


def make_entry_chute() -> bd.Part:
    """Construct the flat-bottomed entry U-channel (support-free 3D print).

    Local datum:
    - Origin (0, 0, 0): bottom-center at Y_start (placed at (0, 96.3, 48.0), 0.3 mm outside R=96).
    """
    chute_len = ENTRY_Y_END - 96.3  # 68.7 mm
    rail_x_off = CHUTE_CHANNEL_WIDTH / 2.0 + RAIL_THICKNESS / 2.0  # 27.0 mm

    with bd.BuildPart() as bp:
        # 1. Sliding floor (Z_local = 0..6.0)
        with bd.Locations((0.0, chute_len / 2.0, 0.0)):
            bd.Box(
                CHUTE_CHANNEL_WIDTH + 2.0 * RAIL_THICKNESS,
                chute_len,
                TRACK_FLOOR_THICKNESS,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # 2. Dual side guide rails (Z_local = 6.0..26.0)
        for rx in (-rail_x_off, rail_x_off):
            with bd.Locations((rx, chute_len / 2.0, TRACK_FLOOR_THICKNESS - 0.5)):
                bd.Box(
                    RAIL_THICKNESS,
                    chute_len,
                    RAIL_HEIGHT + 0.5,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )

    part = bp.part
    part.color = bd.Color(*COLOR_CHUTE)
    return label_shape(part, "entry_chute")


@step(out="../STEP/entry_chute.step")
@stl(out="../STL/entry_chute.stl")
def entry_chute():
    return make_entry_chute()


if __name__ == "__main__":
    entry_chute()
