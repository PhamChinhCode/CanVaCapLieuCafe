"""Ve so do 2D tam de + may + bang dien (A3, 2 to). Duong bao may lay tu chinh mo hinh 3D."""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "src"))
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon as MP, Circle, FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages
from shapely.geometry import Polygon
from shapely.ops import unary_union
import build, panel as Q, parts as P
from params import *
plt.rcParams["font.family"] = "Arial"
MM = 1 / 25.4; W, HT = 420, 297
A = {}
build.P.ir_sensor = lambda t: P.cx(-54, 0, 0, 0, IR_D / 2)
for n, (s, c) in build.assembly().items():
    if n[0] != "V": A[n] = s
def sil(s, i=1, j=0, sj=-1):
    """Bong cua khoi len mat phang (i ngang, sj*j doc)."""
    v, t = s.tessellate(.6, .4); v = np.array([(p.X, p.Y, p.Z) for p in v]); q = np.c_[v[:, i], sj * v[:, j]]
    return unary_union([g for g in (Polygon(q[list(k)]) for k in t) if g.area > 1e-4]).simplify(.2)
def draw(ax, g, **k):
    for p in getattr(g, "geoms", [g]):
        if p.area > 4: ax.add_patch(MP(np.array(p.exterior.coords), **k))
def new():
    f = plt.figure(figsize=(W * MM, HT * MM)); bg = f.add_axes([0, 0, 1, 1]); bg.set_xlim(0, W); bg.set_ylim(0, HT); bg.axis("off")
    bg.add_patch(Rectangle((8, 8), W - 16, HT - 16, fill=False, lw=1)); return f, bg
def axmm(f, x, y, w, h, xl, yl):
    a = f.add_axes([x / W, y / HT, w / W, h / HT]); a.set_xlim(*xl); a.set_ylim(*yl); a.set_aspect("equal"); a.axis("off"); return a
def dim(ax, p, q, off, txt=None, fs=7, vert=False):
    """Kich thuoc ngang (vert=False) tai y=off, hoac doc tai x=off."""
    c = dict(color="#444", lw=.5)
    if vert:
        for z in (p, q): ax.plot([off - 3, off + 3], [z, z], **c)
        ax.annotate("", (off, p), (off, q), arrowprops=dict(arrowstyle="<->", lw=.6, color="#444", shrinkA=0, shrinkB=0))
        ax.text(off - 3, (p + q) / 2, txt or f"{abs(q - p):g}".replace(".", ","), rotation=90, ha="right", va="center", fontsize=fs, color="#222")
    else:
        for z in (p, q): ax.plot([z, z], [off - 3, off + 3], **c)
        ax.annotate("", (p, off), (q, off), arrowprops=dict(arrowstyle="<->", lw=.6, color="#444", shrinkA=0, shrinkB=0))
        ax.text((p + q) / 2, off + 2, txt or f"{abs(q - p):g}".replace(".", ","), ha="center", va="bottom", fontsize=fs, color="#222")
def rect(ax, y0, y1, x0, x1, fc, ec, t="", fs=7, z=3, rot=0, tc="#111", **k):
    ax.add_patch(Rectangle((y0, -x1), y1 - y0, x1 - x0, fc=fc, ec=ec, zorder=z, lw=k.pop("lw", 1), **k))
    if t: ax.text((y0 + y1) / 2, -(x0 + x1) / 2, t, ha="center", va="center", fontsize=fs, rotation=rot, color=tc, zorder=z + 5, linespacing=1.25)
def table(bg, x, y, cols, rows, rh=5.2, fs=6.6, head="#2f3e4d"):
    tw = sum(c for _, c in cols); bg.add_patch(Rectangle((x, y - rh), tw, rh, fc=head, ec="none")); xx = x
    for t, c in cols: bg.text(xx + 1.2, y - rh / 2, t, color="w", fontsize=fs, va="center", weight="bold"); xx += c
    for r in rows:
        n = max(str(c).count("\x0a") + 1 for c in r); h = rh + (n - 1) * 2.9; y0 = y - rh; y -= h; xx = x
        for v, (_, c) in zip(r, cols): bg.text(xx + 1.2, y0 - h / 2, v, fontsize=fs, va="center", linespacing=1.2); xx += c
        bg.plot([x, x + tw], [y0 - h] * 2, color="#bbb", lw=.5)
    return y - rh

