"""Blue cylindrical auger housing with radial spout, side mounting ears, and motor mount face."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl
from cadgen.assembly import label_shape

from lib.params import (
    BARREL_ID,
    BARREL_LENGTH,
    BARREL_OD,
    CENTER_BEARING_ID,
    CENTER_BOSS_OD,
    CENTER_BOSS_PROTRUSION,
    CENTER_COUNTERBORE_ID,
    CLUSTER_BOSS_OD,
    CLUSTER_CENTER_X,
    CLUSTER_DX,
    CLUSTER_DY,
    CLUSTER_HOLE_ID,
    CLUSTER_PROTRUSION,
    CLUSTER_WEB_THICKNESS,
    COLOR_BLUE_HOUSING,
    EAR_HALF_SPAN,
    EAR_HOLE_ID,
    EAR_NECK_HALF_H,
    EAR_Z_START,
    EAR_Z_THICKNESS,
    END_WALL_THICKNESS,
    SPOUT_ID,
    SPOUT_OD,
    SPOUT_TOP_Y,
    SPOUT_Z_CENTER,
)


def _make_ear_pair() -> tuple[bd.Part, list[tuple[float, float]]]:
    """Build both symmetric hex mounting ears and return their hole centers."""
    # Regular hexagon with vertical outer flats (rotation=30 deg)
    hex_r = 6.75
    apothem = hex_r * 0.8660254037844386  # cos(30 deg)
    ear_cx = EAR_HALF_SPAN - apothem  # outer flat lands exactly at +/-EAR_HALF_SPAN (29.25 mm)
    barrel_overlap_x = 16.0

    ears = []
    centers = []
    for sign in (-1.0, 1.0):
        cx = sign * ear_cx
        centers.append((cx, 0.0))
        with bd.BuildPart() as ear_bp:
            with bd.BuildSketch(bd.Plane.XY.offset(EAR_Z_START)):
                with bd.Locations((cx, 0.0)):
                    bd.RegularPolygon(radius=hex_r, side_count=6, rotation=30.0)
                neck_x_mid = sign * (barrel_overlap_x + abs(cx)) / 2.0
                neck_w = abs(cx) - barrel_overlap_x + 1.0
                with bd.Locations((neck_x_mid, 0.0)):
                    bd.Rectangle(neck_w, 2.0 * EAR_NECK_HALF_H)
            bd.extrude(amount=EAR_Z_THICKNESS)
        ears.append(ear_bp.part)

    return ears[0] + ears[1], centers


def _make_motor_mount_clusters() -> tuple[bd.Part, list[tuple[float, float]]]:
    """Build the symmetric 2x3 boss clusters on the closed end face (-Z)."""
    pad_z_start = -CLUSTER_PROTRUSION
    pad_extrude = CLUSTER_PROTRUSION + 0.8  # overlap into closed end wall
    hole_centers: list[tuple[float, float]] = []

    with bd.BuildPart() as clusters_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(pad_z_start)):
            for sign in (-1.0, 1.0):
                cx = sign * CLUSTER_CENTER_X
                pts = [
                    (cx + ix * (CLUSTER_DX / 2.0), iy * CLUSTER_DY)
                    for ix in (-1.0, 1.0)
                    for iy in (-1.0, 0.0, 1.0)
                ]
                hole_centers.extend(pts)
                with bd.Locations(*pts):
                    bd.Circle(radius=CLUSTER_BOSS_OD / 2.0)

                # Web bridges connecting the 2x3 grid and tying to center collar + outer rim
                for iy in (-1.0, 0.0, 1.0):
                    with bd.Locations((cx, iy * CLUSTER_DY)):
                        bd.Rectangle(CLUSTER_DX, CLUSTER_WEB_THICKNESS)
                for ix in (-1.0, 1.0):
                    with bd.Locations((cx + ix * (CLUSTER_DX / 2.0), 0.0)):
                        bd.Rectangle(CLUSTER_WEB_THICKNESS, 2.0 * CLUSTER_DY)
                # Horizontal tie bar from center boss to cluster and barrel rim
                with bd.Locations((sign * 12.2, 0.0)):
                    bd.Rectangle(12.0, CLUSTER_WEB_THICKNESS)
        bd.extrude(amount=pad_extrude)

    return clusters_bp.part, hole_centers


def make_blue_housing() -> bd.Part:
    """Construct the blue auger housing solid."""
    # 1. Base barrel cylinder (Z = 0 to BARREL_LENGTH)
    barrel = bd.Cylinder(
        radius=BARREL_OD / 2.0,
        height=BARREL_LENGTH,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # 2. Top radial spout (+Y, centered at Z = SPOUT_Z_CENTER)
    spout_y_start = 12.0
    spout = bd.Cylinder(
        radius=SPOUT_OD / 2.0,
        height=SPOUT_TOP_Y - spout_y_start,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    spout = bd.Pos(0.0, spout_y_start, SPOUT_Z_CENTER) * bd.Rot(-90.0, 0.0, 0.0) * spout

    # 3. Central bearing collar (-Z face)
    collar = bd.Pos(0.0, 0.0, -CENTER_BOSS_PROTRUSION) * bd.Cylinder(
        radius=CENTER_BOSS_OD / 2.0,
        height=CENTER_BOSS_PROTRUSION + 1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # 4. Side mounting ears & front 2x3 motor-mount clusters
    ears_solid, ear_centers = _make_ear_pair()
    clusters_solid, cluster_hole_centers = _make_motor_mount_clusters()

    part = barrel + spout + collar + ears_solid + clusters_solid

    # 5. Subtractive bores (overshoot by 1.0 mm on entry/exit)
    main_bore = bd.Pos(0.0, 0.0, END_WALL_THICKNESS) * bd.Cylinder(
        radius=BARREL_ID / 2.0,
        height=BARREL_LENGTH - END_WALL_THICKNESS + 1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    spout_bore_y_start = 14.0
    spout_bore = bd.Cylinder(
        radius=SPOUT_ID / 2.0,
        height=SPOUT_TOP_Y - spout_bore_y_start + 1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    spout_bore = (
        bd.Pos(0.0, spout_bore_y_start, SPOUT_Z_CENTER)
        * bd.Rot(-90.0, 0.0, 0.0)
        * spout_bore
    )

    center_counterbore = bd.Pos(0.0, 0.0, -CENTER_BOSS_PROTRUSION - 1.0) * bd.Cylinder(
        radius=CENTER_COUNTERBORE_ID / 2.0,
        height=CENTER_BOSS_PROTRUSION + 1.5,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    center_through_bore = bd.Pos(0.0, 0.0, -CENTER_BOSS_PROTRUSION - 1.0) * bd.Cylinder(
        radius=CENTER_BEARING_ID / 2.0,
        height=CENTER_BOSS_PROTRUSION + END_WALL_THICKNESS + 2.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    cuts = [main_bore, spout_bore, center_counterbore, center_through_bore]

    for ex, ey in ear_centers:
        cuts.append(
            bd.Pos(ex, ey, EAR_Z_START - 1.0)
            * bd.Cylinder(
                radius=EAR_HOLE_ID / 2.0,
                height=EAR_Z_THICKNESS + 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )

    for hx, hy in cluster_hole_centers:
        cuts.append(
            bd.Pos(hx, hy, -CLUSTER_PROTRUSION - 1.0)
            * bd.Cylinder(
                radius=CLUSTER_HOLE_ID / 2.0,
                height=CLUSTER_PROTRUSION + END_WALL_THICKNESS + 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )

    for c in cuts:
        part = part - c

    part.color = bd.Color(*COLOR_BLUE_HOUSING)
    return label_shape(part, "blue_housing")


@step(out="../STEP/blue_housing.step")
@stl(out="../STL/blue_housing.stl")
def blue_housing():
    return make_blue_housing()


if __name__ == "__main__":
    blue_housing()
