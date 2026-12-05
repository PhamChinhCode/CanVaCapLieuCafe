"""NEMA 17 stepper motor (42.3 x 42.3 x 40 mm body, 5 mm shaft) from step.parts."""

from __future__ import annotations

from pathlib import Path

from cadgen import read_step, step
from cadgen.assembly import label_shape

_STEP_PATH = Path(__file__).resolve().parents[2] / "STEP" / "imported" / "stepper_motor_nema17_l0040_single_shaft.step"


@step(out="../../STEP/purchased/nema17_motor.step")
def nema17_motor():
    shape = read_step(str(_STEP_PATH))
    return label_shape(shape, "nema17_motor")


if __name__ == "__main__":
    nema17_motor()
