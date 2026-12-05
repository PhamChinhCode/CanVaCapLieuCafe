"""Bo ban ve AutoCAD cua bang dien: bo tri, chi tiet, khoan, vat tu, dau day -> BanVe_BangDien.dwg va .pdf.
Hinh may lay bang phep chieu tu mo hinh 3D (src/build.py); day lay tu day_dien.py."""
import sys, os, math, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "src")]
from build123d import Compound
import build, panel as Q, parts as PT
from params import *
import day_dien as E, cad
from cad import Sheet
E.check(); d = cad.new(); AT, DEV = E.AT, E.DEV
build.P.ir_sensor = lambda t: PT.cx(-54, 0, 0, 0, IR_D / 2)      # dung than tru don gian cho hinh chieu
A = {n: s for n, (s, c) in build.assembly().items() if n[0] != "V"}; BOX = Q.button_box(); BTN = [v[0] for v in Q.buttons().values()]
def hlr(shapes, eye=(0, 0, 5000), up=(-1, 0, 0)): return Compound(children=[Compound(s.solids()) for s in shapes]).project_to_viewport(eye, up, (0, 0, 0))
num = lambda v: f"{v:g}".replace(".", ",")
X0, X1, Y0, Y1, R = -Q.PX, Q.PX, Q.PY0, Q.PY1, Q.RX

def real(s, g, *pts, layer="NET_THAY", close=False, lt=None): s.line(*[(g[0] + y / s.S, g[1] - x / s.S) for y, x in pts], layer=layer, close=close, lt=lt)   # (Y, X) cua may
def rr(s, g, y0, y1, x0, x1, layer="THIET_BI", lt=None): real(s, g, (y0, x0), (y1, x0), (y1, x1), (y0, x1), layer=layer, close=True, lt=lt)
def plate(s, g, gap=None):
    r = 15; k = s.S; gx, gy = s.P(*g); a = {"layer": "NET_THAY"}
    for p, q in (((Y0, X0 + r), (Y0, X1 - r)), ((Y1, X0 + r), (Y1, X1 - r)), ((Y0 + r, X1), (Y1 - r, X1))): real(s, g, p, q)
    if gap: real(s, g, (Y0 + r, X0), (-gap, X0)); real(s, g, (gap, X0), (Y1 - r, X0)); real(s, g, (-gap, X0), (gap, X0), layer="NET_KHUAT")
    else: real(s, g, (Y0 + r, X0), (Y1 - r, X0))
    for y, x, b in ((Y1 - r, X0 + r, 0), (Y0 + r, X0 + r, 90), (Y0 + r, X1 - r, 180), (Y1 - r, X1 - r, 270)): s.m.add_arc((gx + y, gy - x), r, b, b + 90, dxfattribs=a)
def ducts(s, g, chute=None):
    h = Q.DW / 2; D = Q.DUCTS; v = D["M4_mang_doc"]
    for n, (a, c, p, q) in D.items():
        if a == "x": rr(s, g, c - h, c + h, p, q, "MANG_DAY"); continue
        st = chute if chute and n.startswith("M2") else p
        for x in (c - h, c + h):
            real(s, g, (st, x), (q, x), layer="MANG_DAY")
            if st != p: real(s, g, (p, x), (st, x), layer="NET_KHUAT")
        real(s, g, (p, c - h), (p, c + h), layer="NET_KHUAT" if st != p else "MANG_DAY")
def tag(s, g, y, x, t, sub="", rot=0):
    a, b = g[0] + y / s.S, g[1] - x / s.S
    if rot: s.t(a - 1.2, b, "-" + t, 2.5, "c", 90); s.t(a + 2.8, b, sub, 1.8, "c", 90)
    else: s.t(a, b + (2.8 if sub else 0), "-" + t, 2.5, "c"); sub and s.t(a, b - 1.2 - 1.5 * sub.count("\n"), sub, 1.8, "c")

# ================================================================= 1. BO TRI
s = Sheet(d, "BỐ TRÍ TẤM ĐẾ, MÁY VÀ BẢNG ĐIỆN", "BT-01", 2.5); g = (156, 186); plate(s, g, 21)
vis, hid = hlr(A.values()); s.edges(vis, g); ch = 251.8; ducts(s, g, ch)
v2, _ = hlr([BOX, *BTN]); s.edges(v2, g, "THIET_BI")
devs = [("X1", 130, 216, 23, -1, "Cầu đấu 13 chân"), ("A3", 219, 254, 35, -1, "5 V +\nchuyển\nmức"), ("A2", 259, 319, 45, -1, "Module\nloadcell\n60×90"), ("A1", 331, 441, 50, -1, "PLC S7-1200\nCPU 1214C\nDC/DC/DC"),
        ("U1", 128, 164.5, 49, 1, "TB6600 – đĩa quay"), ("U2", 177, 213.5, 49, 1, "TB6600 – trục vít"), ("G1", 228, 387, 48.75, 1, "Nguồn 24 V – 3 A\nS-75-24, 159×98×38"), ("Q1", 407.4, 443, 39.5, 1, "Aptomat 2P")]
for sg in (-1, 1):                                                        # ray: chi ve doan khong bi thiet bi che
    e = [Q.RY0] + [v for t, a, b, _, k, _ in devs if k == sg for v in (a, b)] + [Q.RY1]
    for a, b in zip(e[::2], e[1::2]):
        if b - a > .5: [real(s, g, (a, sg * R + o), (b, sg * R + o), layer="RAY_DIN") for o in (-17.5, 17.5)]
    for y in (Q.RY0, Q.RY1): real(s, g, (y, sg * R - 17.5), (y, sg * R + 17.5), layer="RAY_DIN")
    for a, b in [(Q.RY0 - 6, e[0])] * (sg < 0) + [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a > 5] + [(Q.RY1, Y1)]: real(s, g, (a, sg * R), (b, sg * R), layer="NET_TRUC")
