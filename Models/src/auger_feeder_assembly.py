"""Assembled mini auger feeder combining blue_housing and yellow_auger."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import AssemblyHelper

from blue_housing import blue_housing
from yellow_auger import yellow_auger


def make_assembly() -> bd.Compound:
    """Assemble yellow_auger coaxially inside blue_housing."""
    asm = AssemblyHelper("auger_feeder_assembly")
    housing_occ = asm.add(blue_housing(), "blue_housing")
    auger_occ = asm.add(yellow_auger(), "yellow_auger")

    # Both parts share the Z rotational axis and Z=0 datum on the housing end face.
    housing_frame = asm.rigid_frame(
        housing_occ,
        "housing_end_datum",
        bd.Location((0.0, 0.0, 0.0)),
    )
    auger_frame = asm.rigid_frame(
        auger_occ,
        "auger_end_datum",
        bd.Location((0.0, 0.0, 0.0)),
    )
    asm.coaxial(housing_frame, auger_frame)
    return asm.build()


@step(out="../STEP/auger_feeder_assembly.step")
@stl(out="../STL/auger_feeder_assembly.stl")
def auger_feeder_assembly():
    return make_assembly()


if __name__ == "__main__":
    auger_feeder_assembly()
