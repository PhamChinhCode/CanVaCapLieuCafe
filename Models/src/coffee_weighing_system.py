"""Full Coffee Weighing & Auger Feeder System Assembly (modular 3D-printable parts).

Matches the user's schematic layout with zero static or motion interference:
- Elevated NEMA 17 (42.3x42.3x40 mm) + auger_coupler + auger feeder (38.5 mm barrel) +
  hopper ("bồn chứa") on a floating cradle supported by a 1 kg YZC-131 load cell atop
  the fixed support stand ("giá đỡ").
- Modular rotary indexing track ("băng tròn"), central motor pedestal, 4 support pillars,
  entry chute, overhead exit diverter, sloped exit guide rails ("thanh dẫn hướng"),
  product collection tray ("vùng chứa sản phẩm"), and 3D-printable coffee cups ("hộp đựng").
"""

from __future__ import annotations

import cadgen
from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import AssemblyHelper

from auger_coupler import auger_coupler
from auger_cradle import auger_cradle
from auger_stand import auger_stand
from base_plate import base_plate
from blue_housing import blue_housing
from coffee_cup import coffee_cup
from entry_chute import entry_chute
from exit_chute_and_tray import exit_chute_and_tray
from exit_diverter import exit_diverter
from hopper import hopper
from lib.system_params import (
    AUGER_AXIS_Y,
    AUGER_AXIS_Z,
    AUGER_CLOSED_END_X,
    AUGER_COUPLER_X_START,
    AUGER_MOTOR_REAR_X,
    AUGER_SPOUT_X,
    BASE_THICKNESS,
    CRADLE_Z_BOT,
    CUP_PITCH_RADIUS,
    HOPPER_NECK_Z_BOT,
    LOADCELL_X_MIN,
    LOADCELL_Z_BOT,
    NEMA17_BOLT_SPACING,
    ROTARY_MOTOR_FLANGE_TOP_Z,
    ROTARY_MOTOR_Z_REAR,
    STARWHEEL_HUB_Z_BOT,
    TRACK_FLOOR_THICKNESS,
    TRACK_FLOOR_Z,
    TRAY_Y_CENTER,
)
from load_cell_1kg import load_cell_1kg
from purchased.m3x10_screw import m3x10_screw
from purchased.nema17_motor import nema17_motor
from rotary_pedestal import rotary_pedestal
from rotary_starwheel import rotary_starwheel
from rotary_track_ring import rotary_track_ring
from track_pillar import track_pillar
from yellow_auger import yellow_auger

KINEMATICS = {
    "mates": [
        cadgen.revolute(
            "starwheel_spin",
            parent="#rotary_pedestal",
            child="#rotary_starwheel",
            origin=(0.0, 0.0, STARWHEEL_HUB_Z_BOT),
            direction=(0.0, 0.0, 1.0),
            limits=(-360.0, 360.0),
        ),
        cadgen.revolute(
            "auger_spin",
            parent="#blue_housing",
            child="#yellow_auger",
            origin=(AUGER_CLOSED_END_X, AUGER_AXIS_Y, AUGER_AXIS_Z),
            direction=(1.0, 0.0, 0.0),
            limits=(-1440.0, 1440.0),
        ),
        cadgen.revolute(
            "coupler_spin",
            parent="#auger_cradle",
            child="#auger_coupler",
            origin=(AUGER_COUPLER_X_START, AUGER_AXIS_Y, AUGER_AXIS_Z),
            direction=(1.0, 0.0, 0.0),
            limits=(-1440.0, 1440.0),
        ),
    ],
    "couplings": [
        cadgen.couple("auger_drive", {"auger_spin": 1.0, "coupler_spin": 1.0}),
    ],
    "poses": {
        "home": {"starwheel_spin": 0.0, "auger_drive": 0.0},
        "index_45": {"starwheel_spin": 45.0, "auger_drive": 180.0},
        "index_90": {"starwheel_spin": 90.0, "auger_drive": 360.0},
    },
}


