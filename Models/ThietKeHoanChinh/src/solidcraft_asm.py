"""Sinh STEP tung cum + kich ban lenh de lap rap va tao Motion Study trong SolidCraft.
Chay truoc: python simulate.py --handling (quy dao coc troi va roi vao hoc lay tu mo phong vat ly)."""
import os, json
from math import cos, sin, radians, degrees, atan2, hypot, pi
from build123d import *
import build, panel, parts as P
from params import *
D = os.path.abspath(f"{P.HERE}/../SolidCraft/linh_kien").replace("\\", "/"); os.makedirs(D, exist_ok=True)
A = build.assembly() | panel.assembly()
CUPS = {"11_coc_dang_rot": (-R_PITCH, 0.), "11_coc_cho_1": (0., 66.5), "11_coc_cho_2": (0., 117.)}
for n, (x, y) in CUPS.items(): A[n] = (Pos(x, y, FLOOR_TOP) * P.cup(), A[n][1])     # chen dung thang; Motion Study dua ve tu the tren mang
def out(n, s, c):
    s.label = n; s.color = Color(c); export_step(s, f"{D}/{n}.step")
names = []
for n, (s, c) in A.items():
    if n[0] == "V": continue
    out(n, s, c); names.append(n)
vit = [s for n, (s, c) in A.items() if n[0] == "V"]
for s in vit: s.label = "vit"; s.color = Color("#aab0b6")
export_step(Compound(label="00_vit_lap_rap", children=vit), f"{D}/00_vit_lap_rap.step"); names.append("00_vit_lap_rap")
cmds = [{"command": "file.insert_step", "params": {"path": f"{D}/{n}.step"}} for n in names]
json.dump({"commands": cmds}, open(f"{D}/../1_chen_linh_kien.json", "w"))

# ---- khop
ROT = ["05_dia_quay"]; AUG = ["19_truc_vit", "17_khop_noi", "18_then_keo"]
moving = set(ROT + AUG + list(CUPS) + ["08_con_day_coc"])
fixed = [n for n in names if n not in moving]
j = [{"command": "occurrence.ground", "params": {"occurrence": f"{n}:1", "grounded": True}} for n in fixed]
B = "04_khay_tron:1"
def jc(t, name, a, b, o, z, x, **k):
    fr = lambda occ: {"occurrence": occ, "frame": {"origin": o, "z": z, "x": x}}
    return {"command": "joint.create", "params": dict(type=t, name=name, flip=True, a=fr(a), b=fr(b), quiet=True, **k)}
j.append(jc("revolute", "Dia quay", B, "05_dia_quay:1", [0, 0, 82], [0, 0, 1], [1, 0, 0]))
j.append(jc("revolute", "Truc vit", "14_than_cap_lieu:1", "19_truc_vit:1", [X0, 0, AX_Z], [1, 0, 0], [0, 1, 0]))
for n in AUG[1:]: j.append(jc("rigid", "Cung " + n, "19_truc_vit:1", n + ":1", [X0, 0, AX_Z], [1, 0, 0], [0, 1, 0]))
_, Ue, _ = P.chute_frame("entry")
j.append(jc("slider", "Con day", B, "08_con_day_coc:1", [0, *P.at_chute("entry", P.PUSH_U0, 10)], [0, *Ue], [1, 0, 0]))
for k, (n, (x, y)) in enumerate(CUPS.items(), 1):
    for t in "PT":
        j.append({"command": "solid.box", "params": {"length": .6, "width": .6, "height": .6, "center": [x + 12 + (t == "T") * 2, y, 81.5 + (n[-1] == "2") * .3], "operation": "new", "body_name": f"an_{t}{k}"}})
        j.append({"command": "component.create", "params": {"name": f"an_{t}{k}", "parent": "root", "activate": False}})
        j.append({"command": "component.move_bodies", "params": {"bodies": [f"an_{t}{k}"], "component": f"an_{t}{k}"}})
    j.append(jc("planar", f"Coc{k} XY", B, f"an_P{k}:1", [x, y, 80], [0, 0, 1], [1, 0, 0]))
    j.append(jc("revolute", f"Coc{k} nghieng", f"an_P{k}:1", f"an_T{k}:1", [x, y + 5, 80], [1, 0, 0], [0, 1, 0]))
    j.append(jc("slider", f"Coc{k} truot", f"an_T{k}:1", f"{n}:1", [x, y, 80], [0, -1, 0], [1, 0, 0]))
