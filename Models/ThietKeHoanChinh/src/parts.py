"""Cac chi tiet in 3D - dung truc tiep tai vi tri lap rap (toa do may)."""
import os
from math import cos, sin, tan, radians, hypot, degrees, atan2, asin
from build123d import *
from params import *

HERE = os.path.dirname(os.path.abspath(__file__))
IMP = os.path.join(HERE, "..", "imported")

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

def cz(x, y, z0, z1, r):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)

def cx(x0, x1, y, z, r):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)

def cy(y0, y1, x, z, r):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)

def hexz(x, y, z0, z1, af, rot=0):
    return Pos(x, y, z0) * extrude(RegularPolygon(af / 2 / cos(radians(30)), 6, rotation=rot), z1 - z0)

def slotz(xa, xb, y, z0, z1, r):
    return cz(xa, y, z0, z1, r) + cz(xb, y, z0, z1, r) + box(xa, xb, y - r, y + r, z0, z1)

def prism_xy(pts, z0, z1):
    return Pos(0, 0, z0) * extrude(make_face(Polyline(*pts, close=True)), z1 - z0)

def prism_yz(pts, x0, x1):
    """pts = (y, z)"""
    f = make_face(Polyline(*[(x0, y, z) for y, z in pts], close=True))
    return Solid.extrude(f.faces()[0], Vector(x1 - x0, 0, 0))

def prism_xz(pts, y0, y1):
    f = make_face(Polyline(*[(x, y0, z) for x, z in pts], close=True))
    return Solid.extrude(f.faces()[0], Vector(0, y1 - y0, 0))

def conez(x, y, z0, z1, r0, r1):
    return Pos(x, y, (z0 + z1) / 2) * Cone(r0, r1, z1 - z0)

def rrect(w, h, r):
    return RectangleRounded(w, h, r)

# ------------------------------------------------------------------ DE
LEGS = [(sx * LEG_XY, sy * LEG_XY) for sx in (-1, 1) for sy in (-1, 1)]
PLATE_SCREWS = [(-158.0, 90.0), (-158.0, -90.0), (-82.0, 96.0), (-82.0, -96.0), (94.0, 92.0), (94.0, -92.0)]      # vit go 4x20 xuong tam de
LAP_SCREWS = [(-60.0, 90.0), (-60.0, -90.0), (-60.0, 0.0)]
TOWER_SCREWS = [(-160.0, -34.0), (-160.0, 34.0), (-112.0, -34.0), (-112.0, 34.0)]
BRACKET_SCREWS = [(-9.0, 84.0), (9.0, 84.0)]
M4_CLR, M4_HEAD, M4_TAP = 2.25, 4.0, 1.75
M3_CLR, M3_HEAD, M3_TAP = 1.7, 3.2, 1.3

def _base_cuts(s):
    for x, y in PLATE_SCREWS: s -= cz(x, y, -1, BASE_T + 1, 2.25) + conez(x, y, BASE_T - 2.4, BASE_T + .01, 2.25, 4.6)
    for x, y in LEGS + BRACKET_SCREWS + LAP_SCREWS:      # M4 tu duoi len, dau chim 4.2
        s -= cz(x, y, -1, BASE_T + 1, M4_CLR)
        if (x, y) not in LAP_SCREWS:
            s -= cz(x, y, -1, 4.2 if (x, y) not in LEGS else 3.4, M4_HEAD)
    return s

def base_left():
    s = box(BX0, LAP1, -BY, BY, 0, BASE_T)
    s = fillet(s.edges().filter_by(Axis.Z).group_by(Axis.X)[0], 12)
    s -= box(LAP0 - .15, LAP1 + 1, -BY - 1, BY + 1, BASE_T / 2, BASE_T + 1)      # nua duoi cua moi ghep
    s = _base_cuts(s)
    for x, y in LAP_SCREWS:
        s -= cz(x, y, -1, 0.0, M4_HEAD)
    for x, y in TOWER_SCREWS:
        s -= cz(x, y, -1, BASE_T + 1, M4_CLR) + cz(x, y, -1, 4.2, M4_HEAD)
    for sy in (-1, 1):                                                          # cua so giam nhua
        s -= extrude(Pos(-122, sy * 73, -1) * rrect(64, 36, 8), BASE_T + 2)
    return s

def base_right():
    s = box(LAP0, BX1, -BY, BY, 0, BASE_T)
    s = fillet(s.edges().filter_by(Axis.Z).group_by(Axis.X)[-1], 12)
    s -= box(LAP0 - 1, LAP1 + .15, -BY - 1, BY + 1, -1, BASE_T / 2)
    s = _base_cuts(s)
    s -= extrude(Pos(5, 0, -1) * rrect(66, 66, 12), BASE_T + 2)                  # thoat nhiet duoi dong co
    s -= extrude(Pos(5, -72, -1) * rrect(66, 36, 8), BASE_T + 2)
    s -= extrude(Pos(80, 0, -1) * rrect(26, 66, 8), BASE_T + 2)
    return s

def leg():
    """Chan do khay (x4), ve tai (60,60)."""
    x, y = LEG_XY, LEG_XY
    s = cz(x, y, BASE_T, MOTOR_FACE_Z, 8.0) + conez(x, y, BASE_T, BASE_T + 6, 13, 8)
    s += conez(x, y, MOTOR_FACE_Z - 5, MOTOR_FACE_Z, 8, 11)
    return s - cz(x, y, BASE_T - 1, BASE_T + 18, M4_TAP) - cz(x, y, MOTOR_FACE_Z - 18, MOTOR_FACE_Z + 1, M4_TAP)