for t, a, b, h, k, sub in devs: rr(s, g, a, b, k * R - h, k * R + h, lt="KHUAT" if t in ("A2", "A3") else None); tag(s, g, (a + b) / 2, k * R - 3, t, sub, t in ("U1", "U2", "Q1"))
rr(s, g, 367, 387, R - 37, R + 37, "NET_MANH")
D = lambda p, q, b, r=0, t="<>": s.dim((p[0], -p[1]), (q[0], -q[1]), (b[0], -b[1]), g, r, t)
for a, b in ((Y0, -104), (-104, 104), (104, 128), (128, 473), (473, Y1)): D((a, X1), (b, X1), (a, X1 + 22))
D((Y0, X1), (Y1, X1), (Y0, X1 + 44)); D((Y0, X0), (Y0, X1), (Y0 - 22, 0), 90)
e = [X0, -192, -167, -R, -12.5, 12.5, R, 167, 192, X1]
for a, b in [(-192, X0)] + list(zip(e[1:], e[2:])): D((Y1, a), (Y1, b), (Y1 + 22, 0), 90)
for t, a, b, h, k, _ in devs: D((a, k * (R + h)), (b, k * (R + h)), (a, k * 153))
pt = lambda y, x: (g[0] + y / s.S, g[1] - x / s.S)
s.lead(pt(-90, -120), (100, 254), "Cơ cấu máy, bắt 6 vít gỗ 4×16", "r"); s.lead(pt(-250, -20), (60, 210), "Khay chứa cốc")
s.lead(pt(15, 172), (110, 114), "Hộp nút S1, S2", "r"); s.lead(pt(160, -180), (232, 274), "Máng nhựa 25×45")
s.lead(pt(15, -225), (172, 282), "Động cơ trục vít M2"); s.lead(pt(325, -R - 10), (300, 274), "Ray DIN 35×7,5"); s.lead(pt(Y1, 185), (366, 100), "Dây 220 V vào")
s.head(25, 80, "Ghi chú")
s.notes(25, 73, ["Nhìn từ trên xuống, người vận hành đứng ở cạnh dưới. Kích thước: mm. Vị trí lỗ khoan xem tờ 3.", "Dây 220 V: máng dọc bên phải, lên aptomat Q1, sang nguồn G1. Không đi chung với dây loadcell và cảm biến.",
    "Dây tín hiệu, loadcell và nút nhấn: máng trên và máng giữa, ra máy qua khe 24 mm. Dây động cơ: máng dưới.", "Máng giữa chui dưới máng cốc vào (đoạn nét khuất).", "Đuôi động cơ M2 nhô ra sau tấm đế 37 mm ở độ cao 145 mm. Để máy cách tường ít nhất 60 mm.",
    "Hình nét đứt A2, A3: kích thước dự kiến, sửa theo mạch thật.", "Ray bắt vít gỗ 3×12, cách nhau khoảng 100 mm. Máng bắt theo lỗ có sẵn ở đáy."])

# ================================================================= 2. CHI TIET
s = Sheet(d, "CÔNG TẮC HÀNH TRÌNH VÀ HỘP NÚT", "BT-02", 1); g = (137, 184); sw = A["S_cong_tac_hanh_trinh"]
v, _ = hlr([A["05_dia_quay"], A["06_thanh_gat"], A["20_gia_cong_tac_hanh_trinh"], sw]); s.edges(v, g)
v, _ = hlr([sw]); s.edges([e for e in v if e.length > 1.2], g, "NET_KHUAT")
for a, b in (((-88, 0), (88, 0)), ((0, -88), (0, 88))): s.line((g[0] + a[0], g[1] + a[1]), (g[0] + b[0], g[1] + b[1]), layer="NET_TRUC")
s.head(25, 280, "Cụm công tắc hành trình B1 (nhìn từ trên, tỉ lệ 1:1)"); P = lambda y, x: (g[0] + y, g[1] - x)
s.lead(P(9, -13), (162, 222), "Cam 4 đỉnh liền moay-ơ đĩa,\nđỉnh R17, chân R13,5"); s.lead(P(-27, 4), (139, 240), "Công tắc\nKW12-3"); s.lead(P(-60, 34), (62, 120), "Giá 20", "r"); s.lead((50, 177), (44, 210), "Thanh gạt 06", "r"); s.lead(P(50, 50), (205, 118), "Đĩa 05", "l")
s.notes(25, 88, ["Hình vẽ ở tư thế đĩa đứng đúng trạm: con lăn đang bị đỉnh cam nhấn. Một vòng đĩa, công tắc bị nhấn 4 lần.", "Trên mô hình, tiếp điểm đóng trong khoảng ±12° quanh tư thế dừng.", "Chỉnh góc: nới 2 vít M3×10, xoay giá 20 quanh tâm đĩa ±5°.", "Chỉnh độ nhấn: nới 2 vít M2×12, đẩy công tắc vào hoặc ra ±1,5 mm.", "Đo chân COM, NO của công tắc thật trước khi hàn dây."])
s.head(240, 280, "Hộp 2 nút S1, S2 (chi tiết 22, tỉ lệ 1:1)"); fr, pl, le = (231, 200), (231, 290), (215, 200)
v, _ = hlr([BOX, *BTN], (5000, 0, 0), (0, 0, 1)); s.edges(v, fr)
v, _ = hlr([BOX, *BTN]); s.edges(v, pl)
v, hh = hlr([BOX, *BTN], (0, -5000, 0), (0, 0, 1)); s.edges(v, le)
for y in (7.5, 100.5): s.line((231 + y, 142), (231 + y, 118), layer="NET_TRUC"); s.line((231 + y - 6, 130), (231 + y + 6, 130), layer="NET_TRUC")
D = lambda o, p, q, b, r=0, t="<>": s.dim(p, q, b, o, r, t)
D(fr, (14, 0), (94, 0), (14, -8)); D(fr, (2, 0), (106, 0), (2, -16)); D(le, (136, 0), (184, 0), (136, -8)); D(le, (136, 0), (136, Q.HZ0), (130, 0), 90); D(le, (184, 0), (184, Q.HZ1), (192, 0), 90)
D(pl, (7.5, -160), (100.5, -160), (7.5, -194)); D(pl, (36, -154), (72, -154), (36, -202)); D(pl, (106, -136), (106, -184), (114, 0), 90)
s.notes(240, 78, ["Lỗ bắt nút Ø16,2; mặt nghiêng 25°. Nút R16-503 (ren Ø16).", "Bắt tấm đế bằng 2 vít gỗ 4×12, khoảng cách 93 mm.", "In 3D không cần support. Chữ CHẠY, DỪNG khắc chìm trên mặt nghiêng."])

