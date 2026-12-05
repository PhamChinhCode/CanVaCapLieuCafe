"""So do dau day (A3, 5 to). Moi day khai bao mot lan trong WIRES; ban ve, so chan va bang day deu lay tu do."""
import os, math, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon as MP
from matplotlib.backends.backend_pdf import PdfPages
H = os.path.dirname(os.path.abspath(__file__)); MM = 1 / 25.4; W, HT = 420, 297
plt.rcParams["font.family"] = "Arial"

# ------------------------------------------------------------------ du lieu
C = {"nau": ("nâu", "#8b4a1c"), "xd": ("xanh dương", "#1f6fd6"), "vl": ("vàng-xanh lá", "#5a9e1a"), "do": ("đỏ", "#d92525"), "den": ("đen", "#111111"),
     "trang": ("trắng", "#7a7f86"), "cam": ("cam", "#e07b00"), "dc": ("theo động cơ", "#7b3fb5"), "lc": ("theo loadcell", "#00838f"), "cb": ("theo cảm biến", "#00838f"),
     "xoan": ("cặp xoắn", "#00838f"), "luoi": ("lưới chống nhiễu", "#5a9e1a")}
T, G, D, P, K, N = "trên", "giữa", "dưới", "dọc phải", "khe máy", "tại chỗ"
WIRES = [  # so, tu, den, mau, tiet dien, duong di, ghi chu
    (101, "XP:L", "Q1:1", "nau", "0,75", [P], "dây phích cắm"), (102, "XP:N", "Q1:3", "xd", "0,75", [P], "dây phích cắm"),
    (103, "Q1:2", "G1:L", "nau", "0,75", [D], ""), (104, "Q1:4", "G1:N", "xd", "0,75", [D], ""),
    (201, "G1:V+", "X1:1b", "do", "0,75", [G], ""), (202, "X1:1a", "A1:L+", "do", "0,75", [T], "nuôi CPU"), (203, "X1:2b", "A1:3L+", "do", "0,75", [G], "nuôi ngõ ra"),
    (204, "X1:3b", "U1:VCC", "do", "0,75", [G], ""), (205, "X1:4b", "U2:VCC", "do", "0,75", [G], ""), (206, "X1:2a", "A2:24V", "do", "0,5", [T], ""), (207, "X1:3a", "A3:24V", "do", "0,5", [T], ""),
    (208, "X1:4a", "S1:1", "do", "0,5", [T, K], "cáp hộp nút"), (209, "S1:1", "S2:1", "do", "0,5", [N], "cầu trong hộp nút"), (210, "X1:5a", "B1:COM", "do", "0,5", [T, K], ""),
    (301, "G1:V-", "X1:6b", "den", "0,75", [G], ""), (302, "X1:6a", "A1:M", "den", "0,75", [T], ""), (303, "X1:7a", "A1:1M", "den", "0,5", [T], "chung ngõ vào"), (304, "X1:7b", "A1:3M", "den", "0,75", [G], "chung ngõ ra"),
    (305, "X1:8b", "U1:GND", "den", "0,75", [G], ""), (306, "X1:9b", "U2:GND", "den", "0,75", [G], ""), (307, "X1:10b", "U1:PUL-", "den", "0,5", [G], ""), (308, "U1:PUL-", "U1:DIR-", "den", "0,5", [N], "cầu tại driver"),
    (309, "X1:11b", "U2:PUL-", "den", "0,5", [G], ""), (310, "U2:PUL-", "U2:DIR-", "den", "0,5", [N], "cầu tại driver"), (311, "X1:8a", "A2:0V", "den", "0,5", [T], ""), (312, "X1:9a", "A3:0V", "den", "0,5", [T], ""),
    (313, "X1:10a", "S1:–", "den", "0,5", [T, K], "cáp hộp nút"), (314, "S1:–", "S2:–", "den", "0,5", [N], "cầu trong hộp nút"),
    (401, "XP:PE", "X1:12a", "vl", "0,75", [P, T], "dây phích cắm"), (402, "X1:12b", "G1:PE", "vl", "0,75", [G], "nối đất vỏ nguồn"), (403, "X1:13a", "A1:FE", "vl", "0,75", [T], "đất chức năng"), (404, "BW:lưới", "X1:13b", "luoi", "—", [K, T], "chỉ nối đầu này"),
    (501, "S1:2", "A1:I0.0", "trang", "0,5", [K, T], "cáp hộp nút"), (502, "S2:2", "A1:I0.1", "trang", "0,5", [K, T], "cáp hộp nút"), (503, "B1:NO", "A1:I0.2", "trang", "0,5", [K, T], ""), (504, "A3:OUT", "A1:I0.3", "trang", "0,5", [T], ""),
    (505, "B2:nâu", "A3:5V", "cb", "0,25", [K, T], "+5 V"), (506, "B2:xanh", "A3:GND5", "cb", "0,25", [K, T], "0 V"), (507, "B2:đen", "A3:IN", "cb", "0,25", [K, T], "tín hiệu NPN"),
    (601, "A1:Q0.0", "U1:PUL+", "cam", "0,5", [G], "qua R1 2,2 kΩ"), (602, "A1:Q0.1", "U1:DIR+", "cam", "0,5", [G], "qua R2 2,2 kΩ"), (603, "A1:Q0.2", "U2:PUL+", "cam", "0,5", [G], "qua R3 2,2 kΩ"), (604, "A1:Q0.3", "U2:DIR+", "cam", "0,5", [G], "qua R4 2,2 kΩ"),
    (605, "A1:Q0.4", "S1:+", "cam", "0,5", [G, K], "qua R5 2,2 kΩ"), (606, "A1:Q0.5", "S2:+", "cam", "0,5", [G, K], "qua R6 2,2 kΩ"),
] + [(700 + 4 * u + i, f"U{u + 1}:{p}", f"M{u + 1}:{p}", "dc", "0,5", [D, K], "cuộn " + p[0]) for u in (0, 1) for i, p in enumerate(("A+", "A-", "B+", "B-"), 1)] + [
    (801, "BW:E+", "A2:E+", "lc", "—", [K, T], "thường màu đỏ"), (802, "BW:E-", "A2:E-", "lc", "—", [K, T], "thường màu đen"), (803, "BW:S+", "A2:S+", "lc", "—", [K, T], "thường xanh lá"), (804, "BW:S-", "A2:S-", "lc", "—", [K, T], "thường màu trắng"),
    (805, "A2:AO", "A1:AI0", "xoan", "0,25", [T], "0–10 V"), (806, "A2:AGND", "A1:2M", "xoan", "0,25", [T], "0 V của tín hiệu"), (807, "A1:2M", "A1:AI1", "xoan", "0,25", [N], "nối tắt ngõ không dùng")]
