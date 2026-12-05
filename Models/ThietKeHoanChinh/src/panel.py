"""Tam de go 400 mm, mang di day, ray DIN, thiet bi dien va hop 2 nut. Toa do may: mat tren tam de z = 0.
Nguoi van hanh dung o phia +X; trong hinh chieu bang, +Y la ben phai, +X la ben duoi."""
from math import atan2, degrees, cos, sin, radians
from build123d import *
import parts as P
from parts import box, cz, conez, prism_xy, prism_xz, _imp, M3_CLR

PX, PY0, PY1, PT = 200.0, -278.0, 482.0, 15.0          # tam de 400 x 760 x 15
DW, DH = 25.0, 45.0                                    # mang nhua 25 x 45
DX, RX, RY0, RY1 = 179.5, 89.75, 128.0, 444.0          # tam mang tren/duoi (+-X), tam ray (+-X), hai dau ray
VY = 460.5                                             # tam mang doc ben phai
DUCTS = {"M1_mang_tren": ("y", -DX, 128.0, 448.0), "M2_mang_giua": ("y", 0.0, 172.0, 448.0),
         "M3_mang_duoi": ("y", DX, 128.0, 448.0), "M4_mang_doc": ("x", VY, -192.0, 192.0)}
LIP = 7.5                                              # mat tren vanh ray
MOD = (RX * -1, 259.0, 319.0, 90.0, 60.0)              # cho danh cho module loadcell tu thiet ke: tam X, Y0, Y1, dai theo X, cao
PLC_Y, MCB_Y, PSU_Y1 = 386.0, 425.2, 387.0             # tam PLC, tam aptomat, dau cau dau cua nguon
DRV_Y = (159.2, 208.2)                                 # goc mo hinh TB6600 theo Y (than rong -31.2 .. +5.3)

# ---- hop nut
HX0, HX1, HY0, HY1, HZ0, HZ1, HT = 136.0, 184.0, 14.0, 94.0, 56.0, 34.0, 2.5
TILT = degrees(atan2(HZ0 - HZ1, HX1 - HX0))
BTN_Y, BTN_U, TXT_U = (36.0, 72.0), 20.0, 40.0

def plate():
    s = box(-PX, PX, PY0, PY1, -PT, 0)
    s = fillet(s.edges().filter_by(Axis.Z), 15)
    for x, y in P.LEGS: s -= cz(x, y, -1.5, 1, 5.0)                            # hoc O10 sau 1.5 cho dau vit M4 cua 4 chan lo 0.6 mm duoi de
    for x, y in P.PLATE_SCREWS: s -= cz(x, y, -10, 1, 1.25)                     # lo moi vit go 4x16
    for y in (7.5, 100.5): s -= cz(160, y, -10, 1, 1.25)
    return s