# ================================================================= 3. KHOAN
s = Sheet(d, "TẤM ĐẾ – VỊ TRÍ KHOAN VÀ BẮT RAY, MÁNG", "BT-03", 2.5); g = (156, 190); plate(s, g); ducts(s, g)
for k in (-1, 1): rr(s, g, Q.RY0, Q.RY1, k * R - 17.5, k * R + 17.5, "RAY_DIN"); real(s, g, (Q.RY0 - 5, k * R), (Y1, k * R), layer="NET_TRUC")
hole = []; gx, gy = s.P(*g)
for p, dia, L, t in (("L", 2.5, PT.PLATE_SCREWS, "Mồi Ø2,5 sâu 10, vít gỗ 4×16 bắt máy"), ("H", 10, PT.LEGS, "Hốc Ø10 sâu 1,5 cho đầu vít chân máy"), ("N", 2.5, [(160, 7.5), (160, 100.5)], "Mồi Ø2,5 sâu 10, vít gỗ 4×12 bắt hộp nút")):
    for i, (x, y) in enumerate(sorted(L, key=lambda q: (q[0], q[1])), 1):
        s.m.add_circle((gx + y, gy - x), dia / 2, dxfattribs={"layer": "NET_THAY"}); [real(s, g, *e, layer="NET_TRUC") for e in (((y - 9, x), (y + 9, x)), ((y, x - 9), (y, x + 9)))]
        s.t(g[0] + y / 2.5 + 3, g[1] - x / 2.5 + 3, f"{p}{i}", 2.5); hole.append((f"{p}{i}", num(y - Y0), num(x - X0), t))
D = lambda p, q, b, r=0: s.dim((p[0], -p[1]), (q[0], -q[1]), (b[0], -b[1]), g, r)
D((Y0, X1), (Y1, X1), (Y0, X1 + 44)); D((Y0, X0), (Y0, X1), (Y0 - 22, 0), 90)
for a, b in ((Y0, Q.RY0), (Q.RY0, 448), (448, 473), (473, Y1)): D((a, X1), (b, X1), (a, X1 + 22))
e = [X0, -192, -167, -R, -12.5, 12.5, R, 167, 192, X1]
for a, b in [(-192, X0)] + list(zip(e[1:], e[2:])): D((Y1, a), (Y1, b), (Y1 + 22, 0), 90)
D((128, 0), (172, 0), (128, 40))
s.lead((g[0] + Y0 / 2.5, g[1] - X0 / 2.5), (g[0] + Y0 / 2.5 + 6, 280), "Gốc đo (0; 0)", "l", 2.5); s.lead((g[0] + (Y1 - 4.4) / 2.5, g[1] - (X0 + 4.4) / 2.5), (g[0] + Y1 / 2.5 + 5, 280), "4×R15")
s.table(25, 84, [("Lỗ", 12), ("→ từ mép trái", 24), ("↓ từ mép trên", 24), ("Gia công", 66)], hole, 4.7)
s.notes(160, 80, ["Vật liệu: gỗ ép dày 15 mm, 760 × 400.", "Tọa độ đo từ góc trên bên trái của tấm đế, đơn vị mm.", "Ray DIN: 2 đoạn dài 316. Máng 25×45: 384 (dọc), 320, 320 và 276 (giữa).", "Ray và máng: vít gỗ 3×12, cách nhau khoảng 100 mm.", "Dán 4–6 nút cao su dưới đáy."])

# ================================================================= 4. VAT TU
s = Sheet(d, "BẢNG KÊ THIẾT BỊ VÀ VẬT TƯ", "BT-04"); s.head(25, 280, "Thiết bị")
s.table(25, 274, [("Ký hiệu", 18), ("Tên, quy cách", 78), ("SL", 14), ("Ghi chú", 90)], [("A1", "PLC S7-1200, CPU 1214C DC/DC/DC", "1", "Rộng 110 mm; loại AC/DC/Relay không dùng được"), ("A2", "Module loadcell tự thiết kế, ngõ ra 0–10 V", "1", "Chừa 60 × 90, cao 60 mm; chạy 24 V"), ("A3", "Mạch hạ áp 24 → 5 V và opto PC817", "1", "Rộng 35 mm; có thể gộp vào A2"),
    ("U1, U2", "Driver TB6600", "2", "Dựng đứng, cầu đấu quay lên; kẹp ray in 3D số 23"), ("G1", "Nguồn tổ ong S-75-24, 24 V – 3 A", "1", "2 kẹp ray in 3D số 24, vít M3×6"), ("Q1", "Aptomat 2P DZ47-63, C6 hoặc C10", "1", "C32 đang có quá lớn; cùng kích thước"),
    ("X1", "Cầu đấu ray 2,5 mm²: 5 chân 24 V, 6 chân 0 V, 2 chân PE", "13", "Kèm thanh cầu 5 và 6 chân, nắp bên, chặn cuối"), ("S1, S2", "Nút R16-503BD nhấn nhả, có đèn 3 V", "2", "Hộp nút in 3D số 22"), ("B1", "Công tắc hành trình KW12-3 có bánh xe", "1", "Vít M2×12 và đai ốc, 2 bộ"),
    ("B2", "Cảm biến hồng ngoại E18-D80NK, NPN", "1", "Nguồn 5 V"), ("BW", "Loadcell thanh 1 kg", "1", ""), ("M1, M2", "Động cơ bước NEMA 17, 4 dây", "2", "Đĩa quay, trục vít"), ("XP", "Cáp và phích 3 chấu 3 × 0,75 mm²", "2 m", "Ổ cắm phải có đất thật"), ("R1–R6", "Điện trở 2,2 kΩ – 0,5 W", "6", "Nối tiếp ngõ ra PLC"), ("R7", "Điện trở 330 Ω – 0,25 W", "1", "Trong A3")])
s.head(25, 186, "Cơ khí và phụ kiện")
s.table(25, 180, [("Tên, quy cách", 96), ("SL", 14), ("Ghi chú", 90)], [("Tấm đế gỗ ép 760 × 400 × 15", "1", "Khoan theo tờ 3"), ("Máng nhựa có rãnh 25 × 45, kèm nắp", "1,3 m", "Cắt 384 + 320 + 320 + 276"), ("Ray DIN 35 × 7,5", "0,64 m", "Cắt 2 đoạn 316"), ("Vít gỗ 4×16 / 4×12 / 3×12", "6 / 2 / 20", "Máy / hộp nút / ray và máng"), ("Đầu cos ống 0,5 và 0,75 mm²; ống đánh số dây", "1 bộ", ""), ("Ống co nhiệt, dây rút, nắp che cầu đấu 220 V của G1", "1 bộ", "")])
tot = collections.Counter()
for w in E.WIRES:
    if w[0] not in (101, 102, 401) and w[3] not in ("dc", "lc", "cb", "luoi", "xoan"): tot[E.C[w[3]][0], w[4]] += E.length(w)