BY = {w[0]: w for w in WIRES}
TB = ["ENA-", "ENA+", "DIR-", "DIR+", "PUL-", "PUL+", "B-", "B+", "A-", "A+", "GND", "VCC"]
DEV = {  # ten, cac chan theo thu tu
    "XP": ("Phích cắm 220 V", ["L", "N", "PE"]), "Q1": ("Aptomat 2P", ["1", "3", "2", "4"]), "G1": ("Nguồn S-75-24", ["L", "N", "PE", "V-", "V+"]),
    "X1": ("Cầu đấu", [f"{i}{s}" for s in "ab" for i in range(1, 14)]),
    "A1": ("PLC CPU 1214C DC/DC/DC", ["L+", "M", "FE", "L+ra", "Mra", "1M"] + [f"I0.{i}" for i in range(8)] + [f"I1.{i}" for i in range(6)] + ["3L+", "3M"] + [f"Q0.{i}" for i in range(8)] + ["Q1.0", "Q1.1"]),
    "CB": ("Board CB 1241 RS485", ["T/RA", "TA", "T/RB", "TB"]), "U1": ("TB6600 đĩa quay", TB), "U2": ("TB6600 trục vít", TB),
    "M1": ("Động cơ đĩa", ["A+", "A-", "B+", "B-"]), "M2": ("Động cơ trục vít", ["A+", "A-", "B+", "B-"]),
    "A2": ("Module loadcell", ["24V", "0V", "A", "B", "E+", "E-", "S+", "S-"]), "A3": ("Mạch 5 V + chuyển mức", ["24V", "0V", "OUT", "5V", "GND5", "IN"]),
    "S1": ("Nút CHẠY", ["1", "2", "+", "–"]), "S2": ("Nút DỪNG", ["1", "2", "+", "–"]), "B1": ("Công tắc hành trình", ["COM", "NO", "NC"]),
    "B2": ("Cảm biến cốc E18-D80NK", ["nâu", "xanh", "đen"]), "BW": ("Loadcell", ["E+", "E-", "S+", "S-", "lưới"])}
FREE = ({"A1:L+ra", "A1:Mra", "B1:NC", "X1:5b", "X1:11a", "A1:Q0.6", "A1:Q0.7", "A1:Q1.0", "A1:Q1.1"} | {f"A1:I0.{i}" for i in range(4, 8)}
        | {f"A1:I1.{i}" for i in range(6)} | {f"U{u}:ENA{s}" for u in (1, 2) for s in "+-"})          # chan co y de trong
AT = collections.defaultdict(list)
for n, a, b, *_ in WIRES: AT[a].append(n); AT[b].append(n)

# vi tri (Y, X) tren tam de de uoc luong chieu dai; phan tren may cong them 250 chieu cao
POS = dict(XP=(470, 189), Q1=(425, 90), G1=(377, 90), X1=(172, -90), A1=(386, -90), CB=(386, -90), A2=(289, -90), A3=(236, -90), U1=(146, 90), U2=(195, 90),
           S1=(36, 160), S2=(72, 160), B1=(-27, 0), B2=(-100, 60), BW=(60, -60), M1=(0, 0), M2=(60, -150))
def length(w):
    if w[5] == [N]: return 100
    d = [x.split(":")[0] for x in w[1:3]]; a, b = (POS[x] for x in d); up = 250 if {"M1", "M2", "B1", "B2", "BW"} & set(d) else 0
    return math.ceil((abs(a[0] - b[0]) + abs(a[1] - b[1]) + (120 if K in w[5] or P in w[5] else 0) + 200 + up) / 50) * 50

def check():
    pins = {f"{d}:{p}" for d, (_, ps) in DEV.items() for p in ps}; used = set(AT)
    assert len(BY) == len(WIRES), "trung so day"; assert not used - pins, used - pins
    assert pins - used == FREE, (pins - used) ^ FREE
    for p, l in AT.items(): assert len(l) <= (1 if p[:2] == "X1" else 2), (p, l)
    par = {p: p for p in pins}                                  # gom cac diem cung the
    def r(p):
        while par[p] != p: p = par[p]
        return p
    def j(a, b): par[r(a)] = r(b)
    for lo, hi in ((1, 5), (6, 11), (12, 13)):
        for i in range(lo, hi + 1):
            for s in "ab": j(f"X1:{i}{s}", f"X1:{lo}a")
    for w in WIRES:
        if not 601 <= w[0] <= 606: j(w[1], w[2])
    net = lambda p: {q for q in pins if r(q) == r(p)}
    x = lambda a, b: {f"X1:{i}{s}" for i in range(a, b) for s in "ab"}
    assert net("G1:V+") == x(1, 6) | {"G1:V+", "A1:L+", "A1:3L+", "U1:VCC", "U2:VCC", "A2:24V", "A3:24V", "S1:1", "S2:1", "B1:COM"}
    assert net("G1:V-") == x(6, 12) | {"G1:V-", "A1:M", "A1:1M", "A1:3M", "U1:GND", "U2:GND", "U1:PUL-", "U1:DIR-", "U2:PUL-", "U2:DIR-", "A2:0V", "A3:0V", "S1:–", "S2:–"}
    assert net("XP:PE") == x(12, 14) | {"XP:PE", "G1:PE", "A1:FE", "BW:lưới"}
    for a in ("XP:L", "XP:N", "Q1:2", "Q1:4"): assert len(net(a)) == 2
    print(len(WIRES), "day;", len(used), "chan da noi;", len(FREE), "chan de trong; 24V/0V/PE/220V tach biet: OK")