json.dump({"commands": j}, open(f"{D}/../2_khop.json", "w"))

# ---- motion study (1 buoc = 0.1 s)
DOSE, WAIT, IDX, SL = 45, 5, 16, 9
CYC = DOSE + WAIT + IDX + SL
N = 3 * CYC
cyc = lambda s: s - sin(2 * pi * s) / (2 * pi)
ep = [p for p in exit_path()]
def exit_xy(a):
    """vi tri coc khi hoc dia o goc a (do, 180..270)"""
    if a <= EX_T0: return (R_PITCH * cos(radians(a)), R_PITCH * sin(radians(a)))
    for p, q in zip(ep, ep[1:]):
        a0, a1 = degrees(atan2(p[1], p[0])) % 360, degrees(atan2(q[1], q[0])) % 360
        if p[0] < XE - 1e-6 and a <= a1: t = (a - a0) / (a1 - a0); return (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))
    xe, ye = next(p for p in ep if abs(p[0] - XE) < 1e-6)
    aa = degrees(atan2(ye, xe)) % 360; t = min(1, (a - aa) / max(1e-6, 268 - aa)); return (XE, ye + t * (-104.4 - ye))
W, AU, PU = [[0, 0]], [[0, 0]], []
XY = {k: [[], []] for k in (1, 2, 3)}; TI = {k: [[0, 0]] for k in (1, 2, 3)}; SLD = {k: [[0, 0]] for k in (1, 2, 3)}
start = list(CUPS.values()); endu = [145., 94.5, 44.]
for c in range(3):
    s0 = c * CYC
    AU += [[s0, -1800 * c], [s0 + 33, -1800 * c - 1620], [s0 + DOSE, -1800 * (c + 1)]]
    i0 = s0 + DOSE + WAIT
    for i in range(IDX + 1): W.append([i0 + i, 90 * c + 90 * cyc(i / IDX)])
ENT = json.load(open(f"{P.HERE}/../sim/result_handling.json"))["entry"]; I0 = DOSE + WAIT
for e in ENT:                                                   # dung tren cu/vanh khay: bo phan lun cua tiep xuc mem trong mo phong
    e[1] = max(e[1], P.PUSH_STOP)
    for q in (2, 8):
        h = hypot(e[q], e[q + 1])
        if e[q + 5] > .9999 and h > R_IN - CUP_OD / 2 - .05: e[q] *= (R_IN - CUP_OD / 2 - .05) / h; e[q + 1] *= (R_IN - CUP_OD / 2 - .05) / h
PU = [[0, ENT[0][1] - P.PUSH_U0]] + [[I0 + 10 * e[0], e[1] - P.PUSH_U0] for e in ENT]
W1 = [[I0 + 10 * e[0], e[14] - 90] for e in ENT]                # lan quay dau: goc dia that (tre hon bien dang dat vai do)
W = [[0, W1[0][1]]] + W1 + [[W1[-1][0] + 5, 90]] + [w for w in W if w[0] > I0 + IDX]
def pose(k, e):
    """tu the coc (tam day, truc) -> gia tri khop: dx, dy, goc huong nghieng, goc nghieng, truot"""
    cx_, cy_, cz_, ax, ay, az = e[2 + 6 * (k - 2):8 + 6 * (k - 2)]; h = hypot(ax, ay); th = atan2(h, az)
    if degrees(th) < .5: return None
    ps = atan2(ax, -ay); s = -(cz_ - FLOOR_TOP) / sin(th) - 5; q = 5 - (5 + s) * cos(th)
    return cx_ + q * sin(ps) - start[k - 1][0], cy_ - q * cos(ps) - start[k - 1][1], degrees(ps), degrees(th), s
