"""608ZZ ball bearing (8x22x7 mm) from step.parts."""

from __future__ import annotations

from pathlib import Path

from cadgen import read_step, step
from cadgen.assembly import label_shape

_STEP_PATH = Path(__file__).resolve().parents[2] / "STEP" / "imported" / "bearing_608zz.step"


@step(out="../../STEP/purchased/bearing_608zz.step")
def bearing_608zz():
    shape = read_step(str(_STEP_PATH))
    return label_shape(shape, "bearing_608zz")


if __name__ == "__main__":
    bearing_608zz()
