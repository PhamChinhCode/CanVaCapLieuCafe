"""So do bo tri bang dien 2D dung ti le (mm). Chay: python BangDien/ve_bang_dien.py -> bang_dien.pdf va 2 anh PNG."""
import sys, os
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, "..", "..", "src"))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
from matplotlib.collections import PolyCollection
from matplotlib.backends.backend_pdf import PdfPages
plt.rcParams["font.family"] = "Arial"

W, H, M, D, DH = 400, 620, 10, 33, 45                 # tam go; le; mang nhua rong x cao
BOARD_T, FOOT, RAIL = 15, 10, 7.5
Y0, X0 = 140, -294                                     # goc tam go trong he toa do may (xem mat bang)
R3, R2, R1 = (M + D, M + D + 124), (M + 2 * D + 124, M + 2 * D + 278), (M + 3 * D + 278, M + 3 * D + 468)   # hang cau dau / PLC / nguon
IN = (M + D, W - M - D)
c = lambda r: (r[0] + r[1]) / 2
y3, y2 = c(R3), c(R2); y1 = R1[0] + 20 + 125.2 / 2
AC, DC, PL, DR, SG = "#f5b7b1", "#aed6f1", "#a9dfbf", "#f9e79f", "#d7bde2"
# ma, ten tren hinh, x0, rong, cao, tam y, sau (tinh tu mat ray), mau
T = 5.2
DEV = [
 ("X1", "L N PE", 55, 24.8, 57, y1, 47, AC), ("Q1", "RCBO\n2P", 84, 36, 86, y1, 70, AC), ("G1", "NGUỒN\n24 VDC\n10 A\n240 W", 140, 63, 125.2, y1, 113.5, DC),
 ("F1–F6", "CẦU CHÌ", 220, 37.2, 73, y1, 57, DC), ("K1", "CON-\nTACTOR", 271, 45, 77, y1, 95, DC), ("G2", "24→5V", 323, 17.5, 90, y1, 54.5, DC),
 ("A1", "PLC S7-1200\nCPU 1214C\nDC/DC/DC\n+ CB 1241 RS485", 55, 110, 100, y2, 75, PL),
 ("A2", "TB6600\nĐĨA", 246, 33, 96, y2, 57, DR), ("A3", "TB6600\nVÍT", 309, 33, 96, y2, 57, DR),
 ("A4", "CÂN", 55, 35, 102.5, y3, 111, SG), ("K2 K3", "", 94, 12.4, 80, y3, 94, SG)]
x = 115
TB = []
for ma, n, ten in (("X2", 13, "24V / 0V / 5V"), ("X3", 6, "cảm biến"), ("X4", 12, "nút, đèn"), ("X5", 10, "động cơ")):
    TB.append((ma, n, ten, x)); DEV.append((ma, "", x, n * T, 48, y3, 47, SG if ma != "X5" else DR)); x += n * T + 4
STOP = [(47, y1), (340.5, y1), (47, y2), (210, y2), (47, y3), (106.6, y3), (x - 3.5, y3)]                       # chan cuoi ray, rong 8 (giua: 8)
RES = (165, 45, 100, y2)                                                                                        # cho module mo rong
DUCT = [(M, M, D, H - 2 * M), (W - M - D, M, D, H - 2 * M)] + [(IN[0], y, IN[1] - IN[0], D) for y in (M, R3[1], R2[1], R1[1])]