# ------------------------------------------------------------------ ve
DRAWN = collections.Counter()
RED, BLK, GRN = "#d92525", "#111111", "#5a9e1a"
COL = dict(A1=("#a8e3e6", "#12949b"), A2=("#b9cdfa", "#2f62d9"), A3=("#d9c8f5", "#7b3fb5"), U=("#ffe873", "#c79a00"), G1=("#ffc98a", "#e07b00"), Q1=("#f6a6a0", "#d32f2f"), S=("#dfe4e8", "#333"), M=("#e3e6e9", "#333"))
class Sheet:
    def __init__(s, k, title, sub):
        s.f = plt.figure(figsize=(W * MM, HT * MM)); s.a = s.f.add_axes([0, 0, 1, 1]); s.a.set_xlim(0, W); s.a.set_ylim(0, HT); s.a.axis("off"); s.k = k; s.p = {}
        s.a.add_patch(Rectangle((8, 8), W - 16, HT - 16, fill=False, lw=1)); s.t(14, 281, title, 14, weight="bold"); s.t(14, 274, sub, 8, color="#444"); s.t(W - 12, 11.5, f"Tờ {k} / 5", 8, ha="right")
    def t(s, x, y, v, fs=7, **k): k.setdefault("va", "center"); s.a.text(x, y, v, fontsize=fs, zorder=k.pop("z", 9), **k)
    def dot(s, x, y, c=BLK): s.a.add_patch(Circle((x, y), .95, fc=c, ec=c, zorder=8))
    def box(s, x0, y0, x1, y1, fc, ec, t="", fs=8, ls="-"):
        s.a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=1.2, zorder=3, ls=ls)); s.t((x0 + x1) / 2, (y0 + y1) / 2, t, fs, ha="center", weight="bold", linespacing=1.35)
    def pin(s, n, x, y, side=None, lab=None, fs=6.8):
        s.p[n] = (x, y); s.a.add_patch(Circle((x, y), .9, fc="w", ec="#111", lw=.9, zorder=8))
        if side:
            dx, dy, ha, va = {"t": (0, -2, "center", "top"), "b": (0, 2, "center", "bottom"), "l": (2, 0, "left", "center"), "r": (-2, 0, "right", "center")}[side]
            s.t(x + dx, y + dy, n.split(":")[1].replace("-", "–") if lab is None else lab, fs, ha=ha, va=va)
    def seg(s, pts, col=BLK, lw=1.3): s.a.plot(*zip(*pts), color=col, lw=lw, zorder=5, solid_capstyle="butt")
    def w(s, n, *mid, at=None):
        """Ve day so n tu chan dau qua cac diem giua toi chan cuoi; chi cho phep doan ngang/doc."""
        _, a, b, c, *_ = BY[n]; pts = [s.p[a], *mid, s.p[b]]; DRAWN[n] += 1; L = list(zip(pts, pts[1:]))
        for q, r in L: assert abs(q[0] - r[0]) < 1e-6 or abs(q[1] - r[1]) < 1e-6, (n, q, r)
        s.seg(pts, C[c][1]); q, r = max(L, key=lambda e: math.dist(*e)); x, y = at or ((q[0] + r[0]) / 2, (q[1] + r[1]) / 2)
        s.t(x, y, str(n), 6.8, ha="center", color=C[c][1], weight="bold", rotation=90 if abs(q[0] - r[0]) < 1e-6 else 0, bbox=dict(fc="w", ec="none", pad=.6), z=7)
    def rail(s, x0, x1, y, col, t): s.a.plot([x0, x1], [y, y], color=col, lw=3, zorder=4); s.t(x0 - 2, y, t, 8, ha="right", color=col, weight="bold")
    def rp(s, n, x, y, up=True): s.pin(f"X1:{n}", x, y); s.t(x, y + (3.4 if up else -3.4), f"X1:{n}", 6, ha="center")
    def res(s, x, y, t): s.a.add_patch(Rectangle((x - 1.8, y - 5), 3.6, 10, fc="w", ec="#111", lw=1, zorder=7)); s.t(x + 3, y, t, 6.5, ha="left")
    def table(s, x, y, cols, rows, rh=5, fs=6.6):
        tw = sum(c for _, c in cols); s.a.add_patch(Rectangle((x, y - rh), tw, rh, fc="#2f3e4d", ec="none")); xx = x
        for t, c in cols: s.t(xx + 1.2, y - rh / 2, t, fs, color="w", weight="bold"); xx += c
        for r in rows:
            y -= rh; xx = x
            for v, (_, c) in zip(r, cols):
                v, col = v if isinstance(v, tuple) else (v, "#111"); s.t(xx + 1.2, y - rh / 2, v, fs, color=col); xx += c
            s.a.plot([x, x + tw], [y - rh] * 2, color="#bbb", lw=.5)
        return y - rh
    def notes(s, x, y, l, dy=5.6, fs=7.4):
        for t in l: s.t(x, y, "•  " + t.replace("\n", "\n    "), fs, va="top", linespacing=1.35); y -= dy + 3.7 * t.count("\n")
        return y
    def save(s, pdf, name): s.f.savefig(os.path.join(H, f"dau_day_{s.k}_{name}.png"), dpi=170); pdf.savefig(s.f); plt.close(s.f)