s.head(240, 280, "Dây cần mua (ước tính, đã cộng 20 %)")
s.table(240, 274, [("Màu", 40), ("mm²", 20), ("Dùng cho", 60), ("Dài", 20)], [(c, q, {"nâu": "L 220 V", "xanh dương": "N 220 V", "vàng-xanh lá": "Đất PE", "đỏ": "+24 V", "đen": "0 V", "trắng": "Ngõ vào PLC", "cam": "Ngõ ra PLC"}[c], num(math.ceil(v * 1.2 / 500) / 2) + " m") for (c, q), v in tot.items()])
s.head(240, 212, "Ghi chú"); s.notes(240, 205, ["Dây động cơ, loadcell, cảm biến dùng dây có sẵn của thiết bị, nối dài nếu thiếu.", "Đường AO – AGND từ A2 về PLC: 0,3 m dây đôi xoắn 0,25 mm².", "Mô hình 3D linh kiện: GrabCAD (Liam, Claus Dieners, Juan Pablo Garcia Moreno,\nMatheus Frasson, Mehmet Cılız, joel bennett)."])

# ================================================================= 5. CAP NGUON
s = Sheet(d, "NGUYÊN LÝ – CẤP NGUỒN, NỐI ĐẤT", "DD-01"); y24, y0, ype = 262, 128, 102
s.rail(156, 402, y24, "+24 V"); s.rail(156, 402, y0, "0 V"); s.rail(156, 402, ype, "PE"); s.t(402, y24 + 7, "X1:1–5, thanh cầu 5 chân", 1.8, "r"); s.t(402, y0 - 7, "X1:6–11, thanh cầu 6 chân", 1.8, "r"); s.t(402, ype - 4, "X1:12–13", 1.8, "r")
s.dev(25, 176, 45, 216, "XP", "220 V\n50 Hz")
for n, y in (("L", 208), ("N", 196), ("PE", 182)): s.pin(f"XP:{n}", 45, y, "r")
for n, x, y, k in (("1", 62, 208, -1), ("3", 62, 196, -1), ("2", 92, 208, 1), ("4", 92, 196, 1)): s.pin(f"Q1:{n}", x, y); s.t(x - k * 2.2, y - 2.6, n, 1.8, "c")
for y in (208, 196): s.ins("APTOMAT_1P", 62, y)
s.line((74.5, 210), (74.5, 198), layer="KY_HIEU", lt="KHUAT"); s.t(77, 219, "-Q1", 2.5, "c"); s.t(77, 189, "Aptomat 2P, C6/C10", 1.8, "c")
s.dev(108, 174, 138, 222, "G1", "S-75-24\n24 V – 3 A")
for n, x, y, k in (("L", 108, 208, "l"), ("N", 108, 196, "l"), ("V+", 130, 222, "t"), ("V-", 130, 174, "b"), ("PE", 115, 174, "b")): s.pin(f"G1:{n}", x, y, k)
[s.w(n) for n in (101, 102, 103, 104)]; s.rp("1b", 162, y24); s.rp("6b", 162, y0, False); s.rp("12a", 162, ype); s.rp("12b", 176, ype, False)
s.w(201, (130, 244), (162, 244), at=1); s.w(301, (130, 152), (162, 152), at=1); s.w(401, (52, 182), (52, 88), (162, 88), at=2); s.w(402, (176, 114), (115, 114), at=1)
s.dev(184, 174, 248, 222, "A1", "PLC S7-1200\nCPU 1214C DC/DC/DC")
for n, l, x in (("1a", "L+", 194), ("2b", "3L+", 236)): s.pin(f"A1:{l}", x, 222, "t"); s.rp(n, x, y24)
for n, l, x in (("6a", "M", 192), ("7a", "1M", 206), ("7b", "3M", 226)): s.pin(f"A1:{l}", x, 174, "b"); s.rp(n, x, y0, False)
s.pin("A1:FE", 242, 174, "b", "PE"); s.rp("13a", 242, ype, False); [s.w(n) for n in (202, 203, 302, 303, 304, 403)]
for k, (u, t, x) in enumerate((("U1", "TB6600\nđĩa quay", 258), ("U2", "TB6600\ntrục vít", 288))):
    s.dev(x, 174, x + 24, 222, u, t); s.pin(f"{u}:VCC", x + 12, 222, "t"); s.pin(f"{u}:GND", x + 12, 174, "b"); s.rp(f"{3 + k}b", x + 12, y24); s.rp(f"{8 + k}b", x + 12, y0, False); s.w(204 + k); s.w(305 + k)
for u, t, x, a, b, p, q in (("A2", "Module\nloadcell", 318, "2a", "8a", 206, 311), ("A3", "Mạch 5 V\nchuyển mức", 348, "3a", "9a", 207, 312)):
    s.dev(x, 174, x + 24, 222, u, t); s.pin(f"{u}:24V", x + 12, 222, "t"); s.pin(f"{u}:0V", x + 12, 174, "b"); s.rp(a, x + 12, y24); s.rp(b, x + 12, y0, False); s.w(p); s.w(q)
for x, n, y, up, r in ((384, "4a", y24, True, "208  → tờ 6"), (396, "5a", y24, True, "210  → tờ 6"), (380, "10b", y0, False, "307  → tờ 6"), (388, "11b", y0, False, "309  → tờ 6"), (396, "10a", y0, False, "313  → tờ 6")):
    s.ins("DAU_NOI", x, y); next(q for q in s.rails if q[0] == y)[3].append(x); k = -1 if up else 1; s.line((x, y + k * .9), (x, y + k * 8), layer="DAY_24V" if up else "DAY_0V"); s.t(x, y + k * 18, r, 1.8, "c", 90)
    s.t(x, y + (3.2 if up else -3.2), "X1:" + n if up else n, 1.8, "c")
