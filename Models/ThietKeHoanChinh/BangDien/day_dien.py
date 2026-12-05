"""Du lieu dau day: moi day khai bao mot lan trong WIRES; ve_cad.py lay so do, so chan va bang day tu day. Chay truc tiep de kiem tra."""
import math, collections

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
    "A1": ("PLC CPU 1214C DC/DC/DC", ["L+", "M", "FE", "L+ra", "Mra", "1M"] + [f"I0.{i}" for i in range(8)] + [f"I1.{i}" for i in range(6)] + ["3L+", "3M"] + [f"Q0.{i}" for i in range(8)] + ["Q1.0", "Q1.1", "2M", "AI0", "AI1"]),
    "U1": ("TB6600 đĩa quay", TB), "U2": ("TB6600 trục vít", TB),
    "M1": ("Động cơ đĩa", ["A+", "A-", "B+", "B-"]), "M2": ("Động cơ trục vít", ["A+", "A-", "B+", "B-"]),
    "A2": ("Module loadcell", ["24V", "0V", "AO", "AGND", "E+", "E-", "S+", "S-"]), "A3": ("Mạch 5 V + chuyển mức", ["24V", "0V", "OUT", "5V", "GND5", "IN"]),
    "S1": ("Nút CHẠY", ["1", "2", "+", "–"]), "S2": ("Nút DỪNG", ["1", "2", "+", "–"]), "B1": ("Công tắc hành trình", ["COM", "NO", "NC"]),
    "B2": ("Cảm biến cốc E18-D80NK", ["nâu", "xanh", "đen"]), "BW": ("Loadcell", ["E+", "E-", "S+", "S-", "lưới"])}
FREE = ({"A1:L+ra", "A1:Mra", "B1:NC", "X1:5b", "X1:11a", "A1:Q0.6", "A1:Q0.7", "A1:Q1.0", "A1:Q1.1"} | {f"A1:I0.{i}" for i in range(4, 8)}
        | {f"A1:I1.{i}" for i in range(6)} | {f"U{u}:ENA{s}" for u in (1, 2) for s in "+-"})          # chan co y de trong
AT = collections.defaultdict(list)
for n, a, b, *_ in WIRES: AT[a].append(n); AT[b].append(n)

# vi tri (Y, X) tren tam de de uoc luong chieu dai; phan tren may cong them 250 chieu cao
POS = dict(XP=(470, 189), Q1=(425, 90), G1=(377, 90), X1=(172, -90), A1=(386, -90), A2=(289, -90), A3=(236, -90), U1=(146, 90), U2=(195, 90),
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
    assert net("A2:AO") == {"A2:AO", "A1:AI0"} and net("A2:AGND") == {"A2:AGND", "A1:2M", "A1:AI1"}
    for a in ("XP:L", "XP:N", "Q1:2", "Q1:4"): assert len(net(a)) == 2
    print(len(WIRES), "day;", len(used), "chan da noi;", len(FREE), "chan de trong; 24V/0V/PE/220V tach biet: OK")

if __name__ == "__main__": check()