def sheet1(pdf):
    s = Sheet(1, "CẤP NGUỒN: 220 V, 24 V, 0 V VÀ NỐI ĐẤT", "Mỗi dây có một số; dán số này ở cả hai đầu dây. X1 là cầu đấu chia nguồn: thanh đỏ = chân 1–5, thanh đen = chân 6–11, thanh xanh = chân 12–13.")
    y24, y0, ype = 238, 96, 66
    s.rail(152, 404, y24, RED, "24 V"); s.rail(152, 404, y0, BLK, "0 V"); s.rail(152, 404, ype, GRN, "PE")
    s.box(14, 150, 36, 190, *COL["S"], "XP\nPhích\n220 V", 7.5)
    for n, y in (("L", 182), ("N", 170), ("PE", 156)): s.pin(f"XP:{n}", 36, y, "r")
    s.box(54, 160, 84, 192, *COL["Q1"], "Q1\nAptomat\n2P C6/C10", 7)
    for n, x, y, d in (("1", 54, 182, "l"), ("3", 54, 170, "l"), ("2", 84, 182, "r"), ("4", 84, 170, "r")): s.pin(f"Q1:{n}", x, y, d)
    s.box(102, 148, 134, 196, *COL["G1"], "G1\nS-75-24\n24 V – 3 A", 7.5)
    for n, x, y, d in (("L", 102, 182, "l"), ("N", 102, 170, "l"), ("V+", 126, 196, "t"), ("V-", 126, 148, "b"), ("PE", 110, 148, "b")): s.pin(f"G1:{n}", x, y, d)
    for n in (101, 102, 103, 104): s.w(n)
    s.rp("1b", 158, y24); s.rp("6b", 158, y0, False); s.rp("12a", 158, ype); s.rp("12b", 172, ype, False)
    s.w(201, (126, 216), (158, 216), at=(142, 216)); s.w(301, (126, 126), (158, 126), at=(142, 126)); s.w(401, (44, 156), (44, 52), (158, 52), at=(96, 52)); s.w(402, (172, 80), (110, 80))
    s.box(180, 148, 244, 196, *COL["A1"], "A1\nPLC S7-1200\nCPU 1214C DC/DC/DC", 8)
    for n, l, x in (("1a", "L+", 190), ("2b", "3L+", 232)): s.pin(f"A1:{l}", x, 196, "t"); s.rp(n, x, y24)
    for n, l, x in (("6a", "M", 188), ("7a", "1M", 202), ("7b", "3M", 222)): s.pin(f"A1:{l}", x, 148, "b"); s.rp(n, x, y0, False)
    s.pin("A1:FE", 238, 148, "b", "PE"); s.rp("13a", 238, ype, False)
    for n in (202, 203, 302, 303, 304): s.w(n)
    s.w(403, at=(238, 122))
    for k, (u, t, x) in enumerate((("U1", "TB6600\nđĩa quay", 254), ("U2", "TB6600\ntrục vít", 284))):
        s.box(x, 148, x + 24, 196, *COL["U"], u + "\n" + t, 7.5); s.pin(f"{u}:VCC", x + 12, 196, "t"); s.pin(f"{u}:GND", x + 12, 148, "b"); s.rp(f"{3 + k}b", x + 12, y24); s.rp(f"{8 + k}b", x + 12, y0, False); s.w(204 + k); s.w(305 + k)
    for u, t, x, a, b, p, q in (("A2", "Module\nloadcell", 314, "2a", "8a", 206, 311), ("A3", "Mạch 5 V\nchuyển mức", 344, "3a", "9a", 207, 312)):
        s.box(x, 148, x + 24, 196, *COL[u], u + "\n" + t, 7); s.pin(f"{u}:24V", x + 12, 196, "t", "24 V"); s.pin(f"{u}:0V", x + 12, 148, "b", "0 V"); s.rp(a, x + 12, y24); s.rp(b, x + 12, y0, False); s.w(p); s.w(q)
    s.box(374, 148, 402, 196, *COL["S"], "Nút nhấn,\ncông tắc\nhành trình,\nđèn nút:\nxem tờ 2", 7)
    s.t(388, y24 - 6, "208 · 210  →  tờ 2", 7, ha="center", color=RED); s.t(388, y0 + 6, "307 · 309 · 313  →  tờ 2", 7, ha="center")
    s.t(320, ype - 7, "Chân 13b: lưới chống nhiễu của loadcell (dây 404)  →  tờ 3", 7, ha="center", color=GRN)
    s.t(14, 42, "Cần chú ý", 9, weight="bold")
    s.notes(14, 38, ["Rút phích cắm trước khi mở nắp hoặc chạm vào Q1 và G1. Gạt aptomat xuống thì chân 1 và 3 của Q1 vẫn còn điện 220 V.", "Phích cắm 2 chấu không có dây đất. Dùng phích và ổ cắm 3 chấu, ổ cắm phải có đất thật.",
                     "Mỗi driver lấy nguồn bằng cặp dây riêng từ X1, không nối chuyền từ driver này sang driver kia.", "Bấm đầu cos ống cho mọi đầu dây nhiều sợi. Mỗi lỗ kẹp của X1 chỉ nhận một dây; các chân cùng màu nối nhau bằng thanh cầu."], 5.6)
    s.save(pdf, "cap_nguon")