s.ins("DAU_NOI", 330, ype); s.rails[2][3].append(330); s.line((330, ype - .9), (330, ype - 7), layer="DAY_PE"); s.t(332, ype - 6, "X1:13b – dây 404, lưới loadcell  → tờ 7", 1.8)
s.head(25, 74, "Ghi chú"); s.notes(25, 67, ["Mỗi dây có một số, ghi ở cả hai đầu dây. Màu, tiết diện và đường đi: xem tờ 9.", "Rút phích cắm trước khi chạm vào Q1 và G1. Gạt Q1 xuống thì chân 1 và 3 vẫn còn điện 220 V.", "Dùng phích và ổ cắm 3 chấu, ổ cắm phải có đất thật. Aptomat này không chống rò điện.",
    "Mỗi driver lấy nguồn bằng cặp dây riêng từ X1, không nối chuyền.", "Mỗi lỗ kẹp của X1 nhận một dây, đầu dây bấm cos ống. Chữ a: phía máng trên; b: phía máng giữa.", "Nguồn 3 A: chương trình không cho đĩa và trục vít quay cùng lúc."])

# ================================================================= 6. VAO RA
s = Sheet(d, "NGUYÊN LÝ – NGÕ VÀO, NGÕ RA PLC", "DD-02"); y24, y0 = 268, 42; s.rail(40, 222, y24, "+24 V"); s.rail(40, 222, y0, "0 V"); s.rect(28, 152, 222, 182); s.t(125, 169, "-A1", 2.5, "c"); s.t(125, 164, "PLC S7-1200, CPU 1214C DC/DC/DC", 1.8, "c")
for a, b, x, bl, n, t in (("S1:1", "S1:2", 48, "NUT_NHAN_NO", "-S1", "CHẠY"), ("S2:1", "S2:2", 88, "NUT_NHAN_NO", "-S2", "DỪNG"), ("B1:COM", "B1:NO", 128, "HANH_TRINH_NO", "-B1", "Công tắc\nhành trình")):
    s.pin(a, x, 238); s.pin(b, x, 220); s.ins(bl, x, 238); s.t(x + 3, 230.5, n, 2.5); s.t(x + 3, 226.5 - 1.5 * t.count("\n"), t, 1.8); s.t(x + 2, 240.5, a.split(":")[1]); s.t(x + 2, 217.5, b.split(":")[1])
s.rp("4a", 48, y24); s.rp("5a", 128, y24); s.w(208, at=0); s.w(209, (48, 246), (88, 246), at=1); s.ins("DIEM_NOI", 48, 246); s.w(210)
s.dev(168, 212, 204, 240, "A3", "Chuyển mức (tờ 7)"); s.pin("A3:24V", 186, 240, "t"); s.pin("A3:OUT", 186, 212, "b"); s.rp("3a", 186, y24); s.w(207)
for i, x in enumerate((48, 88, 128, 186)): s.pin(f"A1:I0.{i}", x, 182, "t", h=2.2); s.w(501 + i); s.t(x + 2, 184.5, f"X10:{7 + i}", 1.8)
for u, x, a, b, t in (("U1", 38, 0, 601, "TB6600 – đĩa quay"), ("U2", 98, 2, 603, "TB6600 – trục vít")):
    s.dev(x, 70, x + 46, 100, u, t)
    for i, p in enumerate(("PUL", "DIR")):
        X = x + 10 + 26 * i; s.pin(f"A1:Q0.{a + i}", X, 152, "b", h=2.2); s.t(X + 2, 149.5, f"X12:{3 + a + i}"); s.pin(f"{u}:{p}+", X, 100, "t"); s.pin(f"{u}:{p}-", X, 70, "b")
        n = b + i; cad.DRAWN[n] += 1; s.line((X, 152 - .9), (X, 125), layer="DAY_RA"); s.line((X, 115), (X, 100.9), layer="DAY_RA"); s.t(X - .6, 136, str(n), 2, "b", 90); s.res(X, 120, f"R{a + i + 1}")
for n, m, x, q in ((307, 308, 48, "10b"), (309, 310, 108, "11b")): s.rp(q, x, y0, False); s.w(n); s.w(m, (x, 62), (x + 26, 62), at=1); s.ins("DIEM_NOI", x, 62)
for i, (x, t) in enumerate(((168, "Đèn CHẠY"), (200, "Đèn DỪNG")), 1):
    s.pin(f"A1:Q0.{3 + i}", x, 152, "b", h=2.2); s.t(x + 2, 149.5, f"X12:{6 + i}"); s.pin(f"S{i}:+", x, 96); s.pin(f"S{i}:–", x, 78); s.ins("DEN_LED", x, 96); n = 604 + i; cad.DRAWN[n] += 1
    s.line((x, 152 - .9), (x, 125), layer="DAY_RA"); s.line((x, 115), (x, 96.9), layer="DAY_RA"); s.t(x - .6, 136, str(n), 2, "b", 90); s.res(x, 120, f"R{4 + i}"); s.t(x + 8.5, 89, f"-S{i}", 2.5); s.t(x + 8.5, 85, t); s.t(x + 2, 98.5, "+"); s.t(x + 2, 75.5, "–")
s.rp("10a", 168, y0, False); s.w(313); s.w(314, (168, 66), (200, 66), at=1); s.ins("DIEM_NOI", 168, 66)
s.t(25, 28, "R1–R6: 2,2 kΩ – 0,5 W, hàn nối tiếp sát driver (R1–R4) và trong hộp nút (R5, R6), bọc ống co nhiệt. ENA+, ENA–: để trống."); s.head(236, 280, "Bảng chân PLC")
y = s.table(236, 274, [("Chân", 16), ("Cầu đấu", 20), ("Dây", 14), ("Nối với", 60), ("Ghi chú", 58)], [("I0.0", "X10:7", "501", "S1 – nút CHẠY", "1 = đang nhấn"), ("I0.1", "X10:8", "502", "S2 – nút DỪNG", "1 = đang nhấn"), ("I0.2", "X10:9", "503", "B1 – công tắc hành trình", "1 = đĩa ở trạm"), ("I0.3", "X10:10", "504", "B2 – cảm biến cốc, qua A3", "1 = có cốc"),
    ("Q0.0", "X12:3", "601", "U1 PUL+ – đĩa quay", "Xung PTO 1"), ("Q0.1", "X12:4", "602", "U1 DIR+ – đĩa quay", "Chiều PTO 1"), ("Q0.2", "X12:5", "603", "U2 PUL+ – trục vít", "Xung PTO 2"), ("Q0.3", "X12:6", "604", "U2 DIR+ – trục vít", "Chiều PTO 2"), ("Q0.4", "X12:7", "605", "Đèn nút CHẠY", ""), ("Q0.5", "X12:8", "606", "Đèn nút DỪNG", ""),
    ("L+", "X10:1", "202", "Nuôi CPU", "+24 V"), ("M", "X10:2", "302", "Nuôi CPU", "0 V"), ("PE", "X10:3", "403", "Đất chức năng", ""), ("1M", "X10:6", "303", "Chung ngõ vào (kiểu sink)", "0 V"), ("3L+", "X12:1", "203", "Nuôi ngõ ra", "+24 V"), ("3M", "X12:2", "304", "Chung ngõ ra", "0 V"), ("2M", "X11:1", "806", "0 V của ngõ analog", "Tờ 7"), ("AI 0", "X11:2", "805", "A2 – module loadcell", "0–10 V, tờ 7"), ("AI 1", "X11:3", "807", "Nối tắt với 2M", "Không dùng")], 4.4)
