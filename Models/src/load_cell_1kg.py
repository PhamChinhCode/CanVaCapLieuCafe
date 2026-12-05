"""1 kg YZC-131 parallel-beam load cell (80 x 12.7 x 12.7 mm).

step.parts search miss recorded: queries 'load cell', 'hx711', 'weight' returned 0 items.
Modeled as a documented bounding volume with exact mounting holes and shear cutout
matching the user's reference photo (1 cm grid: 80 x 12.7 x 12.7 mm).

Local datum:
- Origin (0, 0, 0): bottom-center of fixed end (X=0..80, Y=-6.35..+6.35, Z=0..12.7).
- Fixed end mounting holes (M5): X = 5.0 and 20.0 mm.
- Sensing end mounting holes (M4): X = 60.0 and 75.0 mm.
"""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step
from cadgen.assembly import label_shape

from lib.system_params import (
    COLOR_LOADCELL,
    LOADCELL_HEIGHT,
    LOADCELL_LENGTH,
    LOADCELL_WIDTH,
)


def make_load_cell_1kg() -> bd.Part:
    """Construct the 1 kg YZC-131 bar load cell without phantom builder bodies."""
    with bd.BuildPart() as bp:
        with bd.Locations((LOADCELL_LENGTH / 2.0, 0.0, 0.0)):
            bd.Box(
                LOADCELL_LENGTH,
                LOADCELL_WIDTH,
                LOADCELL_HEIGHT,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )

        # Fixed end M5 mounting holes (X = 5, 20) & sensing end M4 holes (X = 60, 75)
        for hx, dia in ((5.0, 5.0), (20.0, 5.0), (60.0, 4.0), (75.0, 4.0)):
            with bd.Locations((hx, 0.0, -1.0)):
                bd.Cylinder(
                    radius=dia / 2.0,
                    height=LOADCELL_HEIGHT + 2.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    mode=bd.Mode.SUBTRACT,
                )

        # Central figure-8 shear pocket along Y axis (positioned strictly via Locations)
        for sx in (36.5, 43.5):
            with bd.Locations(bd.Pos(sx, 0.0, LOADCELL_HEIGHT / 2.0) * bd.Rot(90.0, 0.0, 0.0)):
                bd.Cylinder(
                    radius=4.6,
                    height=LOADCELL_WIDTH + 2.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
                    mode=bd.Mode.SUBTRACT,
                )

    part = bp.part
    part.color = bd.Color(*COLOR_LOADCELL)
    return label_shape(part, "load_cell_1kg")


@step(out="../STEP/load_cell_1kg.step")
def load_cell_1kg():
    return make_load_cell_1kg()


if __name__ == "__main__":
    load_cell_1kg()