def sheet2(pdf):
    s = Sheet(2, "NGÕ VÀO VÀ NGÕ RA CỦA PLC", "Ngõ vào kiểu sink: 1M nối 0 V, tiếp điểm đưa 24 V vào. Ngõ ra transistor cấp 24 V: 3L+ nối 24 V, 3M nối 0 V (xem tờ 1).")
    y24 = 254; s.rail(34, 222, y24, RED, "24 V"); s.box(22, 152, 222, 178, *COL["A1"], "A1   PLC S7-1200 – CPU 1214C DC/DC/DC", 9)
    for a, b, x, t in (("S1:1", "S1:2", 42, "S1\nCHẠY"), ("S2:1", "S2:2", 82, "S2\nDỪNG"), ("B1:COM", "B1:NO", 122, "B1 công tắc\nhành trình\n(NC để trống)")):
        s.pin(a, x, 230); s.pin(b, x, 212); s.seg([(x, 230), (x, 225)]); s.seg([(x, 217), (x - 4, 226)], lw=1.6); s.seg([(x, 212), (x, 217)]); s.t(x + 4, 221, t, 7, linespacing=1.3)
        for p, y in ((a, 233), (b, 209)): s.t(x + 2, y, p.split(":")[1], 6.3)
    s.rp("4a", 42, y24); s.rp("5a", 122, y24); s.w(208); s.w(209, (42, 238), (82, 238), at=(62, 238)); s.dot(42, 238, RED); s.w(210)
    s.box(162, 208, 200, 234, *COL["A3"], "A3\nchuyển mức\n(chi tiết tờ 3)", 7); s.pin("A3:24V", 181, 234, "t", "24 V"); s.pin("A3:OUT", 181, 208, "b"); s.rp("3a", 181, y24); s.w(207)
    for i, x in enumerate((42, 82, 122, 181)): s.pin(f"A1:I0.{i}", x, 178, "t", fs=8); s.w(501 + i)
    y0 = 52; s.rail(34, 222, y0, BLK, "0 V")
    for u, x, a, b, t in (("U1", 34, 0, 601, "U1  TB6600\nđĩa quay"), ("U2", 94, 2, 603, "U2  TB6600\ntrục vít")):
        s.box(x, 78, x + 44, 106, *COL["U"], t, 7.5)
        for i, p in enumerate(("PUL", "DIR")):
            X = x + 9 + 26 * i; s.pin(f"A1:Q0.{a + i}", X, 152, "b", fs=8); s.pin(f"{u}:{p}+", X, 106, "t"); s.pin(f"{u}:{p}-", X, 78, "b"); s.w(b + i, at=(X, 141)); s.res(X, 124, f"R{a + i + 1}")
    for n, m, x, q in ((307, 308, 43, "10b"), (309, 310, 103, "11b")): s.rp(q, x, y0, False); s.w(n, at=(x, 60)); s.w(m, (x, 70), (x + 26, 70), at=(x + 13, 70)); s.dot(x, 70)
    for i, (x, t, c) in enumerate(((162, "Đèn\nCHẠY", "#19c15a"), (198, "Đèn\nDỪNG", "#e53935")), 1):
        s.pin(f"A1:Q0.{3 + i}", x, 152, "b", fs=8); s.pin(f"S{i}:+", x, 104); s.pin(f"S{i}:–", x, 84); s.w(604 + i, at=(x, 141)); s.res(x, 124, f"R{4 + i}")
        s.seg([(x, 104), (x, 84)]); s.a.add_patch(MP([(x - 4, 97), (x + 4, 97), (x, 91)], fc=c, ec=BLK, zorder=7)); s.seg([(x - 4, 91), (x + 4, 91)], lw=1.5)
        s.t(x + 2, 107, f"S{i} +", 6.3); s.t(x + 2, 81, f"S{i} –", 6.3); s.t(x + 6, 94, t, 7, linespacing=1.3)
    s.rp("10a", 162, y0, False); s.w(313, at=(162, 61)); s.w(314, (162, 72), (198, 72), at=(180, 72)); s.dot(162, 72)
    s.t(14, 37, "R1 … R6 = 2,2 kΩ – 0,5 W. Hàn nối tiếp sát driver (R1–R4) và trong hộp nút (R5, R6), bọc ống co nhiệt. ENA+ và ENA– để trống.", 7.3)
    s.t(236, 262, "Vị trí chân trên PLC", 9, weight="bold")
    I = [("I0.0", "X10 – 7", "501", "Nút CHẠY", "1 = đang nhấn"), ("I0.1", "X10 – 8", "502", "Nút DỪNG", "1 = đang nhấn"), ("I0.2", "X10 – 9", "503", "Công tắc hành trình", "1 = đĩa ở trạm"), ("I0.3", "X10 – 10", "504", "Cảm biến cốc", "1 = có cốc"),
         ("Q0.0", "X12 – 3", "601", "U1 PUL+ (đĩa)", "xung PTO 1"), ("Q0.1", "X12 – 4", "602", "U1 DIR+ (đĩa)", "chiều PTO 1"), ("Q0.2", "X12 – 5", "603", "U2 PUL+ (trục vít)", "xung PTO 2"), ("Q0.3", "X12 – 6", "604", "U2 DIR+ (trục vít)", "chiều PTO 2"), ("Q0.4", "X12 – 7", "605", "Đèn CHẠY", ""), ("Q0.5", "X12 – 8", "606", "Đèn DỪNG", ""),
         ("L+", "X10 – 1", "202", "Nuôi CPU", "24 V"), ("M", "X10 – 2", "302", "Nuôi CPU", "0 V"), ("PE", "X10 – 3", "403", "Đất chức năng", ""), ("1M", "X10 – 6", "303", "Chung ngõ vào", "0 V"), ("3L+", "X12 – 1", "203", "Nuôi ngõ ra", "24 V"), ("3M", "X12 – 2", "304", "Chung ngõ ra", "0 V")]
    y = s.table(236, 258, [("Chân", 16), ("Cầu đấu", 24), ("Dây", 16), ("Nối với", 56), ("Ghi chú", 52)], I, 5.4, 7)
    s.t(236, y - 8, "Cần chú ý", 9, weight="bold")
    s.notes(236, y - 13, ["Bảng trên dùng cho CPU 1214C DC/DC/DC (6ES7 214-1AG…). Trước khi nối, đọc tên in cạnh\ntừng chân trên PLC của bạn. Loại AC/DC/Relay không dùng được sơ đồ này.", "X10 chân 4 và 5 là nguồn cảm biến do PLC cấp ra. Để trống, không nối với 24 V của G1.",
        "TB6600 ghi ngõ vào 3,3–24 V thì có thể bỏ R1–R4; loại chỉ ghi 5 V thì bắt buộc có điện trở.\nGiữ điện trở là cách an toàn cho cả hai loại.", "Với 2,2 kΩ, dòng qua opto của driver khoảng 9 mA, qua đèn nút 3 V khoảng 9,5 mA.", "Đèn nút có cực. Thử bằng 2 pin AA (3 V) để tìm chân +. Nếu đèn của bạn là loại 24 V thì bỏ R5, R6.",
        "Nút DỪNG dùng tiếp điểm hở: đứt dây thì PLC không biết. Nút này không phải nút dừng khẩn cấp;\nkhi nguy hiểm hãy gạt aptomat.", "KW12-3: đo thông mạch để tìm chân. COM–NO chỉ thông khi con lăn bị nhấn."], 6.4, 7.3)
    s.save(pdf, "vao_ra_plc")