# ------------------------------------------------------------------ KHAY TRON
EXIT_LA = 219.0             # goc mep trai cua ra tren vanh trong
OUT_GUIDE = ((R_IN * cos(radians(EXIT_LA)), R_IN * sin(radians(EXIT_LA))), (XE - CH_W / 2, -LAND_Y))   # mat trong thanh dan ngoai
DIV_FEET = [284.0, 302.0]   # goc 2 vit giu thanh gat
PIV_U, PIV_W = 4.0, 11.0    # chot mang (toa do mang), dung chung cho mang vao va mang ra
RAMP_H = DROP + (LAND_Y - RAMP_Y) * tan(radians(SLOPE["entry"]))      # cao do bac tai mep mang
EDGE = {"entry": (LAND_Y + .4, FLOOR_TOP + RAMP_H + .4 * tan(radians(SLOPE["entry"])) + .3), "exit": (LAND_Y + .4, FLOOR_TOP - .5)}

def chute_frame(kind):
    """(mep san mang (|y|,z)), vecto u doc mang huong ra ngoai, vecto w phap tuyen."""
    s, c = sin(radians(SLOPE[kind])), cos(radians(SLOPE[kind]))
    return (EDGE[kind], (c, s), (-s, c)) if kind == "entry" else (EDGE[kind], (c, -s), (s, c))

def at_chute(kind, u, w):
    (y0, z0), U, W = chute_frame(kind)
    return y0 + u * U[0] + (w - CHUTE_T) * W[0], z0 + u * U[1] + (w - CHUTE_T) * W[1]

def track():
    zt = FLOOR_TOP + WALL_H
    hw, ow = CH_W / 2, CH_W / 2 + CH_WALL
    s = cz(0, 0, MOTOR_FACE_Z, zt, R_OUT) - cz(0, 0, FLOOR_TOP, zt + 1, R_IN)
    s -= box(-ow - .5, ow + .5, 60, 120, FLOOR_TOP, zt + 1)                              # cua vao
    s -= prism_xy([(ow + .5 + XE, -60), (ow + .5 + XE, -120), (-110, -120),
                   (130 * cos(radians(EXIT_LA)), 130 * sin(radians(EXIT_LA))), (0, 0)], FLOOR_TOP, zt + 1)   # cua ra
    s += box(-ow - 4.4, ow + 4.4, 80, LAND_Y, MOTOR_FACE_Z, FLOOR_TOP)                   # san noi ra mep thang
    s += box(XE - ow - 4.4, XE + ow + 4.4, -LAND_Y, -70, MOTOR_FACE_Z, FLOOR_TOP)
    s += prism_yz([(RAMP_Y, FLOOR_TOP - 1), (LAND_Y, FLOOR_TOP - 1), (LAND_Y, FLOOR_TOP + RAMP_H), (RAMP_Y, FLOOR_TOP + DROP)], -ow - .4, ow + .4)   # bac roi: coc nho qua mep roi roi vao hoc dia
    ly = {"entry": (90.0, 92.0), "exit": (94.0, 92.0)}
    for kind, sg, xc in (("entry", 1, 0.0), ("exit", -1, XE)):                           # tai bat mang (M3x12 + dai oc)
        py, pz = at_chute(kind, PIV_U, PIV_W)
        for sx in (-1, 1):
            xa, xb = sorted((xc + sx * (ow + .4), xc + sx * (ow + 4.4)))
            y0 = ly[kind][0] if sx * sg < 0 or kind == "entry" else 88.0
            ya, yb = sorted((sg * y0, sg * LUG_Y))
            lug = box(xa, xb, ya, yb, MOTOR_FACE_Z, pz + 5)
            s += lug - cz(0, 0, 0, 200, R_IN)
            s -= cx(xa - 1, xb + 1, sg * py, pz, M3_CLR)
    (ax, ay), (bx_, by) = OUT_GUIDE                                                      # thanh dan huong ngoai, lien khoi voi khay
    s += prism_xy([(ax, ay), (bx_, by), (bx_ - 4, by), (ax - 3.4, ay - 2)], MOTOR_FACE_Z, zt)
    s += prism_xy([(ax, ay), (bx_, by), (bx_ + 8, by), (-50, -50)], MOTOR_FACE_Z, FLOOR_TOP)
    s -= prism_xy([(ax, ay), (bx_, by), (bx_ + 8, by), (-50, -50)], FLOOR_TOP, zt + 1)         # cat phan tai mang loi vao duong coc
    for a in DIV_FEET:                                                                   # tru bat thanh gat
        x, y = (R_OUT + 1) * cos(radians(a)), (R_OUT + 1) * sin(radians(a))
        s += cz(x, y, MOTOR_FACE_Z, zt, 5.5) - cz(0, 0, MOTOR_FACE_Z - 1, zt + 1, R_IN + .5)
        s -= cz(x, y, zt - 14, zt + 1, M3_TAP)
    # dong co: ho pilot + 4 M3x8 (dau nho 1 mm, dia quay ho 2 mm)
    s -= cz(0, 0, MOTOR_FACE_Z - 1, FLOOR_TOP + 1, 11.4)
    for x in (-15.5, 15.5):
        for y in (-15.5, 15.5):
            s -= cz(x, y, MOTOR_FACE_Z - 1, FLOOR_TOP + 1, M3_CLR) + cz(x, y, FLOOR_TOP - 2, FLOOR_TOP + 1, M3_HEAD)
    for x, y in LEGS:                                                                    # chan: M4x16 dau chim duoi mat san
        s -= cz(x, y, MOTOR_FACE_Z - 1, FLOOR_TOP + 1, M4_CLR)
    s = _sink_leg_heads(s)
    s -= box(-R_OUT - 2, -80, -14, 14, FLOOR_TOP + 4, zt + 1)                          # khe cho tia hong ngoai bao coc, chua lai go 4 mm dan coc
    return s