def duct(axis, c, a, b):
    """Mang nhua xe ranh 25 x 45, co nap. Ve doc Y roi xoay."""
    L, t = b - a, 1.5
    s = box(-DW / 2, DW / 2, 0, L, 0, t)
    pts = [(0, 0), (L, 0), (L, DH - 2)]
    n = int((L - 8) // 10); y = L - (L - n * 10 + 5) / 2
    for _ in range(n): pts += [(y, DH - 2), (y, 14), (y - 5, 14), (y - 5, DH - 2)]; y -= 10
    pts += [(0, DH - 2)]
    for x in (-DW / 2, DW / 2 - t): s += P.prism_yz(pts, x, x + t)
    s += box(-DW / 2, DW / 2, 0, L, DH - 2, DH)
    return (Pos(c, a, 0) if axis == "y" else Pos(a, c, 0) * Rot(0, 0, -90)) * s

def rail():
    """Ray DIN 35 x 7.5, ranh 18 x 6.2 buoc 25."""
    h, t = LIP, 1.0
    pts = [(-17.5, h), (-17.5, h - t), (-13.5, h - t), (-13.5, 0), (13.5, 0), (13.5, h - t), (17.5, h - t), (17.5, h), (12.5, h), (12.5, t), (-12.5, t), (-12.5, h)]
    L = RY1 - RY0; s = prism_xz(pts, 0, L)
    for k in range(int(L // 25)): s -= extrude(Pos(0, 12.5 + 25 * k + (L % 25) / 2, -1) * SlotOverall(18, 6.2, rotation=90), 3)
    return Pos(0, RY0, 0) * s

def _loc(x, y, z, ex, ez):
    """Dat he truc mo hinh: truc x cua mo hinh -> ex, truc z -> ez."""
    return Location(Plane(origin=(x, y, z), x_dir=ex, z_dir=ez))

def _tb():
    so = _imp("TB6600_va_kep_ray_Claus-Dieners.step").solids()
    m = next(q for q in so if 13000 < q.volume < 13500)
    return m, [q for q in so if q is not m]

def drivers():
    m, dr = _tb(); out = {}
    for k, y in enumerate(DRV_Y, 1):
        L = _loc(RX - .6, y, LIP - 2.3, (0, 0, 1), (-1, 0, 0)); g = []
        for q in dr:
            c = Pos(0, 0, .5) * L * q; c.color = Color("#1f8f4d" if q.bounding_box().min.X > 60 else "#23272b"); g.append(c)
        out[f"D_TB6600_{k}"] = (Compound(children=g), "#23272b"); out[f"23_kep_ray_tb6600_{k}"] = (L * m, "#27ae60")
    return out

def psu_clip():
    """Kep nguon to ong len ray: lay bien dang kep cua Claus Dieners, them ban bat vit M3. 2 cai giong nhau."""
    m, _ = _tb()
    s = (m & box(-10, 20, -21, -7, -24, 24)).solids()[0]
    s += box(11.5, 14.5, -7.5, 13, -21, 21)
    for z in (-16.25, 16.25):
        for a in (-3, 3): s -= P.cx(10, 16, 4, z + a, M3_CLR)
        s -= box(10, 16, 4 - M3_CLR, 4 + M3_CLR, z - 3, z + 3)
    return s

def psu_clips():
    c = psu_clip(); y1 = PSU_Y1
    a = _loc(RX + .6, y1 - 24 + 4, LIP - 2.3, (0, 0, 1), (1, 0, 0)) * c         # ban vit huong vao trong
    b = _loc(RX - .6, y1 - 102 - 4, LIP - 2.3, (0, 0, 1), (-1, 0, 0)) * c
    return a, b

def psu():
    ch = []
    for q in _imp("NES-75-24_Juan-Pablo-Garcia-Moreno.step").solids():
        c = _loc(RX + 48.75, PSU_Y1, LIP + 12.2, (0, -1, 0), (-1, 0, 0)) * q
        c.color = Color("#c3c9ce" if len(q.faces()) in (36, 1005) else "#222222" if len(q.faces()) == 32 else "#2e7d46"); ch.append(c)
    return Compound(children=ch)

def plc():
    ch = []
    for q in _imp("S7-1200-CPU1214C_Liam.step").solids():
        c = _loc(-RX + .5, PLC_Y, LIP - 5.0 + .2, (0, -1, 0), (0, 0, -1)) * q; c.color = Color("#3f4a52" if q.volume > 3e5 else "#8d99a3"); ch.append(c)
    return Compound(children=ch)

def mcb():
    ch = []
    for q in _imp("DZ47-63-2P_Matheus-Frasson.step").solids():
        c = _loc(RX + .5, MCB_Y, LIP - 5.1, (0, 1, 0), (0, 0, 1)) * q; b = q.bounding_box()
        c.color = Color("#1f6fd0" if b.max.Z > 72 else "#eceff1" if q.volume > 2e4 else "#b0b6bb"); ch.append(c)
    return Compound(children=ch)

def module_space():
    x, y0, y1, w, h = MOD
    return box(x - w / 2, x + w / 2, y0, y1, LIP + 2, LIP + 2 + h)

# ---- hop dieu khien 2 nut
def _face(u, y):
    """Diem tren mat nghieng: u do tu mep cao (phia may) xuong phia nguoi van hanh."""
    a = radians(TILT); return _loc(HX0 + u * cos(a), y, HZ0 - u * sin(a), (cos(a), 0, -sin(a)), (sin(a), 0, cos(a)))

def button_box():
    a = radians(TILT); t = HT
    s = prism_xz([(HX0, 0), (HX1, 0), (HX1, HZ1), (HX0, HZ0)], HY0, HY1)
    s = fillet(s.edges().filter_by(Axis.Z), 3)
    zi = lambda x: HZ0 - (x - HX0) * (HZ0 - HZ1) / (HX1 - HX0) - t / cos(a)
    s -= prism_xz([(HX0 + t, -1), (HX1 - t, -1), (HX1 - t, zi(HX1 - t)), (HX0 + t, zi(HX0 + t))], HY0 + t, HY1 - t)
    for sg, y in ((-1, HY0), (1, HY1)):                                        # tai bat vit go, 2 gan 45 do de in khong can support
        ya, yb = sorted((y - sg * .5, y + sg * 12)); s += box(148, 172, ya, yb, 0, 4)
        for x in (148, 169): s += P.prism_yz([(y - sg * .5, 3), (y + sg * 12, 3), (y - sg * .5, 15.5)], x, x + 3)
        s -= cz(160, y + sg * 6.5, -1, 5, 2.25)
    s -= box(173, 180, HY1 - t - 1, HY1 + 1, -1, 9)                             # cua day
    for y, tx in zip(BTN_Y, ("CHẠY", "DỪNG")):
        s -= _face(BTN_U, y) * Cylinder(8.1, 12)
        s -= _face(TXT_U, y) * Rot(0, 0, 90) * Pos(0, 0, -.6) * extrude(Text(tx, 8, font="Arial", font_style=FontStyle.BOLD, align=(Align.CENTER, Align.CENTER)), 2)
    return s

def buttons():
    """R16-503 tai ve; dai oc trong mo hinh sat vanh nen cat bot dung be day mat hop (2.5 mm)."""
    q = _imp("R16-503_Mehmet-Ciliz.step"); q = q.solids()[0]
    ring = Rot(90, 0, 0) * (Cylinder(9.5, HT + .05) - Cylinder(7.95, 5))
    q = q - Pos(0, 20.15 - HT / 2, 0) * ring
    cap = Pos(0, 24.5, 0) * Rot(90, 0, 0) * Cylinder(9.5, 4.0)                  # tach mui nut de to mau
    out = {}
    for n, y, col in (("D_nut_CHAY", BTN_Y[0], "#19c15a"), ("D_nut_DUNG", BTN_Y[1], "#e53935")):
        L = _face(BTN_U, y) * Rot(90, 0, 0) * Pos(0, -20.15, 0); ch = []
        for c, k in ((q & cap, col), (q - cap, "#1b1b1b")):
            for b in c.solids(): g = L * b; g.color = Color(k); ch.append(g)
        out[n] = (Compound(children=ch), col)
    return out

def assembly(full=True):
    A = {"00_tam_de_go": (plate(), "#d9b382")}
    for n, d in DUCTS.items(): A[n] = (duct(*d), "#8fa3ad")
    r = rail()
    A["R1_ray_tren"] = (Pos(-RX, 0, 0) * r, "#c9ced3"); A["R2_ray_duoi"] = (Pos(RX, 0, 0) * r, "#c9ced3")
    A["22_hop_nut"] = (button_box(), "#39424e")
    a, b = psu_clips(); A["24_kep_ray_nguon_1"] = (a, "#27ae60"); A["24_kep_ray_nguon_2"] = (b, "#27ae60")
    A["D_cho_module_loadcell"] = (module_space(), "#4a86e8")
    if full:
        A |= drivers() | buttons()
        A["D_nguon_24V_3A"] = (psu(), "#c3c9ce"); A["D_PLC_S7_1200"] = (plc(), "#3f4a52"); A["D_aptomat_2P"] = (mcb(), "#eceff1")
    return A

def export():
    import os
    D = os.path.join(P.HERE, ".."); m, _ = _tb()
    for n, s, rot in (("22_hop_nut", button_box(), Rot(180, 0, 0) * _face(0, 0).inverse()), ("23_kep_ray_tb6600", m, Rot(90, 0, 0)), ("24_kep_ray_nguon", psu_clip(), Rot(90, 0, 0))):
        q = rot * s; b = q.bounding_box(); q = Pos(-b.center().X, -b.center().Y, -b.min.Z) * q; b = q.bounding_box()
        print(n, len(s.solids()), s.is_valid, [round(v, 1) for v in b.size], round(s.volume / 1000, 1), "cm3")
        export_stl(q, f"{D}/STL/{n}.stl", tolerance=.03, angular_tolerance=.15); export_step(s, f"{D}/STEP/{n}.step")

if __name__ == "__main__": export()