def sheet3(pdf):
    s = Sheet(3, "ĐỘNG CƠ, LOADCELL VÀ CẢM BIẾN CỐC", "Nguồn của U1, U2, A2, A3 xem tờ 1. Tín hiệu xung và chiều xem tờ 2.")
    s.t(14, 264, "A. Động cơ bước", 9, weight="bold")
    for u, x, t, m in ((1, 18, "U1\nTB6600\nđĩa quay", "M1\nNEMA 17\nđĩa quay"), (2, 112, "U2\nTB6600\ntrục vít", "M2\nNEMA 17\ntrục vít")):
        s.box(x, 206, x + 28, 258, *COL["U"], t, 7.2); s.box(x + 56, 206, x + 86, 258, *COL["M"], m, 7.2)
        for i, p in enumerate(("A+", "A-", "B+", "B-")): y = 251 - 12.5 * i; s.pin(f"U{u}:{p}", x + 28, y, "r"); s.pin(f"M{u}:{p}", x + 56, y, "l"); s.w(700 + 4 * (u - 1) + i + 1)
    s.notes(14, 201, ["Tìm cặp cuộn: hai dây động cơ đo thấy thông nhau (vài ôm) là một cuộn. Một cuộn vào A+/A–, cuộn kia vào B+/B–.", "Động cơ quay ngược: đảo A+ với A–, hoặc đổi chiều trong chương trình. Rung mà không quay: hai cuộn bị lẫn.", "Không rút dây động cơ khi driver đang có điện: driver có thể hỏng."], 5.4, 7.2)
    s.t(222, 264, "B. Gạt công tắc trên TB6600 (làm khi đã tắt điện)", 9, weight="bold")
    for u, x, t, cfg in ((0, 226, "Vi bước 8 = 1600 xung/vòng", (0, 1, 0)), (1, 290, "Dòng 1,5 A", (1, 1, 0))):
        s.a.add_patch(Rectangle((x, 226), 42, 26, fc="#c62828", ec="#7f1d1d", zorder=3)); s.t(x + 21, 222, t, 7.5, ha="center", weight="bold")
        for i, on in enumerate(cfg):
            X = x + 8 + 13 * i; s.a.add_patch(Rectangle((X - 3, 231), 6, 14, fc="#eee", ec="#333", zorder=4)); s.a.add_patch(Rectangle((X - 3, 238 if on else 231), 6, 7, fc="#222", zorder=5))
            s.t(X, 248.5, "ON" if on else "OFF", 6.5, ha="center", color="w", weight="bold"); s.t(X, 228.5, f"S{i + 1 + 3 * u}", 6.3, ha="center", color="w")
    s.notes(222, 216, ["Gạt U1 và U2 giống nhau. Bảng này theo tài liệu TB6600 loại 4 A phổ biến; một số hãng in khác.\nLuôn theo bảng in trên vỏ driver của bạn.", "Nếu động cơ nóng quá mà vẫn đủ lực thì giảm xuống 1,0 A (S4 ON, S5 OFF, S6 ON).", "Nguồn 3 A: chương trình không cho đĩa và trục vít quay cùng lúc."], 5.4, 7.2)
    s.a.plot([14, 406], [180, 180], color="#bbb", lw=.7)
    s.t(14, 173, "C. Loadcell, module A2 và RS485", 9, weight="bold")
    s.box(18, 84, 46, 162, *COL["M"], "BW\nLoadcell", 7.5); s.box(86, 84, 126, 162, *COL["A2"], "A2\nModule\nloadcell\n(bạn tự\nthiết kế)", 7.5, "--"); s.box(160, 84, 204, 162, *COL["A1"], "CB 1241\nRS485\n(cắm mặt\ntrước PLC)", 7.5, "--")
    for i, p in enumerate(("E+", "E-", "S+", "S-")): y = 155 - 13 * i; s.pin(f"BW:{p}", 46, y, "r"); s.pin(f"A2:{p}", 86, y, "l"); s.w(801 + i, at=(69, y))
    s.pin("BW:lưới", 46, 94, "r"); s.rp("13b", 72, 76, False); s.w(404, (72, 94), at=(60, 94)); s.t(72, 68.5, "đất PE", 6.5, ha="center", color=GRN)
    s.a.add_patch(Rectangle((52, 91), 3, 68, fc="none", ec=GRN, lw=1, ls="--", zorder=4))
    for p, q, y, n in (("A", "T/RA", 150, 805), ("B", "T/RB", 120, 806)): s.pin(f"A2:{p}", 126, y, "r"); s.pin(f"CB:{q}", 160, y, "l"); s.w(n, at=(137, y))
    for q, n, y, y1 in (("TA", 807, 136, 150), ("TB", 808, 106, 120)): s.pin(f"CB:{q}", 160, y, "l"); s.w(n, (150, y1), (150, y), at=(150, (y + y1) / 2)); s.dot(150, y1, C["xoan"][1])
    s.notes(14, 62, ["Khung nét đứt phụ thuộc module của bạn. Nếu dùng RS485 phải mua thêm board CB 1241 (6ES7 241-1CH30-1XB0).", "Nếu A2 xuất 0–10 V: bỏ CB 1241 và dây 805–808; nối ngõ ra vào AI 0 (X11 chân 2), 0 V vào 2M (X11 chân 1).", "Nhiều hãng đặt tên A và B ngược nhau. Không có truyền thông thì đảo 805 với 806.",
        "Màu dây loadcell thường là đỏ E+, đen E–, xanh lá S+, trắng S–. Xem tem của loadcell thật.", "Lưới chống nhiễu chỉ nối đất ở một đầu. Không đi dây loadcell cùng máng với dây động cơ.", "Module A2 phải chạy được bằng 24 V, hoặc có mạch hạ áp riêng."], 6.2, 7.2)
    s.t(222, 173, "D. Cảm biến cốc B2 và mạch A3 (5 V + chuyển mức)", 9, weight="bold")
    s.a.add_patch(Rectangle((272, 80), 124, 86, fc="#f4eefc", ec=COL["A3"][1], lw=1.2, zorder=1)); s.t(392, 85, "A3", 10, ha="right", weight="bold", color=COL["A3"][1])
    s.box(220, 90, 250, 150, *COL["M"], "B2\nE18-\nD80NK", 7)
    for p, q, y, n in (("nâu", "5V", 144, 505), ("đen", "IN", 120, 507), ("xanh", "GND5", 96, 506)): s.pin(f"B2:{p}", 250, y, "r"); s.pin(f"A3:{q}", 272, y); s.w(n); s.t(275, y - 3.2, {"5V": "5V"}.get(q, q), 6.8)
    for p, y, n, c in (("24V", 154, 207, RED), ("OUT", 112, 504, C["trang"][1]), ("0V", 96, 312, BLK)): s.pin(f"A3:{p}", 396, y); s.t(393, y + 3, p, 6.8, ha="right"); s.t(398.5, y, str(n), 6.8, color=c, weight="bold")
    k = lambda *p: s.seg(p, lw=1.1)
    s.box(322, 138, 350, 162, "w", "#333", "Hạ áp\n24 → 5 V", 7); k((350, 154), (396, 154)); k((272, 144), (322, 144)); k((336, 138), (336, 96)); k((272, 96), (396, 96)); s.dot(336, 96)
    k((300, 144), (300, 112), (286, 112), (286, 120), (272, 120)); s.dot(300, 144); s.a.add_patch(Rectangle((298.2, 131), 3.6, 9, fc="w", ec=BLK, zorder=7)); s.t(303, 135.5, "R7 330 Ω", 6.3)
    s.a.add_patch(Rectangle((292, 106), 76, 22, fc="none", ec="#333", lw=1, ls="--", zorder=3)); s.t(318, 109.5, "PC817", 6.8, ha="center")
    s.a.add_patch(MP([(297, 123.5), (303, 123.5), (300, 118.5)], fc=RED, ec=BLK, zorder=7)); k((297, 118.5), (303, 118.5))
    for d in (0, 3): s.a.annotate("", (314, 119.5 + d), (305, 119.5 + d), arrowprops=dict(arrowstyle="-|>", lw=.8), zorder=8)
    s.seg([(354, 125), (354, 115)], lw=2); k((354, 121.5), (361, 125), (361, 154)); s.dot(361, 154); s.a.annotate("", (361, 115), (354, 118.5), arrowprops=dict(arrowstyle="-|>", lw=1.1, shrinkA=0, shrinkB=0), zorder=8); k((361, 115), (361, 112), (396, 112))
    s.notes(222, 72, ["Có cốc: dây đen bị kéo xuống 0 V, đèn trong opto sáng, I0.3 lên 1.", "B2 chỉ chịu 5 V. Đo ngõ ra mạch hạ áp đúng 5 V trước khi cắm cảm biến.", "Dùng mạch hạ áp xung chịu được ngõ vào 24 V, ví dụ LM2596.", "Nếu module A2 của bạn có sẵn ngõ 5 V và một kênh opto thì gộp A3 vào đó.",
        "Màu thường gặp: nâu +5 V, xanh dương 0 V, đen tín hiệu. Có lô dùng đỏ, xanh lá, vàng:\nxem tem trên cảm biến thật."], 6.2, 7.2)
    s.save(pdf, "dong_co_loadcell_cam_bien")