s.head(236, y - 9, "Ghi chú"); s.notes(236, y - 16, ["Bảng chân dùng cho CPU 1214C DC/DC/DC (6ES7 214-1AG…). Đọc tên in cạnh từng chân\ntrên PLC thật trước khi nối. Loại AC/DC/Relay không dùng được sơ đồ này.", "X10:4 và X10:5 là nguồn cảm biến do PLC cấp ra: để trống, không nối với +24 V của G1.", "TB6600 ghi ngõ vào 3,3–24 V có thể bỏ R1–R4; loại chỉ ghi 5 V bắt buộc có điện trở.",
    "Với 2,2 kΩ: dòng opto driver khoảng 9 mA, dòng đèn nút 3 V khoảng 9,5 mA.", "Đèn nút có cực, thử bằng 2 pin AA để tìm chân +. Đèn loại 24 V thì bỏ R5, R6.", "S2 dùng tiếp điểm hở: đứt dây thì PLC không biết. S2 không phải nút dừng khẩn cấp;\nkhi nguy hiểm gạt Q1.", "B1: đo thông mạch tìm chân; COM–NO chỉ thông khi con lăn bị nhấn. NC để trống."])

# ================================================================= 7. DONG CO, LOADCELL, CAM BIEN
s = Sheet(d, "NGUYÊN LÝ – ĐỘNG CƠ, LOADCELL, CẢM BIẾN", "DD-03"); s.head(25, 281, "A. Động cơ bước")
for u, x, t, m in ((1, 27, "TB6600\nđĩa quay", "đĩa quay"), (2, 124, "TB6600\ntrục vít", "trục vít")):
    s.dev(x, 222, x + 28, 270, f"U{u}", t); cx, cy = x + 74, 246; s.m.add_circle(s.P(cx, cy), 13, dxfattribs={"layer": "THIET_BI"}); s.t(cx, cy + 3, f"-M{u}", 2.5, "c"); s.t(cx, cy - 2.5, "NEMA 17\n" + m, 1.8, "c")
    for i, (p, py) in enumerate((("A+", 264), ("A-", 252), ("B+", 240), ("B-", 228))):
        s.pin(f"U{u}:{p}", x + 28, py, "r"); s.pin(f"M{u}:{p}", x + 54, py); s.t(x + 54, py + 3, p.replace("-", "–"), 1.8, "c"); s.w(700 + 4 * (u - 1) + i + 1); dy = py - cy; ex = cx - math.sqrt(max(13 ** 2 - min(abs(dy), 10) ** 2, 0)); yy = cy + math.copysign(min(abs(dy), 10 if abs(dy) > 10 else abs(dy)), dy)
        s.line((x + 54.9, py), (x + 58.5, py), (x + 58.5, yy), (ex, yy), layer="DAY_DONG_CO") if abs(py - yy) > .1 else s.line((x + 54.9, py), (ex, py), layer="DAY_DONG_CO")
s.notes(25, 215, ["Hai dây động cơ đo thấy thông nhau (vài ôm) là một cuộn. Một cuộn vào A+/A–, cuộn kia vào B+/B–.", "Quay ngược: đảo A+ với A–, hoặc đổi chiều trong chương trình. Rung mà không quay: hai cuộn bị lẫn.", "Không rút dây động cơ khi driver đang có điện."])
s.head(236, 281, "B. Công tắc gạt trên TB6600")
for u, x, t, cfg in ((0, 240, "Vi bước 8 = 1600 xung/vòng", (0, 1, 0)), (1, 310, "Dòng 1,5 A", (1, 1, 0))):
    s.rect(x, 240, x + 42, 270); s.t(x + 21, 235, t, 2, "c")
    for i, on in enumerate(cfg):
        X = x + 8 + 13 * i; s.rect(X - 3, 247, X + 3, 261, "KY_HIEU"); h = s.m.add_hatch(dxfattribs={"layer": "KY_HIEU"}); b = 254 if on else 247; h.paths.add_polyline_path([s.P(*q) for q in ((X - 3, b), (X + 3, b), (X + 3, b + 7), (X - 3, b + 7))], is_closed=True); s.t(X, 265, "ON" if on else "OFF", 1.8, "c"); s.t(X, 243.5, f"S{i + 1 + 3 * u}", 1.8, "c")