X0, X1, Y0, Y1 = -Q.PX, Q.PX, Q.PY0, Q.PY1
def plan(ax):
    ax.add_patch(FancyBboxPatch((Y0 + 15, -X1 + 15), Y1 - Y0 - 30, X1 - X0 - 30, boxstyle="round,pad=15", fc="#f6ead6", ec="#d32f2f", lw=1.8, zorder=1))
    lay = [("01", "#e3e6e9"), ("02", "#e3e6e9"), ("10", "#dfe4e8"), ("04", "#cfd6db"), ("05", "#ffffff"), ("07", "#d9dddf"), ("06", "#f3b7ae"), ("12", "#c3c9ce"), ("11", "#e2c79b"), ("08", "#f3b7ae"), ("14", "#bcd7f2"), ("16", "#eef1f3"), ("M2", "#9aa1a7"), ("20", "#9ed9b6"), ("S_cong", "#222222")]
    for k, (pre, col) in enumerate(lay):
        for n, s in A.items():
            if n.startswith(pre): draw(ax, sil(s), fc=col, ec="#2b3440", lw=.55, zorder=2 + k * .1, alpha=.55 if pre == "16" else 1)
    g = dict(fc="#c9efc9", ec="#2e9e3f", lw=1.2)
    for n, (a, c, p, q) in Q.DUCTS.items():
        if a == "y": rect(ax, p, q, c - Q.DW / 2, c + Q.DW / 2, z=2.2 if n[:2] == "M2" else 3, **g)
        else: rect(ax, c - Q.DW / 2, c + Q.DW / 2, p, q, z=3, **g)
    for s in (-1, 1): rect(ax, Q.RY0, Q.RY1, s * Q.RX - 17.5, s * Q.RX + 17.5, "#f7cfd0", "#d98a8d", z=3)
    R = Q.RX; m = Q.MOD
    rect(ax, m[1], m[2], m[0] - m[3] / 2, m[0] + m[3] / 2, "#b9cdfa", "#2f62d9", "Module\nloadcell\n(bạn tự\nthiết kế)\n60 × 90", 6.5, 5, ls="--")
    rect(ax, 130, 216, -R - 23, -R + 23, "#d7dade", "#555", "X1  Cầu đấu 13 chân\n24 V  ·  0 V  ·  PE", 6.5, 5)
    rect(ax, 219, 254, -R - 35, -R + 35, "#d9c8f5", "#7b3fb5", "A3\n5 V +\nchuyển\nmức", 6.5, 5)
    rect(ax, 331, 441, -R - 50, -R + 50, "#a8e3e6", "#12949b", "A1\nPLC S7-1200\nCPU 1214C\n110 × 100", 8, 5)
    for k, y in enumerate(Q.DRV_Y, 1): rect(ax, y - 31.2, y + 5.3, R - 49, R + 49, "#ffe873", "#c79a00", f"U{k}  TB6600  " + ("đĩa quay" if k == 1 else "trục vít"), 7, 5, 90)
    rect(ax, 228, 387, R - 48.75, R + 48.75, "#ffc98a", "#e07b00", "G1\nNguồn 24 V – 3 A\n159 × 98 × 38", 8, 5)
    rect(ax, 367, 387, R - 37, R + 37, "#d99a55", "#a85d00", "Cầu đấu", 6, 6, 90)
    rect(ax, 407.4, 443, R - 39.5, R + 39.5, "#f6a6a0", "#d32f2f", "Q1 Aptomat\n2P", 7.5, 5, 90)
    rect(ax, Q.HY0, Q.HY1, Q.HX0, Q.HX1, "#5b6672", "#222", z=5)
    for y, t, c in zip(Q.BTN_Y, ("CHẠY", "DỪNG"), ("#19c15a", "#e53935")):
        ax.add_patch(Circle((y, -(Q.HX0 + 18)), 8.5, fc=c, ec="#111", zorder=7)); ax.text(y, -(Q.HX0 + 37), t, color="w", fontsize=5.8, weight="bold", ha="center", va="center", zorder=8)
    for y0, y1 in ((2, 14), (94, 106)): rect(ax, y0, y1, 148, 172, "#5b6672", "#222", z=5)