def _sink_leg_heads(s):
    # M4 dau con (ISO 10642): mat san phang tuyet doi vi coc truot qua
    for x, y in LEGS:
        s -= conez(x, y, FLOOR_TOP - 2.6, FLOOR_TOP, M4_CLR, 4.6) + cz(x, y, FLOOR_TOP - .01, FLOOR_TOP + .5, 4.6)
    return s

# ------------------------------------------------------------------ DIA QUAY
def wheel():
    z0, z1 = WHEEL_Z0, WHEEL_Z0 + WHEEL_T
    s = cz(0, 0, z0, z1, WHEEL_R) + prism_xy(cam(CAM_HI, CAM_LO), z0, HUB_TOP)                  # moay o kiem cam 4 dinh cho cong tac hanh trinh
    for k in range(4):
        r = Rot(0, 0, 90 * k)
        s -= r * (cz(POCKET_C, 0, z0 - 1, z1 + 1, POCKET_R) + box(POCKET_C, 100, -POCKET_R, POCKET_R, z0 - 1, z1 + 1)
                  + prism_xy([(76, -POCKET_R), (90, -POCKET_R - 7), (90, POCKET_R + 7), (76, POCKET_R)], z0 - 1, z1 + 1))
    bore = cz(0, 0, z0 - 1, HUB_TOP + 1, 2.6)
    s -= bore
    zs = WHEEL_Z0 + 10.0                                                 # 2 vit tri M3 + dai oc, lech 90 do
    for a in (45, 135):
        r = Rot(0, 0, a)
        s -= r * cx(0, CAM_HI + 1, 0, zs, M3_CLR)
        s -= r * box(5.0, 7.7, -2.9, 2.9, zs - 2.9, HUB_TOP + 1)
    return s

