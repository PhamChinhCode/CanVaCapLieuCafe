"""ISO 4762 M3 x 10 socket head cap screw from step.parts."""

from __future__ import annotations

from pathlib import Path

from cadgen import read_step, step
from cadgen.assembly import label_shape

_STEP_PATH = Path(__file__).resolve().parents[2] / "STEP" / "imported" / "iso4762_socket_head_cap_screw_m3x10.step"


@step(out="../../STEP/purchased/m3x10_screw.step")
def m3x10_screw():
    shape = read_step(str(_STEP_PATH))
    return label_shape(shape, "m3x10_screw")


if __name__ == "__main__":
    m3x10_screw()