def sheet4(pdf):
    s = Sheet(4, "SỐ DÂY TẠI TỪNG CHÂN THIẾT BỊ", "Dùng khi đấu: đứng ở thiết bị nào thì nhìn khối đó. Ô trắng ghi số dây cắm vào chân, màu chữ theo màu dây. Dấu “–” là để trống.")
    def strip(x, y, d, pins, title, cw=13, lab={}):
        s.t(x, y + 17, title, 7.8, weight="bold"); fc = COL.get(d, COL["A1"] if d == "CB" else COL["U"] if d[0] == "U" else COL["S"])[0]
        for i, p in enumerate(pins):
            X = x + i * cw; l = AT.get(f"{d}:{p}", []); s.a.add_patch(Rectangle((X, y + 7), cw, 6.4, fc=fc, ec="#555", lw=.7)); s.t(X + cw / 2, y + 10.2, lab.get(p, p).replace("-", "–"), 6.6, ha="center")
            s.a.add_patch(Rectangle((X, y), cw, 7, fc="w" if l else "#eee", ec="#555", lw=.7))
            for k, n in enumerate(l): s.t(X + cw / 2, y + (3.5 if len(l) == 1 else 5.1 - 3.2 * k), str(n), 7 if len(l) == 1 else 6, ha="center", weight="bold", color=C[BY[n][3]][1])
            if not l: s.t(X + cw / 2, y + 3.5, "–", 6.5, ha="center", color="#888")
    x, y = 14, 236; s.t(x, y + 26, "X1  Cầu đấu 13 chân 2,5 mm² (hàng a = phía máng trên, hàng b = phía máng giữa)", 7.8, weight="bold")
    for i in range(1, 14):
        X = x + 6 + (i - 1) * 11; s.a.add_patch(Rectangle((X, y + 7), 11, 7, fc="#f6a6a0" if i < 6 else "#b9bec4" if i < 12 else "#cfe8a8", ec="#555", lw=.7)); s.t(X + 5.5, y + 10.5, str(i), 7.5, ha="center", weight="bold")
        for r, yy in (("a", y + 14), ("b", y)):
            l = AT.get(f"X1:{i}{r}", []); s.a.add_patch(Rectangle((X, yy), 11, 7, fc="w" if l else "#eee", ec="#555", lw=.7)); s.t(X + 5.5, yy + 3.5, str(l[0]) if l else "–", 7, ha="center", weight="bold", color=C[BY[l[0]][3]][1] if l else "#888")
    s.t(x + 3, y + 17.5, "a", 8, ha="center"); s.t(x + 3, y + 3.5, "b", 8, ha="center")
    for a, b, t, c in ((0, 5, "24 V, cầu nối 5 chân", RED), (5, 11, "0 V, cầu nối 6 chân", BLK), (11, 13, "PE", GRN)): s.a.plot([x + 7 + a * 11, x + 5 + b * 11], [y - 2.5] * 2, color=c, lw=2); s.t(x + 6 + (a + b) * 5.5, y - 6, t, 7, ha="center", color=c)
    strip(180, 240, "Q1", ["1", "3"], "Q1 vào (phía máng giữa)", 14); strip(230, 240, "Q1", ["2", "4"], "Q1 ra (phía máng dưới)", 14)
    strip(280, 240, "G1", DEV["G1"][1], "G1  Nguồn S-75-24", 12); strip(352, 240, "CB", DEV["CB"][1], "CB 1241 RS485 (nếu dùng)", 13)
    a1 = DEV["A1"][1]; lab = {"L+ra": "L+ ra", "Mra": "M ra", "FE": "PE"}
    strip(14, 200, "A1", a1[:20], "A1  PLC – cầu đấu X10 (phía máng trên), chân 1 → 20 từ trái sang phải", lab=lab); strip(14, 168, "A1", a1[20:], "A1  PLC – cầu đấu X12 (phía máng giữa), chân 1 → 12 từ trái sang phải")
    strip(14, 136, "U1", TB, "U1  TB6600 đĩa quay (R1 ở PUL+, R2 ở DIR+)"); strip(14, 104, "U2", TB, "U2  TB6600 trục vít (R3 ở PUL+, R4 ở DIR+)")
    strip(200, 168, "A2", DEV["A2"][1], "A2  Module loadcell (thứ tự chân do bạn chọn)"); strip(200, 136, "A3", DEV["A3"][1], "A3  Mạch 5 V + chuyển mức"); strip(290, 136, "B1", DEV["B1"][1], "B1  Công tắc hành trình"); strip(345, 136, "B2", DEV["B2"][1], "B2  Cảm biến cốc")
    strip(200, 104, "S1", DEV["S1"][1], "S1  Nút CHẠY (R5 ở chân +)"); strip(270, 104, "S2", DEV["S2"][1], "S2  Nút DỪNG (R6 ở chân +)"); strip(338, 104, "BW", DEV["BW"][1], "BW  Loadcell")
    strip(14, 72, "M1", DEV["M1"][1], "M1  Động cơ đĩa"); strip(84, 72, "M2", DEV["M2"][1], "M2  Động cơ trục vít"); strip(154, 72, "XP", DEV["XP"][1], "XP  Phích cắm 220 V")
    s.t(14, 58, "Màu dây", 9, weight="bold")
    for i, (k, t) in enumerate((("nau", "Nâu: L 220 V"), ("xd", "Xanh dương: N 220 V"), ("vl", "Vàng-xanh lá: đất PE"), ("do", "Đỏ: 24 V"), ("den", "Đen: 0 V"), ("trang", "Trắng (vẽ màu xám): ngõ vào PLC"), ("cam", "Cam: ngõ ra PLC"), ("dc", "Vẽ tím: dây động cơ"), ("lc", "Vẽ xanh ngọc: cảm biến, loadcell, RS485"))):
        X, Y = 14 + 64 * (i // 3), 50 - 6 * (i % 3); s.a.plot([X, X + 8], [Y, Y], color=C[k][1], lw=3); s.t(X + 10, Y, t, 7.2)
    s.notes(222, 62, ["Trên PLC các chân ghi DI a .0 … và DQ a .0 …; a = byte 0, b = byte 1.", "Thứ tự chân X10, X12 lấy từ sổ tay Siemens. Thứ tự chân của TB6600, nguồn và nút khác nhau\ngiữa các hãng: nối theo tên in trên thiết bị, không theo vị trí.", "Hai số trong một ô là hai dây vào cùng một chân: bấm chung vào một đầu cos đôi."], 5.8, 7.2)
    s.save(pdf, "so_day_tung_chan")

def sheet5(pdf):
    s = Sheet(5, "BẢNG DÂY VÀ KIỂM TRA TRƯỚC KHI ĐÓNG ĐIỆN", "Chiều dài là ước tính theo bản vẽ bố trí, đã cộng dư hai đầu. Ướm dây thật trước khi cắt. “Khe máy” là khe 24 mm giữa đế máy và bảng điện; các tên khác là máng dây.")
    show = lambda e: e.replace("-", "–").replace("A1:FE", "A1:PE")
    rows = [(str(w[0]), show(w[1]), show(w[2]), C[w[3]], w[4], str(length(w) // 10), " + ".join(w[5]), w[6]) for w in WIRES]
    cols = [("Số", 10), ("Từ", 18), ("Đến", 18), ("Màu", 25), ("mm²", 12), ("cm", 11), ("Đường đi", 32), ("Ghi chú", 36)]; h = math.ceil(len(rows) / 2); y = 268
    s.table(14, y, cols[:-1] + [("Ghi chú", 34)], rows[:h], 4.75, 6.4); s.table(220, y, cols, rows[h:], 4.75, 6.4); y -= 4.75 * (h + 1) + 7
    tot = collections.Counter()
    for w in WIRES:
        if w[0] not in (101, 102, 401) and w[3] not in ("dc", "lc", "cb", "luoi", "xoan"): tot[C[w[3]][0], w[4]] += length(w)
    s.t(14, y, "Dây cần mua (đã cộng 20 %)", 9, weight="bold")
    s.table(14, y - 4, [("Loại", 48), ("Dài", 14)], [(f"Dây {c} {q} mm²", f"{math.ceil(v * 1.2 / 500) / 2:g} m".replace(".", ",")) for (c, q), v in tot.items()], 4.75, 6.5)
    s.t(84, y, "Vật tư thêm cho phần đấu dây", 9, weight="bold")
    s.table(84, y - 4, [("Tên", 78), ("SL", 14)], [("Cầu đấu ray 2,5 mm² (24 V: 5, 0 V: 6)", "11"), ("Cầu đấu đất PE 2,5 mm²", "2"), ("Thanh cầu 5 và 6 chân, nắp bên, chặn cuối", "1 bộ"), ("Điện trở 2,2 kΩ – 0,5 W", "6"), ("Mạch hạ áp 24 → 5 V, PC817, điện trở 330 Ω", "1 bộ"), ("Cáp phích 3 chấu 3 × 0,75 mm²", "2 m"), ("Đầu cos ống 0,5 và 0,75; ống đánh số dây", "1 bộ"), ("Ống co nhiệt, dây rút", "1 bộ"), ("Board CB 1241 RS485 (chỉ khi A2 dùng RS485)", "1")], 4.75, 6.5)
    x = 190; s.t(x, y, "Đóng điện lần đầu: làm đúng thứ tự, sai bước nào thì dừng ở bước đó", 9, weight="bold")
    for i, t in enumerate(("Rút phích. Đo thông mạch: chấu đất của phích với vỏ G1 phải thông. Gạt Q1 lên, đo L với PE, N với PE: không được thông.", "Đo X1:1 với X1:6: không được chập (kim có thể nhảy rồi tăng dần do tụ điện).", "Tháo dây 202, 203, 204, 205, 206, 207, 208, 210 khỏi X1. Gắn nắp che cầu đấu 220 V của G1.",
                           "Cắm điện, gạt Q1. Đo X1:1 với X1:6 phải được khoảng 24 V, cực dương ở X1:1. Tắt điện, rút phích.", "Lắp 202 và 203, bật điện: đèn PLC sáng. Tắt, lắp 207 (chưa cắm B2), bật, đo A3:5V được 5 V. Tắt, cắm B2.", "Tắt điện, lắp 208 và 210, bật lại. Nhấn S1, S2, B1 rồi đưa cốc vào B2: đèn I0.0, I0.1, I0.2, I0.3 trên PLC lần lượt sáng.",
                           "Tắt điện. Gạt công tắc trên U1, U2, kiểm tra cặp cuộn động cơ, rồi lắp 204 và 205.", "Bật điện, chạy từng động cơ ở tốc độ thấp, tay để gần Q1. Sau 10 phút xem driver và động cơ có quá nóng không.", "Tắt điện, lắp 206, bật lại và thử đọc loadcell."), 1):
        s.t(x, y - 1 - 6.2 * i, f"{i}.", 7.2, weight="bold"); s.t(x + 5, y - 1 - 6.2 * i, t, 7.2)
    s.save(pdf, "bang_day")

if __name__ == "__main__":
    check()
    with PdfPages(os.path.join(H, "so_do_dau_day.pdf")) as pdf:
        for g in (sheet1, sheet2, sheet3, sheet4, sheet5): g(pdf)
    assert not set(BY) - set(DRAWN), set(BY) - set(DRAWN); print("moi day deu co tren so do: OK")