# ---------------------------------------------------------------- KIEM TRA
def check():
    e = []
    B = [(d[0], d[2], d[2] + d[3], d[5] - d[4] / 2, d[5] + d[4] / 2) for d in DEV]
    for i, a in enumerate(B):
        if a[1] < IN[0] or a[2] > IN[1]: e.append((a[0], "cham mang doc"))
        if not any(r[0] + 9 <= a[3] and a[4] <= r[1] - 9 for r in (R1, R2, R3)): e.append((a[0], "qua sat mang ngang"))
        for b in B[i + 1:]:
            if min(a[2], b[2]) > max(a[1], b[1]) + 1e-6 and min(a[4], b[4]) > max(a[3], b[3]): e.append((a[0], b[0], "chong nhau"))
    g = next(b for b in B if b[0] == "G1"); p = next(b for b in B if b[0] == "A1")
    print("ray cau dau het o x =", round(x + 4.5, 1), "/", IN[1]); print("nguon ho tren/duoi:", round(R1[1] - g[4], 1), round(g[3] - R1[0], 1)); print("PLC ho tren/duoi:", p[3] - R2[0], R2[1] - p[4])
    # khe voi mat duoi mang vao (do tren mo hinh v9): z = 89.6 tai y = 110, doc 0.445
    top = BOARD_T + FOOT
    chute = lambda y: 89.6 + .4452 * (y - 110)
    items = [(d[0], d[2], d[2] + d[3], d[5] - d[4] / 2, top + RAIL + d[6]) for d in DEV] + [("mang nhua", *(q[0], q[0] + q[2], q[1]), top + DH) for q in DUCT]
    for n, a, b, yy, z in items:
        if b + X0 > -36 and a + X0 < 36 and Y0 + yy < 252: print("duoi mang vao:", n, "dinh", z, "khe", round(chute(Y0 + yy) - z, 1))
    g9 = 16.6 + (Y0 - 110) * 1.565; print("mep tam go, dinh", top, "khe voi gia do 09:", round(g9 - top, 1), "| mang nhua khe:", round(16.6 + (Y0 + M - 110) * 1.565 - top - DH, 1))
    print("LOI:", e or "khong")
    assert not e

# ---------------------------------------------------------------- VE
def rect(a, x, y, w, h, fc, ec="#222", lw=.8, **k): a.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, **k))
def dim(a, p, q, t, off=0, v=False, fs=8):
    if v:
        a.annotate("", (off, p), (off, q), arrowprops=dict(arrowstyle="<->", lw=.7, shrinkA=0, shrinkB=0)); a.text(off - 2, (p + q) / 2, t, rotation=90, ha="right", va="center", fontsize=fs)
    else:
        a.annotate("", (p, off), (q, off), arrowprops=dict(arrowstyle="<->", lw=.7, shrinkA=0, shrinkB=0)); a.text((p + q) / 2, off + 2, t, ha="center", va="bottom", fontsize=fs)