with PdfPages(os.path.join(H, "so_do_bo_tri.pdf")) as pdf:
    # ---------------------------------------------------------------- TO 1
    f, bg = new(); k = 2.25                                     # ti le 1:2.15
    ax = axmm(f, 14, 62, 392, 220, (Y0 - 40, Y0 - 40 + 392 * k), (X0 - 45, X0 - 45 + 220 * k)); plan(ax)
    dim(ax, Y0, Y1, 222, "760"); dim(ax, -X1, -X0, Y0 - 14, "400", vert=True)
    dim(ax, Y0, -104, -214, "174"); dim(ax, -104, 104, -214, "208 (đế máy)"); dim(ax, 104, 128, -214, "24"); dim(ax, 128, 473, -214, "345 (vùng bảng điện)"); dim(ax, 473, Y1, -214, "9")
    for a, b in ((-X0, 192), (192, 167), (167, 12.5), (12.5, -12.5), (-12.5, -167), (-167, -192), (-192, -X1)): dim(ax, b, a, Y1 + 16, vert=True, fs=6.5)
    for s in (-1, 1): dim(ax, 0, s * Q.RX, Y1 + 32, "tâm ray 89,75", vert=True, fs=6.5)
    def note(t, xy, xt, ha="center"): ax.annotate(t, xy, xt, fontsize=7.5, ha=ha, va="center", zorder=30, arrowprops=dict(arrowstyle="-|>", lw=.7, color="#111"), bbox=dict(fc="white", ec="#888", lw=.5, pad=1.6))
    note("Cơ cấu máy\nbắt 6 vít gỗ 4×16", (-82, -(-158)), (-150, 170)); note("Công tắc hành trình B1\ntì vào cam trên đĩa", (-27, 0), (-190, -150)); note("Khay chứa cốc", (-230, 24), (-235, 90))
    note("Máng cốc vào (ở trên cao,\nmáng dây giữa chui bên dưới)", (212, 25), (190, 46)); note("Hộp 2 nút S1, S2", (20, -176), (-70, -180))
    note("Máng nhựa 25 × 45", (190, 180), (190, 150)); note("Ray DIN 35 mm", (325, Q.RX), (300, 150))
    ax.annotate("", (462, -189), (Y1 + 70, -189), arrowprops=dict(arrowstyle="-|>", lw=2.2, color="#d6339a"), zorder=30); ax.text(Y1 + 72, -182, "220 V", color="#d6339a", fontsize=12, weight="bold", ha="right")
    bg.text(14, 55, "SƠ ĐỒ BỐ TRÍ TẤM ĐẾ, MÁY VÀ BẢNG ĐIỆN", fontsize=14, weight="bold"); bg.text(14, 49.5, "Nhìn từ trên xuống, người vận hành đứng ở cạnh dưới. Đơn vị mm. Tỉ lệ in A3 ≈ 1 : 2,25", fontsize=8, color="#444")
    L = [("#f6ead6", "#d32f2f", "Tấm đế gỗ ép 760 × 400 × 15"), ("#c9efc9", "#2e9e3f", "Máng đi dây nhựa 25 × 45"), ("#f7cfd0", "#d98a8d", "Ray DIN 35 × 7,5"), ("#a8e3e6", "#12949b", "PLC S7-1200"), ("#b9cdfa", "#2f62d9", "Module loadcell"), ("#ffe873", "#c79a00", "Driver TB6600"), ("#ffc98a", "#e07b00", "Nguồn 24 V – 3 A"), ("#f6a6a0", "#d32f2f", "Aptomat 2P"), ("#5b6672", "#222", "Hộp 2 nút nhấn")]
    for i, (a, b, t) in enumerate(L):
        x, y = 14 + 62 * (i // 3), 42 - 6 * (i % 3); bg.add_patch(Rectangle((x, y - 1.6), 7, 4, fc=a, ec=b)); bg.text(x + 9, y + .3, t, fontsize=7.6, va="center")
    bg.text(206, 45, "Cách đi dây", fontsize=9, weight="bold")
    for i, t in enumerate(("Dây 220 V: vào máng dọc bên phải, lên aptomat, sang nguồn. Không đi chung với dây loadcell và cảm biến.",
                           "Dây tín hiệu, loadcell và nút nhấn: máng trên và máng giữa, ra máy qua khe 24 mm. Dây động cơ: máng dưới.",
                           "Đoạn ray bên trái module loadcell dành cho cầu đấu X1 và mạch A3. Đấu dây: xem so_do_dau_day.pdf.",
                           "Đuôi động cơ trục vít nhô ra sau tấm đế 37 mm ở độ cao 145 mm: để máy cách tường ít nhất 60 mm.")): bg.text(206, 39.5 - 5 * i, "•  " + t, fontsize=7.4, va="center")
    bg.text(W - 12, 11, "Tờ 1 / 2", fontsize=8, ha="right"); f.savefig(os.path.join(H, "so_do_1_bo_tri.png"), dpi=170); pdf.savefig(f); plt.close(f)

    # ---------------------------------------------------------------- TO 2
    f, bg = new(); bg.text(14, 280, "CHI TIẾT VÀ BẢNG VẬT TƯ", fontsize=14, weight="bold")
    # cong tac hanh trinh
    bg.text(14, 271, "A. Công tắc hành trình và cam trên đĩa (nhìn từ trên, tỉ lệ 1 : 1)", fontsize=9, weight="bold")
    ax = axmm(f, 14, 170, 128, 98, (-104, 24), (-62, 36))
    draw(ax, sil(A["05_dia_quay"]), fc="#fafafa", ec="#888", lw=.6)
    draw(ax, sil(A["06_thanh_gat"]), fc="#f3b7ae", ec="#b2554a", lw=.6, alpha=.6)
    cam = [(y, -x) for x, y in P.cam(CAM_HI, CAM_LO)]; ax.add_patch(MP(cam, fc="#ffe9b0", ec="#c07b00", lw=1.2, zorder=2)); ax.add_patch(Circle((0, 0), 2.6, fc="w", ec="#555", zorder=3))
    br, sw = sil(A["20_gia_cong_tac_hanh_trinh"]), A["S_cong_tac_hanh_trinh"]
    draw(ax, sil(sw), fc="#333", ec="#000", lw=.5, zorder=3); draw(ax, br, fc="#9ed9b688", ec="#1e9e55", lw=1.3, zorder=4)
    for q in sw.solids():
        if abs(q.volume - 57) < 3: draw(ax, sil(q), fc="#e53935", ec="#7f1d1d", lw=.6, zorder=5)
    an = lambda t, xy, xt: ax.annotate(t, xy, xt, fontsize=7, va="center", zorder=9, arrowprops=dict(arrowstyle="-|>", lw=.6), bbox=dict(fc="w", ec="#999", lw=.4, pad=1.3))
    an("Cam 4 đỉnh liền moay-ơ đĩa\nđỉnh R17, chân R13,5", (8, 13), (-14, 30)); an("Con lăn đang bị nhấn\n(đĩa đứng ở trạm)", (-18, -8), (-14, -32)); an("Giá 20, bắt trên\nthanh gạt 06", (-62, -34), (-34, -54)); an("Thanh gạt 06", (-72, 2), (-100, 22)); an("Công tắc KW12-3", (-31, 3), (-66, 30))
    bg.text(14, 163, "Một vòng đĩa công tắc bị nhấn 4 lần, mỗi trạm một lần. Tiếp điểm đóng trong khoảng ±12° quanh tư thế dừng (trên mô hình).\nChỉnh: nới 2 vít M3 để xoay giá ±5° quanh tâm đĩa; nới 2 vít M2 để đẩy công tắc vào/ra ±1,5 mm.", fontsize=7.2, va="top", linespacing=1.4)
    # hop nut
    bg.text(152, 271, "B. Hộp 2 nút R16-503 (tỉ lệ 1 : 1)", fontsize=9, weight="bold")
    ax = axmm(f, 152, 170, 60, 98, (130, 190), (-18, 80)); hx = [(Q.HX0, 0), (Q.HX1, 0), (Q.HX1, Q.HZ1), (Q.HX0, Q.HZ0)]
    ax.add_patch(MP(hx, fc="#e8ebee", ec="#222", lw=1.2)); B = Q.buttons()["D_nut_CHAY"][0]; draw(ax, sil(B, 0, 2, 1), fc="#9be3b5", ec="#1c7a3d", lw=.8)
    ax.plot([130, 190], [0, 0], color="#a8763e", lw=2); dim(ax, Q.HX0, Q.HX1, -12, "48"); dim(ax, 0, Q.HZ0, 134.5, "56", vert=True); dim(ax, 0, Q.HZ1, 189.5, "34", vert=True)
    ax.text(160, 70, f"Mặt nghiêng {Q.TILT:.0f}°", fontsize=7, ha="center"); ax.text(160, 8, "lòng rỗng", fontsize=6.5, ha="center", color="#555")
    ax = axmm(f, 214, 170, 110, 98, (-2, 108), (-206, -108))
    for y0, y1 in ((2, 14), (94, 106)): ax.add_patch(Rectangle((y0, -172), y1 - y0, 24, fc="#e8ebee", ec="#222")); ax.add_patch(Circle(((y0 + y1) / 2 + (-.5 if y0 < 50 else .5), -160), 2.25, fc="w", ec="#222"))
    ax.add_patch(Rectangle((Q.HY0, -Q.HX1), 80, 48, fc="#e8ebee", ec="#222", lw=1.2))
    for y, t, c in zip(Q.BTN_Y, ("CHẠY", "DỪNG"), ("#9be3b5", "#f6a6a0")): ax.add_patch(Circle((y, -154), 9, fc=c, ec="#222")); ax.add_patch(Circle((y, -154), 8.1, fc="none", ec="#222", ls=":", lw=.8)); ax.text(y, -173, t, fontsize=8, weight="bold", ha="center", va="center")
    dim(ax, 36, 72, -128, "36"); dim(ax, 14, 94, -120, "80"); dim(ax, 2, 106, -112, "104") ; dim(ax, 7.5, 100.5, -196, "93 (2 vít gỗ 4×12)"); ax.text(54, -188, "lỗ bắt nút Ø16,2", fontsize=6.8, ha="center", va="center", color="#333")
    # bang khoan
    bg.text(330, 271, "C. Lỗ trên tấm đế", fontsize=9, weight="bold"); bg.text(330, 266.5, "Đo từ góc trên bên trái: → sang phải, ↓ xuống dưới", fontsize=6.8, color="#444")
    sc = lambda x, y: (f"{y - Y0:g}".replace(".", ","), f"{x - X0:g}".replace(".", ","))
    rows = [("Máy, vít gỗ 4×16", *sc(x, y)) for x, y in P.PLATE_SCREWS] + [("Hốc Ø10 sâu 1,5", *sc(x, y)) for x, y in P.LEGS] + [("Hộp nút, vít 4×12", *sc(160, y)) for y in (7.5, 100.5)]
    table(bg, 330, 264, [("Lỗ", 40), ("→", 18), ("↓", 18)], rows, rh=4.9)
    bg.text(330, 194, "Mồi vít gỗ Ø2,5 sâu 10. Hốc Ø10 là chỗ cho 4 đầu vít\nchân máy lồi 0,6 mm dưới đế. Ray và máng bắt vít gỗ\n3×12, cách nhau khoảng 100 mm, theo lỗ có sẵn.", fontsize=7, va="top", linespacing=1.4)
    # vat tu
    bg.text(14, 148, "D. Vật tư", fontsize=9, weight="bold")
    R1 = [("—", "Tấm đế gỗ ép 760 × 400 × 15", "1", "Dán 4–6 nút cao su dưới đáy"), ("—", "Máng nhựa có rãnh 25 × 45, kèm nắp", "1,3 m", "Cắt: 384 + 320 + 320 + 276"), ("—", "Ray DIN 35 × 7,5", "0,64 m", "Cắt 2 đoạn 316"),
          ("A1", "PLC S7-1200 loại DC/DC/DC", "1", "Vẽ theo CPU 1214C rộng 110; CPU 1212C (90) cũng vừa"), ("A2", "Module loadcell tự thiết kế", "1", "Chừa 60 × 90, cao 60"), ("X1, A3", "Cầu đấu 13 chân; mạch 5 V + chuyển mức", "1 + 1", "Chiếm 86 và 35 mm ray; chi tiết ở so_do_dau_day.pdf"),
          ("U1, U2", "Driver TB6600", "2", "Dựng đứng, cầu đấu quay lên; kẹp ray in 3D số 23"),
          ("G1", "Nguồn tổ ong S-75-24, 24 V – 3 A", "1", "2 kẹp ray in 3D số 24, vít M3×6"), ("Q1", "Aptomat 2P DZ47-63", "1", "Nên đổi C32 thành C6 hoặc C10, cùng kích thước"), ("S1, S2", "Nút R16-503BD (nhấn nhả, có đèn)", "2", "Đèn 3 V: nối tiếp điện trở 2,2 kΩ – 0,5 W khi dùng 24 V"),
          ("B1", "Công tắc hành trình KW12-3 có bánh xe", "1", "Vít M2×12 + đai ốc, 2 bộ"), ("B2", "Cảm biến E18-D80NK báo cốc (giữ nguyên)", "1", "Cần 5 V và chuyển mức sang 24 V"), ("—", "Vít gỗ 4×16 / 4×12 / 3×12", "6 / 2 / 20", "Máy / hộp nút / ray và máng")]
    table(bg, 14, 145, [("Mã", 14), ("Tên", 66), ("SL", 17), ("Ghi chú", 88)], R1, rh=5.6)
    bg.text(208, 148, "E. Nối PLC (đầy đủ ở so_do_dau_day.pdf)", fontsize=9, weight="bold")
    R2 = [("I0.0", "S1 nút CHẠY", "24 V"), ("I0.1", "S2 nút DỪNG", "24 V, dùng tiếp điểm hở"), ("I0.2", "B1 công tắc hành trình đĩa", "24 V vào chân COM, chân NO về PLC"), ("I0.3", "B2 cảm biến cốc", "Qua mạch chuyển mức 5 → 24 V"),
          ("Q0.0 / Q0.1", "U1: xung / chiều, động cơ đĩa", "Nối tiếp 2,2 kΩ mỗi đường"), ("Q0.2 / Q0.3", "U2: xung / chiều, động cơ trục vít", "Nối tiếp 2,2 kΩ mỗi đường"), ("Q0.4 / Q0.5", "Đèn nút CHẠY / DỪNG", "Nối tiếp 2,2 kΩ – 0,5 W"), ("RS485 hoặc AI", "A2 module loadcell", "Tùy thiết kế của bạn")]
    table(bg, 208, 145, [("Ngõ", 24), ("Thiết bị", 58), ("Ghi chú", 68)], R2, rh=5.6)
    bg.text(208, 90, "F. Cần chú ý", fontsize=9, weight="bold")
    for i, t in enumerate(("Nguồn 3 A đủ dùng nếu đĩa và trục vít không quay cùng lúc và mỗi TB6600 đặt không quá 1,5 A.",
                           "Nút DỪNG chỉ báo cho PLC, không cắt điện. Muốn cắt khẩn cấp phải gạt aptomat.",
                           "Aptomat này không chống rò điện. Nguồn tổ ong có cầu đấu 220 V hở: phải có nắp che và nối đất vỏ.",
                           "Nếu module loadcell của bạn có sẵn ngõ 5 V và 1 kênh chuyển mức thì không cần thêm mạch cho B2.",
                           "Thứ tự chân KW12-3 và lỗ đáy nguồn khác nhau giữa các hãng: đo con thật trước khi hàn, khoan.")): bg.text(208, 84 - 6 * i, "•  " + t, fontsize=7.4, va="center")
    bg.text(14, 14, "Mô hình 3D linh kiện: GrabCAD (Liam, Claus Dieners, Juan Pablo Garcia Moreno, Matheus Frasson, Mehmet Cılız, joel bennett)", fontsize=6.8, color="#555")
    bg.text(W - 12, 11, "Tờ 2 / 2", fontsize=8, ha="right"); f.savefig(os.path.join(H, "so_do_2_chi_tiet.png"), dpi=170); pdf.savefig(f); plt.close(f)