s.notes(236, 226, ["U1 và U2 gạt giống nhau, gạt khi đã tắt điện. Một số hãng in bảng khác:\nluôn theo bảng in trên vỏ driver thật.", "Động cơ nóng quá mà vẫn đủ lực: giảm xuống 1,0 A (S4 ON, S5 OFF, S6 ON)."])
s.line((25, 196), (405, 196), layer="BANG"); s.head(25, 189, "C. Loadcell và ngõ analog")
s.dev(27, 100, 55, 178, "BW", "Loadcell\n1 kg"); s.dev(95, 100, 133, 178, "A2", "Module\nloadcell\n(tự thiết kế)", "KHUAT"); s.dev(172, 100, 212, 178, "A1", "PLC\ncầu đấu X11")
for i, p in enumerate(("E+", "E-", "S+", "S-")): y = 171 - 13 * i; s.pin(f"BW:{p}", 55, y, "r"); s.pin(f"A2:{p}", 95, y, "l"); s.w(801 + i)
s.pin("BW:lưới", 55, 110, "r"); s.pin("X1:13b", 80, 94); s.t(83, 94, "X1:13b"); s.w(404, (80, 110), at=0); s.ins("DAT_PE", 80, 93.1)
for x in (59.5, 63.5): s.line((x, 110 if x < 60 else 129), (x, 174), layer="DAY_PE", lt="KHUAT")
s.line((59.5, 174), (63.5, 174), layer="DAY_PE", lt="KHUAT"); s.line((63.5, 129), (59.5, 129), layer="DAY_PE", lt="KHUAT")
for p, q, y, n in (("AO", "AI0", 166, 805), ("AGND", "2M", 140, 806)): s.pin(f"A2:{p}", 133, y, "r"); s.pin(f"A1:{q}", 172, y, "l", {"AI0": "AI 0 (2)", "2M": "2M (1)"}[q])
s.w(805); s.w(806); s.pin("A1:AI1", 172, 120, "l", "AI 1 (3)"); s.w(807, (163, 140), (163, 120), at=1); s.ins("DIEM_NOI", 163, 140)
s.notes(25, 80, ["Ngõ analog của CPU có 10 bit, khoảng 1000 nấc. Nếu 10 V = 1 kg thì mỗi nấc khoảng 1 g: quá thô cho liều 10 g.\nA2 phải trừ sẵn khối lượng bộ cấp liệu rỗng và cho 0–200 g bột ứng với 0–10 V: mỗi nấc khoảng 0,2 g.", "A2 cần bước đọc loadcell và bước xuất áp mịn hơn 0,2 g (DAC từ 12 bit); ngõ ra không vượt 10 V.", "805 và 806 xoắn đôi. AI 1 không dùng, nối tắt với 2M theo sổ tay Siemens.",
    "Màu dây loadcell thường gặp: đỏ E+, đen E–, xanh lá S+, trắng S–. Xem tem loadcell thật.", "Lưới chống nhiễu chỉ nối đất một đầu. Không đi dây loadcell cùng máng với dây động cơ.", "A2 vẽ nét đứt: tên chân là đề nghị, sửa theo mạch thật."])
s.head(236, 189, "D. Cảm biến cốc B2 và mạch A3"); s.dev(236, 106, 262, 168, "B2", "E18-\nD80NK"); s.rect(284, 92, 390, 180, lt="KHUAT"); s.t(386, 96.5, "-A3", 2.5, "r")
for p, q, y, n in (("nâu", "5V", 160, 505), ("đen", "IN", 136, 507), ("xanh", "GND5", 112, 506)): s.pin(f"B2:{p}", 262, y, "r"); s.pin(f"A3:{q}", 284, y); s.w(n); s.t(286, y - 3, q)
for p, y, t in (("24V", 170, "207 → tờ 5"), ("OUT", 128, "504 → tờ 6"), ("0V", 112, "312 → tờ 5")): s.ins("DAU_NOI", 390, y); s.t(388, y + 3, p, 1.8, "r"); s.t(392, y, t, 1.5)
k = lambda *p: s.line(*p, layer="KY_HIEU"); s.rect(330, 152, 356, 176, "KY_HIEU"); s.t(343, 164, "Hạ áp\n24 → 5 V", 1.8, "c")
k((356, 170), (389.1, 170)); k((284.9, 160), (330, 160)); k((343, 152), (343, 112)); k((284.9, 112), (389.1, 112)); s.ins("DIEM_NOI", 343, 112); s.ins("DIEM_NOI", 310, 160)
k((310, 160), (310, 156)); s.ins("DIEN_TRO", 310, 151); s.t(313, 151, "R7 330 Ω"); k((310, 146), (310, 126), (297, 126), (297, 136), (284.9, 136)); k((307, 139.5), (313, 139.5), (310, 134.5), (307, 139.5)); k((307, 134.5), (313, 134.5)); s.rect(302, 121, 376, 144, "KY_HIEU", "KHUAT"); s.t(325, 124, "PC817", 1.8, "c")
for a in (0, 2.6): k((315, 135 + a), (322, 135 + a)); k((320.4, 135.7 + a), (322, 135 + a), (320.4, 134.3 + a))
k((361, 141), (361, 131)); k((361, 137.5), (368, 141), (368, 170)); s.ins("DIEM_NOI", 368, 170); k((361, 134.5), (368, 131), (368, 128), (389.1, 128)); k((365.2, 133.6), (368, 131), (364.5, 131.5))
s.notes(236, 86, ["Có cốc: dây đen bị kéo xuống 0 V, opto dẫn, I0.3 = 1.", "B2 chỉ chịu 5 V. Chỉnh mạch hạ áp (ví dụ LM2596) đúng 5 V trước khi cắm cảm biến.", "Màu dây thường gặp: nâu +5 V, xanh dương 0 V, đen tín hiệu. Có lô dùng đỏ, xanh lá, vàng:\nxem tem cảm biến thật.", "Nếu A2 có sẵn ngõ 5 V và một kênh opto thì gộp A3 vào A2."])

# ================================================================= 8. SO DAY TAI CHAN
s = Sheet(d, "SƠ ĐỒ ĐẤU DÂY – SỐ DÂY TẠI TỪNG CHÂN", "DD-04")
def strip(x, y, dv, pins, title, cw=13, lab={}):
    s.t(x, y + 17, title, 2); s.rect(x, y, x + cw * len(pins), y + 14); s.line((x, y + 7), (x + cw * len(pins), y + 7), layer="KY_HIEU")
    for i, p in enumerate(pins):
        X = x + i * cw; l = AT.get(f"{dv}:{p}", []); i and s.line((X, y), (X, y + 14), layer="KY_HIEU"); s.t(X + cw / 2, y + 10.5, lab.get(p, p).replace("-", "–"), 1.8, "c"); s.t(X + cw / 2, y + 3.5, " / ".join(map(str, l)) if len(l) < 2 else "", 2.2, "c")
        if len(l) == 2: s.t(X + cw / 2, y + 5.1, str(l[0]), 1.8, "c"); s.t(X + cw / 2, y + 2, str(l[1]), 1.8, "c")
        if not l: s.line((X + cw / 2 - 1.5, y + 3.5), (X + cw / 2 + 1.5, y + 3.5), layer="BANG")
x, y = 31, 250; s.t(25, y + 25, "-X1  Cầu đấu 13 chân 2,5 mm² (a: phía máng trên, b: phía máng giữa)", 2); s.rect(x, y, x + 143, y + 21); [s.line((x, y + v), (x + 143, y + v), layer="KY_HIEU") for v in (7, 14)]
for i in range(1, 14):
    X = x + (i - 1) * 11; i > 1 and s.line((X, y), (X, y + 21), layer="NET_THAY" if i in (6, 12) else "KY_HIEU"); s.t(X + 5.5, y + 10.5, str(i), 2.5, "c")
    for r, yy in (("a", y + 17.5), ("b", y + 3.5)): l = AT.get(f"X1:{i}{r}", []); s.t(X + 5.5, yy, str(l[0]) if l else "–", 2.2, "c")
