"""Quet va cham chi tiet chuyen dong voi phan con lai (boolean chinh xac)."""
from build123d import *
import build
from params import *
# cam bien hong ngoai: thay bang tru bao ngoai ren va dai oc (khat khe hon, boolean voi ren that mat hang chuc phut)
build.P.ir_sensor = lambda t: build.P.cx(-54, 0, 0, 0, IR_D / 2 + .05) + build.P.cx(-IR_OUT - t - 2 * IR_NUT_T - 1, -IR_OUT + 1, 0, 0, IR_NUT_D / 2)
A = build.assembly()
def hit(ms, stat):
    r = []
    for mn, m in ms:
        b = m.bounding_box()
        for n in stat:
            s = A[n][0]; q = s.bounding_box()
            if any(getattr(b.max, k) < getattr(q.min, k) or getattr(q.max, k) < getattr(b.min, k) for k in "XYZ"): continue
            i = m & s; v = sum(x.volume for x in i.solids()) if i else 0
            if v > .01: r.append((mn, n, round(v, 2)))
    return r
bad = []
st = [n for n in A if not n.startswith(("05", "11_coc"))]
for a in range(0, 90, 5): bad += [(a, *h) for h in hit([("05", Rot(0, 0, a) * A["05_dia_quay"][0])], st)]
print("dia quay 0..90 (buoc 5 do):", bad or "khong va cham"); bad = []
mv = ["17_khop_noi", "18_then_keo", "19_truc_vit"]; st = [n for n in A if n not in mv and not n.startswith("M2")]
for a in range(0, 360, 30):
    R = Pos(0, 0, AX_Z) * Rot(a, 0, 0) * Pos(0, 0, -AX_Z); bad += [(a, *h) for h in hit([(n, R * A[n][0]) for n in mv], st)]
print("truc vit 0..360 (buoc 30 do):", bad or "khong va cham")
# phan can (treo tren loadcell) khong duoc cham phan co dinh
fl = [n for n in A if n[:2] in ("13", "14", "15", "16", "17", "18", "19", "M2")]
fx = [n for n in A if n not in fl and n[0] != "V" and n[:2] != "LC"]
def gap(a, b):      # khe ho hop bao: can duoi cua khoang cach that, de khoi do cac cap o xa (ren cam bien rat nang)
    p, q = A[a][0].bounding_box(), A[b][0].bounding_box()
    return sum(max(getattr(p.min, k) - getattr(q.max, k), getattr(q.min, k) - getattr(p.max, k), 0) ** 2 for k in "XYZ") ** .5
best = (1e9,)
for g, a, b in sorted((gap(a, b), a, b) for a in fl for b in fx):
    if g >= best[0]: break
    best = min(best, (round(A[a][0].distance_to(A[b][0]), 2), a, b))
print("khe ho nho nhat phan can - phan co dinh:", best)
d = {n: s.volume for n, (s, c) in A.items()}