# ------------------------------------------------------------------ THANH GAT COC
def diverter_pts():
    P = exit_path()
    inner, outer = [], []
    for i, (x, y) in enumerate(P):
        a = P[max(i - 1, 0)]; b = P[min(i + 1, len(P) - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = hypot(tx, ty); nx, ny = -ty / L, tx / L                      # phap tuyen ben trai (ve phia tam dia)
        g = CUP_OD / 2 + .5
        inner.append((x + nx * g, y + ny * g)); outer.append((x + nx * (g + 6), y + ny * (g + 6)))
    return inner, outer

def diverter():
    """Thanh gat co dinh, nam tren dia quay 2 mm. In up nguoc (mat tren xuong ban in)."""
    z0, z1 = WHEEL_Z0 + WHEEL_T + 2.0, FLOOR_TOP + WALL_H + 6.0
    zf = FLOOR_TOP + WALL_H
    inner, outer = diverter_pts()
    ring = R_IN - .6
    k = next(i for i, p in enumerate(outer) if hypot(*p) > 72)
    a1 = radians(DIV_FEET[1] + 4)
    poly = inner[::3] + [(inner[-1][0], -115), (60, -115), (110 * cos(a1), 110 * sin(a1)), (70 * cos(a1), 70 * sin(a1)), outer[k]] + outer[k - 1::-3] + [outer[0]]
    s = prism_xy(poly, z0, z1) & cz(0, 0, z0, z1, ring)
    s += cz((inner[0][0] + outer[0][0]) / 2, (inner[0][1] + outer[0][1]) / 2, z0, z1, 3.0)   # dau thanh gat tron
    a0, a1 = radians(DIV_FEET[0] - 6), radians(DIV_FEET[1] + 4)
    am = (a0 + a1) / 2
    foot = cz(0, 0, zf + .1, z1, R_OUT + 7) - cz(0, 0, zf - 1, z1 + 1, 88)
    s += foot & prism_xy([(0, 0)] + [(160 * cos(a), 160 * sin(a)) for a in (a0, am, a1)], zf, z1)
    for q in (-SW_DSA, SW_DSA): s -= Rot(0, 0, SW_DA + q) * cz(0, -SW_DSR, z1 - 9, z1 + 1, M3_TAP)       # 2 vit M3x10 giu gia cong tac 20
    for a in DIV_FEET:
        s -= cz((R_OUT + 1) * cos(radians(a)), (R_OUT + 1) * sin(radians(a)), zf - 1, z1 + 1, M3_CLR)
    return s

# ------------------------------------------------------------------ MANG NGHIENG (vao: dai; ra: ngan)
BR_U = (46.0, 60.0)         # 4 vit M3 vao gia do (mang vao)
TRAY_U = CHUTE_LX - 7.0     # 2 vit M3 vao khay chua (mang ra)
ENTRY_HOLES = [(u, v) for u in BR_U for v in (-9.0, 9.0)]
EXIT_HOLES = [(TRAY_U, -16.0), (TRAY_U, 16.0)]

def _chute_local(L, holes):
    """u = X (doc), v = Y, w = Z; san day w = 0..CHUTE_T."""
    hw, ow = CH_W / 2, CH_W / 2 + CH_WALL
    s = box(0, L, -ow, ow, 0, CHUTE_T + CHUTE_H) - box(-1, L + 1, -hw, hw, CHUTE_T, 60)
    s -= prism_xz([(-1, -1), (2.6, -1), (2.2, 0), (0, 3.8), (-1, 5)], -40, 40)                 # vat day de xoay duoc goc
    s -= prism_xz([(-1, 13.4), (-1, 23), (7.5, 23)], -40, 40)           # vat dau thanh: khong cham coc dang quay
    s -= cy(-45, 45, PIV_U, PIV_W, M3_CLR)
    for sy in (-1, 1):                                                   # dau vit dau con chim phia trong
        s -= Pos(PIV_U, sy * (hw + .85), PIV_W) * Rot(-90 * sy, 0, 0) * Cone(3.3, M3_CLR, 1.72)
    for u, v in holes:
        s -= cz(u, v, -1, CHUTE_T + 1, M3_CLR) + conez(u, v, CHUTE_T - 1.9, CHUTE_T + .01, M3_CLR, 3.4)
    return s

def chute_loc(kind):
    sg, xc = (1, 0.0) if kind == "entry" else (-1, XE)
    _, U, W = chute_frame(kind)
    y, z = at_chute(kind, 0, 0)
    return Location(Plane(origin=(xc, sg * y, z), x_dir=(0, sg * U[0], U[1]), z_dir=(0, sg * W[0], W[1])))

def chute_entry():
    return chute_loc("entry") * _chute_local(CHUTE_L, ENTRY_HOLES)

def chute_exit():
    return chute_loc("exit") * _chute_local(CHUTE_LX, EXIT_HOLES)

def entry_bracket():
    """Gia do mang vao - in nam nghieng, khong can support."""
    at = lambda u, w: at_chute("entry", u, w)
    pts = [(74, BASE_T), (104, BASE_T), at(BR_U[1] + 7, -9), at(BR_U[1] + 7, 0), at(BR_U[0] - 7, 0), at(BR_U[0] - 7, -9), (94, BASE_T + 14), (74, BASE_T + 14)]
    s = prism_yz(pts, -16, 16)
    for x, y in BRACKET_SCREWS:
        s -= cz(x, y, BASE_T - 1, BASE_T + 13, M4_TAP)
    for u, v in ENTRY_HOLES:
        s -= chute_loc("entry") * cz(u, v, -11, .5, M3_TAP)
    return s

def entry_u(y, z):
    """toa do doc mang vao (u) cua diem (y, z)"""
    (y0, z0), U, _ = chute_frame("entry")
    return (y - y0) * U[0] + (z - z0) * U[1]

U_WAIT = entry_u(66.5 + CUP_OD / 2, FLOOR_TOP + CUP_H) + CUP_OD / 2 + .3       # tam coc cho: mieng tua vao coc dang o hoc
PUSH_STOP = entry_u(LUG_Y, at_chute("entry", PIV_U, PIV_W)[1] + 5) + .3        # than con day cham dau tai khay
PUSH_NOSE = PUSH_STOP - (93.5 - EDGE["entry"][0] + 26 * sin(radians(SLOPE["entry"]))) / cos(radians(SLOPE["entry"]))   # mui vuon toi y = 93.5
PUSH_U0 = U_WAIT + CUP_OD / 2 + .3 + PUSH_NOSE                                 # vi tri than con day trong ban lap rap
PUSH_L = 30.0
def pusher(u=PUSH_STOP):
    """Con day coc: tu truot theo mang nho trong luong, khoang ho phia tren bo dai oc thep. In dung tren day, khong support."""
    hw, ow, f, top = CH_W / 2 - .5, CH_W / 2 + CH_WALL, CHUTE_T + .4, CHUTE_T + CHUTE_H + 8
    s = box(u, u + PUSH_L, -hw, hw, f, top)
    s += box(u, u + PUSH_L, -ow - 6, ow + 6, CHUTE_T + CHUTE_H + .8, top)
    for sv in (-1, 1): s += box(u, u + PUSH_L, *sorted((sv * (ow + .6), sv * (ow + 6))), f, top)
    s += box(u - PUSH_NOSE, u + 2, -16, 16, f, top)
    s -= box(u + 4, u + PUSH_L - 4, -hw + 3, hw - 3, f + 3, top + 1)
    return chute_loc("entry") * s

def tray():
    """Khay chua: mat day lien tuc voi mang ra (khong co goc gay nen coc khong ket)."""
    L = chute_loc("exit")
    W, wall = 114.0, 3.0
    ue = CHUTE_LX + .4 + TRAY_L
    f = CHUTE_T - .6                                                     # san khay thap hon san mang 0.6
    ya, yb = at_chute("exit", CHUTE_LX - 13, 0)[0], at_chute("exit", ue, f + 24)[0] + wall
    hw = CH_W / 2 + CH_WALL + .5
    s = box(XE - W / 2, XE + W / 2, -yb, -ya, 0, 110)
    s = fillet([e for e in s.edges().filter_by(Axis.Z)], 5)
    s -= L * box(-100, 400, -100, 100, f + 24, 300)
    s -= L * box(CHUTE_LX + .4, ue, -W / 2 + wall, W / 2 - wall, f, 200)
    s -= L * box(-100, CHUTE_LX + 1, -hw, hw, -.1, 200)                  # ke mang
    k0, k1 = ya + 22, at_chute("exit", CHUTE_LX + TRAY_L - 25, 0)[0]
    for k in range(4):                                                   # rong day, tran bac cau 22 mm
        x = XE - 39 + 26 * k
        s -= box(x - 11, x + 11, -k1, -k0, -1, 120) & (L * box(-100, 400, -100, 100, -150, f - 3))
    for u, v in EXIT_HOLES:
        s -= L * cz(u, v, -9, .5, M3_TAP)
    return s

def cup():
    r = CUP_OD / 2
    s = cz(0, 0, 0, CUP_H, r)
    s = chamfer(s.edges().group_by(Axis.Z)[0], 1.5)
    s -= cz(0, 0, CUP_FLOOR, CUP_H + 1, r - CUP_WALL)
    return s

# ------------------------------------------------------------------ THAP DO + LOADCELL
def tower():
    z0, zt = BASE_T, TOWER_TOP
    s = box(-168, -104.5, -42, 42, z0, z0 + 8)
    s = fillet(s.edges().filter_by(Axis.Z), 6)
    side = [(-104.5, z0), (-104.5, zt), (LC_X0, zt), (LC_X0, zt - 8), (-148, zt - 8 - 41), (-152, z0)]
    for a, b in ((-23, -19), (19, 23)):
        s += prism_xz(side, a, b)
    s += box(-108, -104.5, -23, 23, z0, zt)                             # vach truoc
    s += box(LC_X0, -104.5, -23, 23, zt - 8, zt)                        # ban tren
    s += box(LC_FIXED[0] - 7.5, -104.5, -9, 9, zt, LC_BOT)              # mieng ke dau co dinh
    for x in LC_FIXED:                                                  # ranh M5 (bu sai khac chieu dai loadcell 75..80)
        s -= slotz(x - 3, x, 0, zt - 9, LC_BOT + 1, 2.75)
    s -= cz(STOP_X, 0, zt - 9, zt + 1, M4_CLR) + hexz(STOP_X, 0, zt - 9, zt - 4.6, 7.2)   # vit chan qua tai M4 + dai oc
    for x, y in TOWER_SCREWS:
        s -= cz(x, y, z0 - 1, z0 + 9, M4_TAP)
    s -= cx(-110, -100, 0, 40, 10)                                      # lo luon day
    for sy in (-1, 1):                                                  # ranh day rut
        s -= box(-150, -146, sy * 21 - 4, sy * 21 + 4, 50, 53)
    s -= Pos(-112, 0, IR_CUP_Z) * Rot(0, 90, 0) * extrude(rrect(26, 26, 4), 10)          # cua so hong ngoai bao coc
    for x, z in IR_CUP_SCR:                                             # ranh M3 de truot gia 21 toi/lui
        s -= box(x - IR_CUP_ADJ, x + IR_CUP_ADJ, -30, 30, z - M3_CLR, z + M3_CLR)
        for dx in (-IR_CUP_ADJ, IR_CUP_ADJ): s -= cy(-30, 30, x + dx, z, M3_CLR)
    return s

# ------------------------------------------------------------------ GIA 2 CAM BIEN HONG NGOAI
IR_PX = IR_CUP_X - IR_OUT - IR_NUT_T        # mat truoc tam gia 21
IR_CUP_SCR = [(IR_PX + 14.0, IR_CUP_Z - 7.5), (IR_PX + 14.0, IR_CUP_Z + 7.5)]

def ir_cup_bracket():
    """Gia chu U trong thap: E18-D80NK nam ngang, 4 vit M3x10 bat tu ngoai vach."""
    x, z = IR_PX, IR_CUP_Z
    s = box(x - 4, x, -18.7, 18.7, z - 13, z + 13)
    for sy in (-1, 1):
        s += box(x - 4, x + 20, *sorted((sy * 12.4, sy * 18.7)), z - 13, z + 13)
        for a, b in IR_CUP_SCR: s -= cy(*sorted((sy * 11, sy * 20)), a, b, M3_TAP)
    return s - cx(x - 5, x + 1, 0, z, IR_D / 2 + .2)

def cam(hi, lo):
    """Bien dang cam 4 dinh; dinh nam dung huong con lan khi dia dung o tram."""
    p = []
    for k in range(4):
        for r, a in ((lo, -CAM_A2), (hi, -CAM_A1), (hi, 0), (hi, CAM_A1), (lo, CAM_A2)):
            q = radians(-90 + SW_DA + 90 * k + a); p.append((r * cos(q), r * sin(q)))
    return p

def switch_loc():
    """He toa do cong tac: goc tai tam dia, con lan nam tren -Y cuc bo, than keo ve -X (dia quay keo con lan ra xa truc can gat)."""
    return Rot(0, 0, SW_DA)

SW_HX = (-5.81, -15.31)                                                      # 2 lo bat cong tac (buoc 9.5), x cuc bo
SW_HY, SW_TOP, SW_REC = -CAM_HI - SW_OP, SW_Z + 3.2, 104.4                   # truc lo, mat tren cong tac, cho dau vit M2x12

def switch_bracket():
    """Gia cong tac hanh trinh tren thanh gat 06: ranh cung xoay quanh tam dia, ranh M2 chinh xa/gan. In up mat tren xuong ban."""
    z0 = FLOOR_TOP + WALL_H + 6.0; w, y0, y1 = 18.5, -92.9, -62.0
    s = box(-w, w, y0, y1, z0, z0 + 4) + box(-21.0, 0.0, y1 - 1, -25.5, SW_TOP, z0 + 4) + box(-21.0, w, y1 - 4, y1 + 6, z0, z0 + 4)
    a = SW_DSA + SW_DADJ; ring = cz(0, 0, z0 - 1, z0 + 5, SW_DSR + M3_CLR) - cz(0, 0, z0 - 2, z0 + 6, SW_DSR - M3_CLR)
    s -= ring & prism_xy([(0, 0), (-120 * tan(radians(a)), -120), (120 * tan(radians(a)), -120)], z0 - 1, z0 + 5)
    for q in (-a, a): s -= Rot(0, 0, q) * cz(0, -SW_DSR, z0 - 1, z0 + 5, M3_CLR)
    for x in SW_HX:
        for r, za, zb in ((1.15, 90, SW_REC), (2.2, SW_REC, 120)):
            s -= cz(x, SW_HY - SW_ADJ, za, zb, r) + cz(x, SW_HY + SW_ADJ, za, zb, r) + box(x - r, x + r, SW_HY - SW_ADJ, SW_HY + SW_ADJ, za, zb)
    for x in (-18.0, -8.0): s -= box(x, x + 4, -56, -54, 90, 120)            # day rut giu day
    return switch_loc() * s

def limit_switch(press=SW_OP):
    """KW12-3 tai ve tu GrabCAD, can gat xoay quanh truc toi dung do nhan (mo hinh goc la tu the tha)."""
    q = _imp("KW12-3_joel-bennett.step").solids(); d = degrees(asin((16.51 - press) / 16.5)); ch = []
    M = switch_loc() * Pos(-10.81, SW_HY + 2.81, SW_Z - 3.17) * Rot(0, 180, 0)
    for b in q:
        lever, roller = abs(b.volume - 32) < 3, abs(b.volume - 57) < 3
        g = M * (Pos(6.3, 6.3, 0) * Rot(0, 0, d) * Pos(-6.3, -6.3, 0) if lever or roller else Pos(0, 0, 0)) * b
        g.color = Color("#e74c3c" if roller or b.volume < 20 and b.volume > 8 else "#d5d8dc" if lever or b.volume < 8 else "#1c1c1c"); ch.append(g)
    return Compound(children=ch)

def ir_sensor(t):
    """E18-D80NK va 2 dai oc, nguyen mo hinh tai ve (ren that), kep tam day t. Mat cam bien o goc, nhin ve +X."""
    q = sorted(_imp("cam_bien_E18-D80NK_va_dai_oc.step").solids(), key=lambda b: b.center().X)                      # duoi, than, dai oc sau, dai oc truoc, dau kinh
    nut = sorted((b for b in q if 1200 < b.volume < 1500), key=lambda b: -b.center().X); body = [b for b in q if b.volume < 1200 or b.volume > 1500]
    P0 = Pos(-2.5, 0, -10)                                                                                          # truc cam bien trong file o z = 10
    dx = [round(x - b.bounding_box().max.X + 2.5) for b, x in zip(nut, (-IR_OUT, -IR_OUT - IR_NUT_T - t))]          # doi so nguyen buoc ren 1 mm de ren van khop
    ch = []
    for b, c in [(P0 * b, "#f39c12" if b.volume > 5000 else "#222222") for b in body] + [(Pos(d, 0, 0) * P0 * b, "#222222") for d, b in zip(dx, nut)]:
        b.color = Color(c); ch.append(b)
    return Compound(children=ch)

def lc_spacer():
    s = box(LC_X0, LC_SENSE[1] + 5.5, -9, 9, LC_TOP, BODY_BOT)
    s = fillet(s.edges().filter_by(Axis.Z), 2)
    for x in LC_SENSE:
        s -= slotz(x, x + 3, 0, LC_TOP - 1, BODY_BOT + 1, M4_CLR)
    return s

# ------------------------------------------------------------------ THAN BO CAP LIEU
def feeder_body():
    b, a = BODY_BOT, AX_Z
    W, E = BARREL_HALF_W, EAR_HALF_W
    d = E - W
    prof = [(-W, b), (W, b), (W, a - 7 - d), (E, a - 7), (E, a), (-E, a), (-E, a - 7), (-W, a - 7 - d)]
    s = prism_yz(prof, X0, FRONT_X)
    bay0 = MOTOR_X + MWALL_T
    s += box(MOTOR_X, X0 + 1, -W, W, b, b + 7)                          # san khoang khop noi
    s += box(MOTOR_X, bay0, -W, W, b, a + 22)                           # vach dong co
    for sy in (-1, 1):
        ys = sorted((sy * W, sy * (W - 4)))
        s += prism_xz([(MOTOR_X + 1, b), (X0 + 1, b), (X0 + 1, a), (bay0 + 18, a), (bay0, a + 18), (MOTOR_X + 1, a + 18)], *ys)
    s -= cx(BEAR_X1, OUT_X1, 0, a, BORE_R)
    s -= cx(X0 - 5, BEAR_X1 + 1, 0, a, BEAR_R)
    s -= cx(X0 - 5, BEAR_X0, 0, a, COLLAR_D / 2 + .6)                   # ho vanh dau truc vit
    s -= cx(OUT_X1 - 1, NOSE_X1, 0, a, NOSE_R)                          # o do dau tron
    s -= box(OUT_X1 - 1, NOSE_X1, -2, 2, b - 1, a)                      # ranh cho bot roi khoi o do
    s -= box(OUT_X0, OUT_X1, -15, 15, b - 1, a)                         # cua xa 30x30
    # dong co
    s -= cx(MOTOR_X - 1, bay0 + 1, 0, a, 11.4)
    for y in (-15.5, 15.5):
        for z in (-15.5, 15.5):
            s -= cx(MOTOR_X - 1, bay0 + 1, y, a + z, M3_CLR)
        s -= box(bay0, bay0 + 12, y - 3.6, y + 3.6, b + 5.2, b + 8)     # cho dau vit duoi
    for x in LC_SENSE:                                                  # M4 xuong loadcell
        s -= slotz(x, x + 3, 0, b - 1, b + 8, M4_CLR)
    for x, y in COVER_SCREWS:                                           # M3x16 + dai oc giu nap
        for sy in (-1, 1):
            s -= cz(x, sy * y, b - 1, a + 1, M3_CLR) + hexz(x, sy * y, b - 1, a - 5, 5.8)
    return s

def feeder_cover():
    a = AX_Z
    W, E = BARREL_HALF_W, EAR_HALF_W
    d = E - W
    x0 = X0 + .3
    prof = [(-E, a), (E, a), (E, a + 6), (W, a + 6 + d), (W, a + COVER_H), (-W, a + COVER_H), (-W, a + 6 + d), (-E, a + 6)]
    s = prism_yz(prof, x0, FRONT_X)
    s -= cx(BEAR_X1, OUT_X1, 0, a, BORE_R)
    s -= cx(X0 - 5, BEAR_X1 + 1, 0, a, BEAR_R)
    s -= cx(X0 - 5, BEAR_X0, 0, a, COLLAR_D / 2 + .6)
    s -= cx(OUT_X1 - 1, NOSE_X1, 0, a, NOSE_R)
    xm, h = (IN_X0 + IN_X1) / 2, MOUTH / 2
    s -= box(xm - h, xm + h, -h, h, a + 5, a + MOUTH_Z0 + .01)   # mieng 20 x 20 sat canh vit, loe dan len co pheu
    s -= loft([Pos(xm, 0, a + MOUTH_Z0) * Rectangle(MOUTH, MOUTH), Pos(xm, 0, a + MOUTH_Z1) * Rectangle(IN_X1 - IN_X0, IN_W)])
    s -= box(IN_X0, IN_X1, -IN_W / 2, IN_W / 2, a + MOUTH_Z1 - .01, a + COVER_H + 1)
    c = .25                                                             # hoc cam pheu sau 8
    s -= box(IN_X0 - PLUG - c, IN_X1 + PLUG + c, -IN_W / 2 - PLUG - c, IN_W / 2 + PLUG + c, a + COVER_H - 8, a + COVER_H + 1)
    for sy in (-1, 1):
        ys = sorted((sy * (IN_W / 2 + 1), sy * (W + 1)))
        s -= cy(*ys, (IN_X0 + IN_X1) / 2, a + COVER_H - 4, M3_CLR)
    for x, y in COVER_SCREWS:
        for sy in (-1, 1):
            s -= cz(x, sy * y, a - 1, a + 20, M3_CLR) + cz(x, sy * y, a + 6, a + 40, M3_HEAD)
    # hoc giam khoi luong phia truoc (mo len tren)
    pw = (2 * W - 9) / 2                                                 # 2 hoc, gan giua 3 mm de nhip cau khi in ngan
    for sy in (-1, 1):
        s -= extrude(Pos((IN_X1 + PLUG + 3 + FRONT_X - 3) / 2, sy * (pw + 3) / 2, a + 21.5) * rrect(FRONT_X - 3 - IN_X1 - PLUG - 3, pw, 3), 20)
    return s

def hopper():
    """Pheu ~0.55 lit; in up nguoc (mieng xuong ban in)."""
    z0 = AX_Z + COVER_H - 7.8
    xc = (IN_X0 + IN_X1) / 2
    li, wi = IN_X1 - IN_X0, IN_W
    t, zc, H1, H2, T = 1.6, AX_Z + COVER_H + 2, HOP_H1, HOP_H2, HOP_T
    def solid(off, plug, zlo, zhi):
        lower = box(xc - li / 2 - plug, xc + li / 2 + plug, -wi / 2 - plug, wi / 2 + plug, zlo, zc)
        r = .5
        f0 = Pos(xc, 0, zc) * rrect(li + 2 * plug, wi + 2 * plug, r + plug * .3)
        f1 = Pos(xc, 0, zc + H1) * rrect(T + 2 * off, T + 2 * off, 10 + off)
        mid = loft([f0, f1])
        up = extrude(Pos(xc, 0, zc + H1) * rrect(T + 2 * off, T + 2 * off, 10 + off), zhi - zc - H1)
        return lower + mid + up
    ztop = zc + H1 + H2
    s = solid(t, PLUG, z0, ztop)
    s += extrude(Pos(xc, 0, ztop - 3) * rrect(T + 2 * t + 5, T + 2 * t + 5, 13), 3)     # vien mieng
    s -= solid(0, 0, z0 - 1, ztop + 1)
    for sy in (-1, 1):
        ys = sorted((sy * (wi / 2 - 1), sy * (wi / 2 + 4)))
        s -= cy(*ys, xc, AX_Z + COVER_H - 4, M3_TAP)
    return s

# ------------------------------------------------------------------ KHOP NOI
CPL_X0, CPL_X1 = MOTOR_X + 3.0, X0 - 3.0
def _dd(x0, x1, d, f):
    return cx(x0, x1, 0, 0, d / 2) & box(x0 - 1, x1 + 1, -f / 2, f / 2, -d, d)

def coupler():
    """Ve quanh truc X (y=z=0 cuc bo), sau do nang len AX_Z."""
    s = cx(CPL_X0, CPL_X1, 0, 0, 10)
    s -= cx(CPL_X0 - 1, CPL_X1 - 9.5, 0, 0, 2.6)
    s -= _dd(CPL_X1 - 8.5, CPL_X1 + 1, 5.3, 3.75)
    xs = CPL_X0 + 8
    for a in (0, 90):
        r = Rot(a, 0, 0)
        s -= r * cz(xs, 0, 0, 12, M3_CLR)
        s -= r * box(CPL_X0 - 1, xs + 2.9, -2.9, 2.9, 5.0, 7.7)
    return Pos(0, 0, AX_Z) * s

def drive_key():
    """Then keo 2 mat phang: in nam, thay duoc khi gay (chi tiet hy sinh)."""
    return Pos(0, 0, AX_Z) * _dd(CPL_X1 - 8.2, AUG_Z0 + SOCK_L - .7, SOCK_D - .4, SOCK_F - .35)

# ------------------------------------------------------------------ LINH KIEN MUA (STEP tai ve)
def _imp(name):
    s = import_step(os.path.join(IMP, name))
    return s.solids()[0] if len(s.solids()) == 1 else s

def auger():
    """Dung theo chi tiet that. Ve doc truc Z, goc o mat dau, roi xoay ve +X."""
    z1 = AUG_COLLAR; z2 = z1 + AUG_BEV; z3 = z2 + AUG_NECK; z4 = z3 + AUG_BEV; rb = RIB_D / 2; zn = AUG_L - rb
    r0, r1 = 2.0, AUG_OD / 2; zs = z4 + 1.4
    path = Helix(AUG_PITCH, AUG_PITCH * AUG_TURNS, (r0 + r1) / 2, center=(0, 0, zs))
    s = cz(0, 0, z4 - .5, zn, 2.6) + sweep(Plane.XZ * Pos((r0 + r1) / 2, zs) * Rectangle(r1 - r0, 2.2), path=path, is_frenet=True)
    for q in (box(-rb, rb, -1.2, 1.2, z4 + .2, zn), box(-1.2, 1.2, -rb, rb, z4 + .2, zn), Pos(0, 0, zn) * Sphere(rb), cz(0, 0, z4 - .01, z4 + 1.5, rb)):
        s += q                                                          # hop tung khoi mot: gop chung thi OCC loi
    s += cz(0, 0, 0, z1, COLLAR_D / 2) + conez(0, 0, z1, z2, COLLAR_D / 2, NECK_D / 2) + cz(0, 0, z2, z3, NECK_D / 2) + conez(0, 0, z3, z4, NECK_D / 2, rb)
    s -= cz(0, 0, -1, SOCK_L, SOCK_D / 2) & box(-9, 9, -SOCK_F / 2, SOCK_F / 2, -1, SOCK_L)
    s -= cx(0, 9, 0, (z2 + z3) / 2, 1.0)                                # lo O2 o co truc
    return Pos(AUG_Z0, 0, AX_Z) * Rot(0, 90, 0) * s

def motor_wheel():
    return Pos(0, 0, MOTOR_FACE_Z - 40.1) * Rot(0, 0, -90) * _imp("nema17_40mm_FreeCAD-library.step")

def motor_auger():
    return Pos(MOTOR_X - 40.1, 0, AX_Z) * Rot(0, 90, 0) * Rot(0, 0, 180) * _imp("nema17_40mm_FreeCAD-library.step")

def load_cell():
    """Chuyen nguyen so lieu tu load-cell-scad (MIT), hang 'komputer_5kg' = thanh 80 mm, M5/M4 buoc 15; them cap."""
    L, W, H = 80.0, 12.7, 12.7
    s = Box(L, W, H) + Pos(0, 0, (H + 1) / 2) * Box(24, 12, 1) + Pos(0, 0, -(H + 1) / 2) * Box(24, 12, 1)
    for x in (4, -4):
        s -= Pos(x, 0, 0) * Rot(90, 0, 0) * Cylinder(6, 20)
    for d, xs in ((5, (-35, -20)), (4, (20, 35))):
        for x in xs:
            s -= Pos(x, 0, 0) * Cylinder(d / 2, 20)
    return Pos((LC_X0 + LC_X1) / 2, 0, LC_BOT + 6.35) * Rot(0, 0, 180) * s