def make_system_assembly() -> bd.Compound:
    """Assemble the complete modular coffee weighing and auger feeder system."""
    asm = AssemblyHelper("coffee_weighing_system")

    nema_shape = nema17_motor()
    screw_shape = m3x10_screw()
    cup_shape = coffee_cup()
    pillar_shape = track_pillar()

    track_floor_bot = TRACK_FLOOR_Z - TRACK_FLOOR_THICKNESS  # 48.0 mm

    # 1. Base plate & modular rotary track sub-assemblies
    asm.add(base_plate(), "base_plate")
    asm.add(bd.Location((0.0, 0.0, BASE_THICKNESS)) * rotary_pedestal(), "rotary_pedestal")
    asm.add(bd.Location((0.0, 0.0, track_floor_bot)) * rotary_track_ring(), "rotary_track_ring")

    for idx, deg in enumerate((45.0, 135.0, 225.0, 315.0), start=1):
        loc = bd.Rot(0.0, 0.0, deg) * bd.Pos(0.0, 82.0, BASE_THICKNESS)
        asm.add(loc * pillar_shape, f"track_pillar:{idx}")

    asm.add(bd.Location((0.0, 96.3, track_floor_bot)) * entry_chute(), "entry_chute")
    for idx, px in enumerate((-18.0, 18.0), start=1):
        asm.add(bd.Location((px, 155.0, BASE_THICKNESS)) * pillar_shape, f"entry_pillar:{idx}")

    asm.add(bd.Location((0.0, 0.0, BASE_THICKNESS)) * exit_chute_and_tray(), "exit_chute_and_tray")
    asm.add(bd.Location((0.0, 0.0, 67.5)) * exit_diverter(), "exit_diverter")

    # 2. Rotary turntable NEMA 17 motor, 4x M3 mounting screws & 4-pocket starwheel
    asm.add(bd.Location((0.0, 0.0, ROTARY_MOTOR_Z_REAR)) * nema_shape, "nema17_rotary_drive")

    half_bolt = NEMA17_BOLT_SPACING / 2.0
    for idx, (bx, by) in enumerate(
        (
            (-half_bolt, -half_bolt),
            (half_bolt, -half_bolt),
            (-half_bolt, half_bolt),
            (half_bolt, half_bolt),
        ),
        start=1,
    ):
        asm.add(
            bd.Location((bx, by, ROTARY_MOTOR_FLANGE_TOP_Z)) * screw_shape,
            f"m3_rotary_mount:{idx}",
        )

    asm.add(
        bd.Location((0.0, 0.0, STARWHEEL_HUB_Z_BOT)) * rotary_starwheel(),
        "rotary_starwheel",
    )

    # 3. Elevated fixed stand ("giá đỡ") + 1 kg load cell + floating upper cradle
    asm.add(
        bd.Location((LOADCELL_X_MIN, 0.0, BASE_THICKNESS)) * auger_stand(),
        "auger_stand",
    )
    asm.add(
        bd.Location((LOADCELL_X_MIN, 0.0, LOADCELL_Z_BOT)) * load_cell_1kg(),
        "load_cell_1kg",
    )
    asm.add(
        bd.Location((AUGER_CLOSED_END_X, 0.0, CRADLE_Z_BOT)) * auger_cradle(),
        "auger_cradle",
    )

    # 4. Auger NEMA 17 motor, coupler, housing, screw, and hopper ("bồn chứa")
    auger_motor_loc = bd.Pos(AUGER_MOTOR_REAR_X, AUGER_AXIS_Y, AUGER_AXIS_Z) * bd.Rot(0.0, 90.0, 0.0)
    asm.add(auger_motor_loc * nema_shape, "nema17_auger_drive")

    for idx, (by, bz) in enumerate(
        (
            (-half_bolt, AUGER_AXIS_Z - half_bolt),
            (half_bolt, AUGER_AXIS_Z - half_bolt),
            (-half_bolt, AUGER_AXIS_Z + half_bolt),
            (half_bolt, AUGER_AXIS_Z + half_bolt),
        ),
        start=1,
    ):
        asm.add(
            bd.Pos(-184.0, by, bz) * bd.Rot(0.0, 90.0, 0.0) * screw_shape,
            f"m3_auger_mount:{idx}",
        )

    # Align coupler identically to yellow_auger (Rot(0,90,0) * Rot(0,0,90)) so Double-D tang aligns
    coupler_loc = (
        bd.Pos(AUGER_COUPLER_X_START, AUGER_AXIS_Y, AUGER_AXIS_Z)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Rot(0.0, 0.0, 90.0)
    )
    asm.add(coupler_loc * auger_coupler(), "auger_coupler")

    auger_orient = (
        bd.Pos(AUGER_CLOSED_END_X, AUGER_AXIS_Y, AUGER_AXIS_Z)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Rot(0.0, 0.0, 90.0)
    )
    asm.add(auger_orient * blue_housing(), "blue_housing")
    asm.add(auger_orient * yellow_auger(), "yellow_auger")

    asm.add(
        bd.Location((AUGER_SPOUT_X, AUGER_AXIS_Y, HOPPER_NECK_Z_BOT)) * hopper(),
        "hopper",
    )

    # 5. Coffee containers ("hộp đựng") at entry, filling station, and product collection tray
    asm.add(bd.Location((0.0, 130.0, TRACK_FLOOR_Z)) * cup_shape, "coffee_cup:entry")
    asm.add(
        bd.Location((-CUP_PITCH_RADIUS, 0.0, TRACK_FLOOR_Z)) * cup_shape,
        "coffee_cup:filling",
    )
    asm.add(
        bd.Location((0.0, TRAY_Y_CENTER, BASE_THICKNESS + 4.0)) * cup_shape,
        "coffee_cup:collected",
    )

    return asm.build()


@step(out="../STEP/coffee_weighing_system.step", kinematics=KINEMATICS)
@stl(out="../STL/coffee_weighing_system.stl")
def coffee_weighing_system():
    return make_system_assembly()


if __name__ == "__main__":
    coffee_weighing_system()