s.t(x - 3, y + 17.5, "a", 2.2, "c"); s.t(x - 3, y + 3.5, "b", 2.2, "c")
for a, b, t in ((0, 5, "+24 V, thanh cầu 5 chân"), (5, 11, "0 V, thanh cầu 6 chân"), (11, 13, "PE")): s.line((x + a * 11 + 1, y - 2), (x + b * 11 - 1, y - 2), layer="THANH_NGUON"); s.t(x + (a + b) * 5.5, y - 5.5, t, 1.8, "c")
strip(186, 254, "Q1", ["1", "3"], "-Q1 vào (máng giữa)", 15); strip(236, 254, "Q1", ["2", "4"], "-Q1 ra (máng dưới)", 15); strip(284, 254, "G1", DEV["G1"][1], "-G1  Nguồn S-75-24", 12); a1 = DEV["A1"][1]; strip(360, 254, "A1", a1[32:], "-A1  PLC X11, chân 1–3", 13)
strip(25, 214, "A1", a1[:20], "-A1  PLC X10 (phía máng trên), chân 1–20", lab={"L+ra": "L+ ra", "Mra": "M ra", "FE": "PE"}); strip(25, 184, "A1", a1[20:32], "-A1  PLC X12 (phía máng giữa), chân 1–12")
strip(25, 154, "U1", E.TB, "-U1  TB6600 đĩa quay (R1 ở PUL+, R2 ở DIR+)"); strip(25, 124, "U2", E.TB, "-U2  TB6600 trục vít (R3 ở PUL+, R4 ở DIR+)")
strip(200, 184, "A2", DEV["A2"][1], "-A2  Module loadcell"); strip(200, 154, "A3", DEV["A3"][1], "-A3  Mạch 5 V + chuyển mức"); strip(290, 154, "B1", DEV["B1"][1], "-B1  Công tắc hành trình"); strip(345, 154, "B2", DEV["B2"][1], "-B2  Cảm biến cốc")
strip(200, 124, "S1", DEV["S1"][1], "-S1  Nút CHẠY (R5 ở chân +)"); strip(267, 124, "S2", DEV["S2"][1], "-S2  Nút DỪNG (R6 ở chân +)"); strip(335, 124, "BW", DEV["BW"][1], "-BW  Loadcell")
strip(25, 94, "M1", DEV["M1"][1], "-M1  Động cơ đĩa"); strip(92, 94, "M2", DEV["M2"][1], "-M2  Động cơ trục vít"); strip(159, 94, "XP", DEV["XP"][1], "-XP  Phích 220 V")
s.head(25, 80, "Ghi chú"); s.notes(25, 73, ["Đứng ở thiết bị nào thì nhìn khối đó: hàng trên là tên chân, hàng dưới là số dây. Gạch ngang: để trống.", "Trên PLC các chân ghi DI a .0… và DQ a .0…; a = byte 0, b = byte 1.", "Thứ tự chân PLC lấy từ sổ tay Siemens. TB6600, nguồn và nút khác nhau giữa các hãng:\nnối theo tên in trên thiết bị, không theo vị trí.", "Hai số trong một ô: hai dây vào cùng một chân, bấm chung một đầu cos đôi."])

# ================================================================= 9. BANG DAY
s = Sheet(d, "BẢNG DÂY VÀ TRÌNH TỰ ĐÓNG ĐIỆN LẦN ĐẦU", "DD-05"); show = lambda e: e.replace("-", "–").replace("A1:FE", "A1:PE")
rows = [(str(w[0]), show(w[1]), show(w[2]), E.C[w[3]][0], w[4], str(E.length(w) // 10), " + ".join(w[5]), w[6]) for w in E.WIRES]; h = math.ceil(len(rows) / 2); co = [("Số", 10), ("Từ", 20), ("Đến", 20), ("Màu", 27), ("mm²", 11), ("cm", 10), ("Đường đi", 36), ("Ghi chú", 52)]
s.table(23, 283, co, rows[:h], 4.5); y = s.table(221, 283, co, rows[h:], 4.5) - 10; s.head(25, y, "Đóng điện lần đầu: làm đúng thứ tự, sai bước nào dừng ở bước đó")
s.notes(25, y - 8, ["Rút phích. Đo thông mạch: chấu đất của phích với vỏ G1 phải thông. Gạt Q1 lên, đo L với PE và N với PE: không được thông.", "Đo X1:1 với X1:6: không được chập (số đo có thể nhảy rồi tăng dần do tụ điện).", "Tháo dây 202, 203, 204, 205, 206, 207, 208, 210 khỏi X1 và dây 805 khỏi A2. Gắn nắp che cầu đấu 220 V của G1.", "Cắm điện, gạt Q1. Đo X1:1 với X1:6: khoảng 24 V, cực dương ở X1:1. Tắt điện, rút phích.",
    "Lắp 202 và 203, bật điện: đèn PLC sáng. Tắt điện, lắp 207 (chưa cắm B2), bật điện, đo A3:5V với A3:GND5 được 5 V. Tắt điện, cắm B2.", "Lắp 208 và 210, bật điện. Nhấn S1, S2, B1, rồi đưa cốc vào B2: đèn I0.0, I0.1, I0.2, I0.3 trên PLC lần lượt sáng. Tắt điện.", "Gạt công tắc trên U1, U2, kiểm tra cặp cuộn động cơ, lắp 204 và 205.", "Bật điện, chạy từng động cơ ở tốc độ thấp, tay để gần Q1. Sau 10 phút xem driver và động cơ có quá nóng không. Tắt điện.",
    "Lắp 206, bật điện. Đo A2:AO với A2:AGND: nằm trong 0–10 V và tăng khi ấn rất nhẹ lên bộ cấp liệu.", "Tắt điện, lắp 805, bật điện, đọc IW64 trên PLC."], gap=5)
s.notes(226, y, ["Chiều dài là ước tính theo bản vẽ bố trí; ướm dây thật trước khi cắt.", "“Khe máy”: khe 24 mm giữa đế máy và bảng điện. Các tên khác là máng dây."], gap=4)

miss = set(E.BY) - set(cad.DRAWN); assert not miss, miss; print("moi day deu co tren so do: OK")
cad.save(d, os.path.join(H, "BanVe_BangDien"))