def panel(a, text=True):
    rect(a, 0, 0, W, H, "#ecd9b8", lw=1.4)
    for X, Y, w, h in DUCT:
        rect(a, X, Y, w, h, "#d5d8dc")
        for k in range(1, int(max(w, h) // 8)):
            if w > h: a.plot([X + 8 * k] * 2, [Y, Y + 6], c="#909497", lw=.35); a.plot([X + 8 * k] * 2, [Y + h - 6, Y + h], c="#909497", lw=.35)
            else: a.plot([X, X + 6], [Y + 8 * k] * 2, c="#909497", lw=.35); a.plot([X + w - 6, X + w], [Y + 8 * k] * 2, c="#909497", lw=.35)
    for y, x1 in ((y1, IN[1] - 2), (y2, 222), (y3, IN[1] - 2)): rect(a, IN[0] + 2, y - 17.5, x1 - IN[0] - 2, 35, "#f4f6f7", "#7b7d7d"); a.plot([IN[0] + 2, x1], [y - 12, y - 12], [IN[0] + 2, x1], [y + 12, y + 12], c="#b2babb", lw=.5)
    X, w, h, y = RES; rect(a, X, y - h / 2, w, h, "none", "#1e8449", 1, ls="--")
    for X, y in STOP: rect(a, X, y - 22, 8, 44, "#909497")
    for ma, t, X, w, h, y, dp, col in DEV:
        rect(a, X, y - h / 2, w, h, col, lw=1)
        if ma[0] == "X" or ma == "F1–F6" or ma == "K2 K3":
            n = round(w / (T if ma[0] == "X" and ma != "X1" else 6.2))
            for k in range(1, n): a.plot([X + w * k / n] * 2, [y - h / 2, y + h / 2], c="#555", lw=.4)
    for X, w in ((246, 33), (309, 33)):
        for s in (-1, 1): a.add_patch(Circle((X + w / 2, y2 + s * 43.5), 2.2, fc="w", ec="#222", lw=.6))
    for X, Y in ((5, 5), (W - 5, 5), (5, H - 5), (W - 5, H - 5)): a.add_patch(Circle((X, Y), 2.5, fc="w", ec="#222", lw=.8))

def sheet1():
    f = plt.figure(figsize=(16.54, 11.69)); a = f.add_axes([.01, .03, .52, .92]); a.set_aspect("equal"); a.axis("off"); a.set_xlim(-75, 475); a.set_ylim(-50, 665)
    panel(a)
    for ma, t, X, w, h, y, dp, col in DEV:
        if ma in ("A1", "G1"): a.text(X + w / 2, y, ma + "\n" + t, ha="center", va="center", fontsize=8.5, weight="bold")
        elif ma in ("Q1", "K1", "A2", "A3", "A4"): a.text(X + w / 2, y, ma + "\n" + t, ha="center", va="center", fontsize=6.6, weight="bold", linespacing=1.3)
        elif ma == "G2": a.text(X + w / 2, y, "G2  24→5 V", ha="center", va="center", fontsize=7, weight="bold", rotation=90)
        elif ma == "K2 K3": a.text(X + w / 2, y, "K2  K3", ha="center", va="center", fontsize=6.8, weight="bold", rotation=90, bbox=dict(fc=col, ec="none", pad=.6))
        else: a.text(X + w / 2, y + h / 2 + 2, ma, ha="center", va="bottom", fontsize=7.5, weight="bold")
    for ma, n, ten, X in TB: a.text(X + n * T / 2, y3 - 27, ten if n > 6 else "cảm\nbiến", ha="center", va="top", fontsize=6.6)
    a.text(RES[0] + 22.5, y2, "Chừa chỗ\nmodule\nmở rộng\n45 mm", ha="center", va="center", fontsize=6.8, color="#1e8449")
    for r, t, col in ((R1, "KHU 1\nNGUỒN, BẢO VỆ", "#922b21"), (R2, "KHU 2\nPLC, DRIVER", "#1e8449"), (R3, "KHU 3\nCẦU ĐẤU, CÂN", "#6c3483")):
        a.plot([W + 8, W + 14, W + 14, W + 8], [r[0], r[0], r[1], r[1]], c=col, lw=1.5); a.text(W + 20, c(r), t, rotation=90, ha="left", va="center", fontsize=9, color=col, weight="bold")
    a.text(W / 2, R1[1] + D / 2, "máng nhựa đi dây 33 × 45, có nắp", ha="center", va="center", fontsize=7.5)
    dim(a, 0, W, "400", H + 14, fs=10); dim(a, IN[0], IN[1], "314 (ray DIN 35 mm dài 310)", -16)
    dim(a, 0, H, "620", -48, True, 10)
    for p, q in ((0, M), (M, M + D), R3, (R3[1], R2[0]), R2, (R2[1], R1[0]), R1, (R1[1], H - M)): dim(a, p, q, f"{q - p:g}", -14, True, 7)
    a.annotate("Điện 230 V vào (góc trên trái,\ntách khỏi dây tín hiệu)", (60, H), (20, H + 24), fontsize=8, color="#922b21", arrowprops=dict(arrowstyle="->", color="#922b21", lw=1.4))
    a.annotate("", (W / 2, -38), (W / 2, -20), arrowprops=dict(arrowstyle="->", lw=1.6)); a.text(W / 2 + 6, -32, "Dây ra máy: cảm biến, loadcell bên trái; động cơ bên phải", fontsize=8.5, va="center")
    f.text(.545, .945, "BẢNG ĐIỆN MÁY CẤP LIỆU CÀ PHÊ: BỐ TRÍ THIẾT BỊ", fontsize=14, weight="bold"); f.text(.545, .925, "Nhìn từ trên xuống mặt bảng. Đơn vị mm, vẽ đúng tỉ lệ. Bản 1, để duyệt.", fontsize=9)
    R = [("Q1", "RCBO 2P C10, 30 mA: chống quá tải, ngắn mạch, rò điện", "1", "36 × 86 *"), ("X1", "Cầu đấu 230 V loại 4 mm² (L, N, 2 PE)", "4", "6,2 mỗi cái *"),
         ("G1", "Nguồn 24 VDC 10 A, Mean Well NDR-240-24", "1", "63 × 125,2 × 113,5"), ("F1–F6", "Cầu đấu cầu chì 5 × 20 (xem bảng dưới)", "6", "6,2 mỗi cái *"),
         ("K1", "Contactor cuộn 24 VDC, Schneider LC1D09BD", "1", "45 × 77 × 95"), ("G2", "Bộ đổi 24 V → 5 V 3 A, Mean Well DDR-15G-5", "1", "17,5 × 90 × 54,5"),
         ("A1", "PLC CPU 1214C DC/DC/DC + board CB 1241 RS485", "1", "110 × 100 × 75"), ("A2, A3", "Driver TB6600, gắn dựng cạnh, 2 vít mỗi cái", "2", "33 × 96 × 57"),
         ("A4", "Bộ đọc loadcell RS485 Modbus, Seneca Z-SG", "1", "17,5 (chừa 35) × 102,5 × 111"), ("K2, K3", "Relay bán dẫn 5 V → 24 V, Phoenix PLC-OSC-5DC", "2", "6,2 × 80 × 94"),
         ("X2–X5", "Cầu đấu 2,5 mm² (13 + 6 + 12 + 10)", "41", "5,2 × 48 *"), ("", "Ray DIN 35 × 7,5 (310 + 310 + 177 mm)", "≈ 0,8 m", ""), ("", "Máng nhựa 33 × 45 có nắp", "≈ 2,5 m", ""),
         ("S1", "Hộp nút rời: dừng khẩn, chạy, dừng, reset, tự động/tay", "1", "gắn cạnh trước"), ("H1", "Đèn tháp 3 màu có còi, 24 V", "1", "gắn rời")]
    b = f.add_axes([.545, .455, .445, .455]); b.axis("off")
    t = b.table([list(r) for r in R], colLabels=["Ký hiệu", "Thiết bị", "SL", "Rộng × cao × sâu"], colWidths=[.1, .56, .09, .25], cellLoc="left", bbox=[0, 0, 1, 1]); style(t, 8.3)
    b = f.add_axes([.545, .235, .215, .185]); b.axis("off"); f.text(.545, .427, "Tải 24 V và cầu chì", fontsize=10, weight="bold")
    t = b.table([["F1", "Driver đĩa (qua K1)", "2,0 A", "3,15 A"], ["F2", "Driver vít (qua K1)", "2,0 A", "3,15 A"], ["F3", "PLC, bộ đọc cân", "0,6 A", "2 A"], ["F4", "K1, đèn, còi", "0,45 A", "1 A"], ["F5", "G2 (cảm biến 5 V)", "0,1 A", "1 A"], ["F6", "Dự phòng", "", ""], ["", "Tổng / nguồn", "5,15 A", "10 A"]],
                colLabels=["", "Nhánh", "Ước tính", "Cầu chì"], colWidths=[.12, .46, .21, .21], cellLoc="left", bbox=[0, 0, 1, 1]); style(t, 8)
    b = f.add_axes([.775, .235, .215, .185]); b.axis("off"); f.text(.775, .427, "Ngõ vào, ngõ ra PLC", fontsize=10, weight="bold")
    t = b.table([["Vào 14", "Báo cốc, báo đĩa, chạy, dừng, reset,\ntự động/tay, trạng thái K1", "7"], ["Ra 10", "Xung + chiều đĩa, xung + chiều vít,\nENA chung, 3 đèn, còi", "9"], ["RS485", "Khối lượng từ A4", ""], ["Mạng", "Máy tính chạy WinCC", ""]],
                colLabels=["", "Dùng cho", "Dùng"], colWidths=[.16, .7, .14], cellLoc="left", bbox=[0, 0, 1, 1]); style(t, 7.6)
    f.text(.545, .215, "Ghi chú", fontsize=10, weight="bold")
    f.text(.545, .207, "1. Tấm gỗ phải dày 12–15 mm. Ván 1,5 mm không giữ được vít ray và sẽ võng. Bản vẽ này tính 15 mm, kê chân 10 mm.\n"
        "2. Dừng khẩn cắt trực tiếp cuộn K1, K1 cắt 24 V của hai driver; PLC vẫn có điện để báo lỗi.\n"
        "3. PLC ra 24 V: nối tiếp điện trở 2 kΩ ở mỗi ngõ PUL+, DIR+, ENA+ của TB6600, trừ khi driver ghi rõ chịu 24 V.\n"
        "4. Dây 230 V đi máng trên và máng trái. Dây động cơ đi máng phải. Cáp loadcell có lưới chống nhiễu vào thẳng A4.\n"
        "5. Nối PE: vỏ nguồn, ray DIN, đế máy có động cơ. Đánh số hai đầu mọi dây, đầu dây bấm cos.\n"
        "6. Nguồn hở 45 mm trên, 20 mm dưới; PLC hở 27 mm trên và dưới. Bảng đặt nằm nên tỏa nhiệt kém hơn treo đứng.\n"
        "7. Dấu *: kích thước phổ biến, phụ thuộc hãng. TB6600 có nhiều vỏ khác nhau. Đo hàng thật trước khi khoan.", fontsize=8.6, va="top", linespacing=1.55)
    return f
def style(t, fs):
    t.auto_set_font_size(False); t.set_fontsize(fs)
    for (r, k), q in t.get_celld().items():
        q.set_linewidth(.5); q.PAD = .03
        if r == 0: q.set_facecolor("#d5d8dc"); q.set_text_props(weight="bold")

def machine():
    import build
    build.P.ir_sensor = lambda t: build.P.cx(-54, 0, 0, 0, 9)
    return [(n, *s.tessellate(.4, .4), col) for n, (s, col) in build.assembly().items() if n[0] != "V"]
def draw(a, MM, u, v, depth, flip=1):
    """chieu mau phang: ve tam giac tu xa den gan"""
    import numpy as np
    P, C, Z = [], [], []
    for n, V, F, col in MM:
        V = np.array([(p.X, p.Y, p.Z) for p in V]); F = np.array(F); q = V[F]
        nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); L = np.linalg.norm(nn, axis=1) + 1e-12; s = flip * nn[:, depth] / L
        rgb = np.array(matplotlib.colors.to_rgb(col if isinstance(col, str) else "#888"))
        for k in np.where(s > 0.01)[0]: P.append(q[k][:, [u, v]]); C.append(.35 + .65 * (rgb * (.55 + .45 * s[k]))); Z.append(flip * q[k][:, depth].mean())
    o = np.argsort(Z); a.add_collection(PolyCollection([P[i] for i in o], facecolors=[C[i] for i in o], edgecolors=[C[i] for i in o], lw=.2))

def sheet2(MM):
    f = plt.figure(figsize=(16.54, 11.69)); f.text(.02, .955, "VỊ TRÍ BẢNG ĐIỆN CẠNH MÁY", fontsize=14, weight="bold"); f.text(.02, .935, "Đơn vị mm, vẽ đúng tỉ lệ. Mặt bằng cùng hướng với ảnh bạn gửi.", fontsize=9)
    a = f.add_axes([.02, .33, .96, .59]); a.set_aspect("equal"); a.axis("off"); a.set_xlim(-300, 870); a.set_ylim(200, -335)       # ngang = Y may, dung = X may (huong xuong)
    tr = matplotlib.transforms.Affine2D.from_values(0, 1, 1, 0, Y0, X0)                                                          # (u, v) cua bang -> (Y0 + v, X0 + u)
    n0, l0, t0 = len(a.patches), len(a.lines), 0; panel(a)
    for p in a.patches[n0:]: p.set_transform(tr + a.transData)
    for p in a.lines[l0:]: p.set_transform(tr + a.transData)
    draw(a, MM, 1, 0, 2)
    for ma, t, X, w, h, y, dp, col in DEV:
        if ma in ("A1", "G1", "Q1", "K1", "A2", "A3", "A4", "G2"): a.text(Y0 + y, X0 + X + w / 2, {"A1": "A1  PLC", "G1": "G1  nguồn 24 V", "A2": "A2  TB6600", "A3": "A3  TB6600", "A4": "A4  cân", "Q1": "Q1  RCBO", "K1": "K1", "G2": "G2"}[ma], ha="center", va="center", fontsize=8, weight="bold")
    a.text(Y0 + y3, X0 + 195, "cầu đấu", ha="center", va="center", fontsize=8, rotation=90, weight="bold", bbox=dict(fc=SG, ec="none", pad=1))
    dim(a, Y0, Y0 + H, "", X0 - 14); a.text(Y0 + H / 2, X0 - 18, "620", ha="center", va="bottom", fontsize=10); a.annotate("", (Y0 + H + 14, X0), (Y0 + H + 14, X0 + W), arrowprops=dict(arrowstyle="<->", lw=.7, shrinkA=0, shrinkB=0)); a.text(Y0 + H + 20, X0 + W / 2, "400", rotation=90, va="center", fontsize=10)
    a.annotate("", (104, 122), (Y0, 122), arrowprops=dict(arrowstyle="<->", lw=.7, shrinkA=0, shrinkB=0)); a.plot([104, 104], [104, 126], [Y0, Y0], [106, 126], c="k", lw=.5); a.text(122, 138, "36", ha="center", fontsize=9)
    a.add_patch(FancyBboxPatch((400, 122), 230, 60, boxstyle="round,pad=0,rounding_size=6", fc="#f7dc6f", ec="#222"))
    for k, (cc, r) in enumerate((("#c0392b", 19), ("#27ae60", 11), ("#e74c3c", 11), ("#2e86c1", 11), ("#222", 11))): a.add_patch(Circle((430 + k * 43, 152), r, fc=cc, ec="#222"))
    a.text(640, 152, "S1  hộp nút: dừng khẩn, chạy,\ndừng, reset, tự động/tay", fontsize=8.5, va="center")
    for r, cc in ((22, "#bdc3c7"), (15, "#e74c3c"), (8, "#f1c40f")): a.add_patch(Circle((345, 152), r, fc=cc, ec="#222"))
    a.text(315, 152, "H1  đèn tháp", fontsize=8.5, va="center", ha="right"); a.text(250, 190, "Phía người vận hành", fontsize=9, style="italic", ha="center")
    b = f.add_axes([.02, .03, .96, .28]); b.set_aspect("equal"); b.axis("off"); b.set_xlim(-300, 870); b.set_ylim(-20, 292)      # mat dung: ngang = Y, dung = Z; nhin tu phia nguoi van hanh (+X)
    top = FOOT + BOARD_T; rect(b, Y0, FOOT, H, BOARD_T, "#ecd9b8")
    for v in (30, H - 50): rect(b, Y0 + v, 0, 20, FOOT, "#555")
    for X, w, h, y, dp, col in sorted([d[2:] for d in DEV], key=lambda d: d[0]): rect(b, Y0 + y - h / 2, top + RAIL, h, dp, col)
    for X, Y, w, h in DUCT[2:]: rect(b, Y0 + Y, top, h, DH, "#d5d8dc")
    draw(b, MM, 1, 2, 0)
    b.plot([-300, 870], [0, 0], c="k", lw=1); b.text(-300, 270, "MẶT ĐỨNG\nnhìn từ phía người vận hành,\nkhông vẽ máng dọc phía trước", fontsize=9.5, va="top")
    b.text(Y0 + y1, top + RAIL + 120, "G1: cao 146 so với mặt bàn", ha="center", fontsize=8.5); b.text(Y0 + y2, top + RAIL + 82, "PLC, driver", ha="center", fontsize=8.5)
    b.annotate("A4 cao 144, nằm phía sau,\nkhông nằm dưới máng vào", (Y0 + y3 + 35, 140), (Y0 + y3 + 85, 205), fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=.7))
    return f

if __name__ == "__main__":
    check(); MM = machine()
    with PdfPages(os.path.join(H_, "bang_dien.pdf")) as pdf:
        for i, f in enumerate((sheet1(), sheet2(MM)), 1): pdf.savefig(f); f.savefig(os.path.join(H_, f"bang_dien_{i}.png"), dpi=130); plt.close(f)
