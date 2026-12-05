"""Kiem tra va cham: tam de + bang dien + hop nut voi nhau va voi may (boolean chinh xac tung khoi, loc truoc bang hop bao)."""
import itertools
import build, panel
from params import *
build.P.ir_sensor = lambda t: build.P.cx(-54, 0, 0, 0, IR_D / 2 + .05) + build.P.cx(-IR_OUT - t - 2 * IR_NUT_T - 1, -IR_OUT + 1, 0, 0, IR_NUT_D / 2)
A = {n: s for n, (s, c) in build.assembly().items()}; B = {n: s for n, (s, c) in panel.assembly().items()}
parts = lambda s: [(q, q.bounding_box()) for q in s.solids()]
SA, SB = {n: parts(s) for n, s in A.items()}, {n: parts(s) for n, s in B.items()}
def ov(p, q): return all(min(getattr(p.max, k), getattr(q.max, k)) - max(getattr(p.min, k), getattr(q.min, k)) > .01 for k in "XYZ")
def vol(a, b):
    v = 0
    for q, p in a:
        for r, o in b:
            if ov(p, o):
                i = q & r; v += sum(x.volume for x in i.solids()) if i else 0
    return v
for (na, a), (nb, b) in list(itertools.combinations(SB.items(), 2)) + [(x, y) for x in SA.items() for y in SB.items()]:
    v = vol(a, b)
    if v > .05: print("GIAO", na, nb, round(v, 2))
def bb_gap(p, q): return sum(max(getattr(p.min, k) - getattr(q.max, k), getattr(q.min, k) - getattr(p.max, k), 0) ** 2 for k in "XYZ") ** .5
g = [(round(bb_gap(A[a].bounding_box(), B[b].bounding_box()), 1), a, b) for a in A for b in B if b != "00_tam_de_go" and a[0] != "V"]
for d, a, b in sorted(g)[:14]: print(d, a, b, "| that:", round(A[a].distance_to(B[b]), 1))