PSI = {k: [[0, 0]] for k in (1, 2, 3)}
for k in (1, 2, 3):
    x0, y0 = start[k - 1]; pos = [(0, x0, y0)]
    if k > 1:                                                   # hai coc o ngo vao trong lan quay dau: theo mo phong vat ly
        v0 = pose(k, ENT[0]); pos = [(0, v0[0] + x0, v0[1] + y0)]; PSI[k] = [[0, v0[2]]]; TI[k] = [[0, v0[3]]]; SLD[k] = [[0, v0[4]]]; last = v0
        for e in ENT:
            st_ = I0 + 10 * e[0]; v = pose(k, e)
            if v is None:
                q = -last[4] * 1.; ps = radians(last[2]); c_ = e[2 + 6 * (k - 2):4 + 6 * (k - 2)]; v = (c_[0] + q * sin(ps) - x0, c_[1] - q * cos(ps) - y0, last[2], 0., last[4])
            pos.append((st_, v[0] + x0, v[1] + y0)); PSI[k].append([st_, v[2]]); TI[k].append([st_, v[3]]); SLD[k].append([st_, v[4]]); last = v
        se = I0 + 10 * ENT[-1][0]
        pos.append((se + 5, *((-R_PITCH, 0.) if k == 2 else (0., 66.5)))); SLD[k].append([se + 5, 0]); TI[k].append([se + 5, 0]); PSI[k] += [[se + 5, last[2]], [se + 15, 0]]
    for c in range(3):
        i0 = c * CYC + DOSE + WAIT
        if c == 0 and k == 1: pos += [(s, *exit_xy(180 + w)) for s, w in W1]; pos[0] = (0, *pos[1][1:])
        st = c - (k - 1)                                        # <0 dang cho, -1: hoc vao -> tram rot, 0: tram rot -> ra
        for i in range(IDX + 1):
            a = 90 * cyc(i / IDX)
            if c == 0: continue
            if st == -1: r = 66.5 + 1.5 * min(1, i / 8); pos.append((i0 + i, r * cos(radians(90 + a)), r * sin(radians(90 + a))))
            elif st == 0: pos.append((i0 + i, *exit_xy(180 + a)))
        if st == 0:
            e = i0 + IDX
            TI[k] += [[e, 0], [e + 2, 26]]; SLD[k] += [[e - 2, 0], [e - 1, .8], [e + 1, .8], [e + SL, endu[k - 1] - 5]]   # .8: dia day coc qua mep cua truoc khi nghieng
    XY[k][0] = [[s, round(x - x0, 4)] for s, x, y in pos]; XY[k][1] = [[s, round(y - y0, 4)] for s, x, y in pos]
def clean(p):
    d = {}
    for s, v in p: d[round(s, 3)] = round(v, 4)
    return [[s, d[s]] for s in sorted(d)]
keys = [{"joint": "Dia quay", "points": clean(W)}, {"joint": "Truc vit", "points": clean(AU)}, {"joint": "Con day", "points": clean(PU)}]
for k in (1, 2, 3):
    keys += [{"joint": f"Coc{k} XY", "index": i, "points": clean(XY[k][i])} for i in (0, 1)]
    if k > 1: keys.append({"joint": f"Coc{k} XY", "index": 2, "points": clean(PSI[k])})
    keys += [{"joint": f"Coc{k} nghieng", "points": clean(TI[k])}, {"joint": f"Coc{k} truot", "points": clean(SLD[k])}]
json.dump({"commands": [{"command": "motion.study", "params": {"name": "Chu trinh cap lieu - can - ra coc", "steps": N, "keys": keys}}]}, open(f"{D}/../3_motion.json", "w"))
print(len(names), "cum", N, "buoc")
