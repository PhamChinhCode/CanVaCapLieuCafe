"""So do bo tri bang dien 2D, ban thu gon, dung ti le (mm). Chay: python BangDien/ve_bang_dien.py -> bang_dien.pdf va 2 anh PNG."""
import sys, os
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, "..", "src"))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
from matplotlib.collections import PolyCollection
from matplotlib.backends.backend_pdf import PdfPages
plt.rcParams["font.family"] = "Arial"

W, H, M, D, DH = 260, 400, 5, 25, 45                   # tam go; le; mang nhua rong x cao
TOP, RAIL = 25, 7.5                                    # mat go cach mat ban: go 15 + chan 10
Y0, XF = 156, 106                                      # mep trai tam go (Y may) va mep truoc (X may); u -> Y0 + u, v -> XF - v
RB, RA = (30, 195), (220, 370)                         # hang duoi: nguon, cau dau; hang tren: PLC, driver
U0, U1 = M + D, W - M
yb, ya = 112.6, 295
AC, DC, PL, DR, SG = "#f5b7b1", "#aed6f1", "#a9dfbf", "#f9e79f", "#d7bde2"
# ma, ten tren hinh, x0, rong, cao, tam y, sau, mau, co ray
DEV = [("X1", "13 cầu đấu\n2 tầng", 40, 67.6, 69.9, yb, 57.5, SG, 1), ("A4", "A4\nCÂN", 110, 35, 102.5, yb, 111, SG, 1), ("K1", "K1", 145.5, 15.8, 78.6, yb, 75.3, DC, 1),
       ("F1–F3", "F1\n–\nF3", 161.8, 18.6, 73, yb, 57, DC, 1), ("G1", "G1\nNGUỒN\n24 V\n5 A", 187, 40, 125.2, yb, 113.5, DC, 1), ("Q1", "Q1", 232, 18, 110, yb, 77.5, AC, 1),
       ("A1", "A1\nPLC S7-1200\nCPU 1212C\nDC/DC/DC\n+ CB 1241", 40, 90, 100, ya, 75, PL, 1), ("G2", "G2  24→5 V", 130.5, 17.5, 90, ya, 54.5, DC, 1), ("K2 K3", "K2  K3", 148.5, 12.4, 80, ya, 94, SG, 1),
       ("A2", "A2\nTB\n6600\nĐĨA", 173.5, 33, 96, ya, 57, DR, 0), ("A3", "A3\nTB\n6600\nVÍT", 221, 33, 96, ya, 57, DR, 0)]
STOP = [(32, yb, 7.5), (250.3, yb, 4.5), (32, ya, 7.5), (161.2, ya, 7.5)]                            # chan cuoi ray
RAILS = [(31, 254.8, yb), (31, 169.5, ya)]
DUCT = [(M, M, D, H - 2 * M)] + [(U0, y, U1 - U0, D) for y in (M, RB[1], RA[1])]

def check():
    e = []; B = [(d[0], d[2], d[2] + d[3], d[5] - d[4] / 2, d[5] + d[4] / 2, TOP + RAIL * d[8] + d[6]) for d in DEV]
    for i, a in enumerate(B):
        if a[1] < U0 or a[2] > U1: e.append((a[0], "cham mang/mep"))
        r = RB if a[3] < 200 else RA
        if a[3] < r[0] + 19 or a[4] > r[1] - 19: e.append((a[0], "qua sat mang ngang", a[3] - r[0], r[1] - a[4]))
        for b in B[i + 1:]:
            if min(a[2], b[2]) > max(a[1], b[1]) + 1e-6 and min(a[4], b[4]) > max(a[3], b[3]): e.append((a[0], b[0], "chong nhau"))
    for x, y, w in STOP:
        for b in B:
            if min(x + w, b[2]) > max(x, b[1]) + 1e-6 and b[3] < y < b[4]: e.append(("chan ray", x, b[0]))
    for n, u0, u1, v0, v1, z in B + [("mang nhua", q[0], q[0] + q[2], q[1], q[1] + q[3], TOP + DH) for q in DUCT] + [("tam go", 0, W, 0, H, TOP)]:
        y, x0, x1 = Y0 + u0, XF - v1, XF - v0; o = []
        if y < 252 and x0 < 36 and x1 > -36: o.append(("mang vao", round(89.6 + .4452 * (y - 110) - z, 1)))
        if y < 166 and x0 < 16 and x1 > -16: o.append(("gia do 09", round(16.6 + 1.565 * (y - 110) - z, 1)))
        for t, g in o:
            print(f"{n}: dinh cao {z}, cach {t} {g}")
            if g < 8: e.append((n, t, g))
    print("ho nguon duoi/tren", round(yb - 62.6 - RB[0], 1), round(RB[1] - yb - 62.6, 1), "| ho PLC", ya - 50 - RA[0], RA[1] - ya - 50); print("LOI:", e or "khong"); assert not e

def rect(a, x, y, w, h, fc, ec="#222", lw=.8, **k): a.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, **k))
def dim(a, p, q, t, off=0, v=False, fs=8):
    k = dict(arrowstyle="<->", lw=.7, shrinkA=0, shrinkB=0)
    if v: a.annotate("", (off, p), (off, q), arrowprops=k); a.text(off - 2, (p + q) / 2, t, rotation=90, ha="right", va="center", fontsize=fs)
    else: a.annotate("", (p, off), (q, off), arrowprops=k); a.text((p + q) / 2, off + 2, t, ha="center", va="bottom", fontsize=fs)
def panel(a, fs, ox=0, oy=0):
    rect(a, ox, oy, W, H, "#ecd9b8", lw=1.4)
    for X, Y, w, h in DUCT:
        rect(a, ox + X, oy + Y, w, h, "#d5d8dc")
        for k in range(1, int(max(w, h) // 8)):
            for s in (0, 1):
                if w > h: a.plot([ox + X + 8 * k] * 2, [oy + Y + s * (h - 5), oy + Y + s * (h - 5) + 5], c="#909497", lw=.35)
                else: a.plot([ox + X + s * (w - 5), ox + X + s * (w - 5) + 5], [oy + Y + 8 * k] * 2, c="#909497", lw=.35)
    for x0, x1, y in RAILS: rect(a, ox + x0, oy + y - 17.5, x1 - x0, 35, "#f4f6f7", "#7b7d7d")
    for x, y, w in STOP: rect(a, ox + x, oy + y - 22, w, 44, "#909497")
    for ma, t, X, w, h, y, dp, col, r in DEV:
        rect(a, ox + X, oy + y - h / 2, w, h, col, lw=1)
        n = {"X1": 13, "F1–F3": 3, "K2 K3": 2}.get(ma, 1)
        for k in range(1, n): a.plot([ox + X + w * k / n] * 2, [oy + y - h / 2, oy + y + h / 2], c="#555", lw=.4)
        if not r:
            for s in (-1, 1): a.add_patch(Circle((ox + X + w / 2, oy + y + s * 43.5), 2.2, fc="w", ec="#222", lw=.6))
        a.text(ox + X + w / 2, oy + y, t, ha="center", va="center", fontsize=fs if w > 30 else fs * .88, weight="bold", linespacing=1.25, rotation=90 if ma in ("G2", "K2 K3") else 0,
               bbox=dict(fc=col, ec="none", pad=.8) if n > 1 else None)
def style(t, fs):
    t.auto_set_font_size(False); t.set_fontsize(fs)
    for (r, k), q in t.get_celld().items():
        q.set_linewidth(.5); q.PAD = .03
        if r == 0: q.set_facecolor("#d5d8dc"); q.set_text_props(weight="bold")

def sheet1():
    f = plt.figure(figsize=(16.54, 11.69)); a = f.add_axes([.01, .03, .5, .93]); a.set_aspect("equal"); a.axis("off"); a.set_xlim(-60, 300); a.set_ylim(-38, 428)
    panel(a, 9.5); a.text((U0 + U1) / 2, 207.5, "máng nhựa đi dây 25 × 45, có nắp", ha="center", va="center", fontsize=8.5); a.text(73.8, yb + 38, "X1", ha="center", fontsize=9.5, weight="bold")
    for r, t, col in ((RB, "NGUỒN, CẦU ĐẤU, CÂN", "#922b21"), (RA, "PLC, DRIVER", "#1e8449")):
        a.plot([W + 6, W + 10, W + 10, W + 6], [r[0], r[0], r[1], r[1]], c=col, lw=1.5); a.text(W + 14, sum(r) / 2, t, rotation=90, ha="left", va="center", fontsize=10, color=col, weight="bold")
    dim(a, 0, W, "260", H + 8, fs=12); dim(a, 0, H, "400", -32, True, 12); dim(a, U0, U1, "225", -14)
    for p, q in ((M, U0), RB, (RB[1], RA[0]), RA, (RA[1], H - M)): dim(a, p, q, f"{q - p:g}", -10, True, 8)
    a.annotate("Điện 230 V vào Q1", (241, 2), (200, -30), fontsize=9, color="#922b21", arrowprops=dict(arrowstyle="->", color="#922b21", lw=1.4))
    f.text(.53, .945, "BẢNG ĐIỆN THU GỌN: 260 × 400 mm", fontsize=15, weight="bold"); f.text(.53, .925, "Nhìn từ trên xuống, người vận hành đứng ở cạnh dưới. Đơn vị mm, vẽ đúng tỉ lệ. Bản 2, để duyệt.", fontsize=9)
    R = [("Q1", "RCBO 1P+N C10, 30 mA, loại 1 module", "1", "18 × 110 × 77,5"), ("G1", "Nguồn 24 VDC 5 A, Mean Well NDR-120-24", "1", "40 × 125,2 × 113,5"), ("F1–F3", "Cầu đấu cầu chì 5 × 20: 3,15 A / 3,15 A / 2 A", "3", "6,2 mỗi cái *"),
         ("K1", "Relay 2 tiếp điểm 8 A, 24 VDC, Finder 48.52 (dừng khẩn)", "1", "15,8 × 78,6 × 75,3"), ("A4", "Bộ đọc loadcell RS485 Modbus, Seneca Z-SG", "1", "17,5 (chừa 35) × 102,5 × 111"), ("X1", "Cầu đấu 2 tầng 2,5 mm² (12 cái) và 1 cầu đấu PE", "13", "5,2 × 69,9"),
         ("A1", "PLC CPU 1212C DC/DC/DC + board CB 1241 RS485", "1", "90 × 100 × 75"), ("G2", "Bộ đổi 24 V → 5 V, Mean Well DDR-15G-5", "1", "17,5 × 90 × 54,5"), ("K2, K3", "Relay bán dẫn 5 V → 24 V, Phoenix PLC-OSC-5DC", "2", "6,2 × 80 × 94"),
         ("A2, A3", "Driver TB6600, gắn dựng cạnh, 2 vít mỗi cái", "2", "33 × 96 × 57 *"), ("", "Ray DIN 35 × 7,5: 224 + 138 mm", "0,4 m", ""), ("", "Máng nhựa 25 × 45 có nắp", "1,1 m", ""), ("S1", "Hộp 3 nút gắn rời: dừng khẩn, chạy, dừng", "1", "")]
    b = f.add_axes([.53, .525, .46, .385]); b.axis("off"); style(b.table([list(r) for r in R], colLabels=["Ký hiệu", "Thiết bị", "SL", "Rộng × cao × sâu"], colWidths=[.09, .56, .09, .26], cellLoc="left", bbox=[0, 0, 1, 1]), 8.6)
    f.text(.53, .5, "Đã bỏ hoặc thay so với bản 1", fontsize=11, weight="bold")
    C = [("Contactor 45 mm", "Relay 15,8 mm, vẫn giữ dừng khẩn"), ("Nguồn 10 A", "Nguồn 5 A, hẹp hơn 23 mm"), ("PLC 1214C", "1212C: dùng 5/8 ngõ vào, 5/6 ngõ ra"), ("RCBO 2 module", "RCBO 1 module"), ("41 cầu đấu thường, 4 cầu đấu 230 V", "13 cầu đấu, đa số 2 tầng; động cơ nối thẳng driver"),
         ("Đèn tháp, còi, nút reset, công tắc tự động/tay", "Bỏ, làm trên WinCC"), ("3 cầu chì, chỗ chừa module mở rộng", "Bỏ")]
    b = f.add_axes([.53, .315, .46, .175]); b.axis("off"); style(b.table([list(r) for r in C], colLabels=["Bản 1", "Bản 2"], colWidths=[.45, .55], cellLoc="left", bbox=[0, 0, 1, 1]), 8.6)
    f.text(.53, .29, "Ghi chú", fontsize=11, weight="bold")
    f.text(.53, .28, "1. Gỗ dày 12–15 mm; ván 1,5 mm không giữ được vít. Bản vẽ tính 15 mm, chân cao su 10 mm bắt vít từ mặt dưới.\n"
        "2. Tải 24 V ước tính: một động cơ chạy 2,0 A, động cơ kia giữ 1,0 A, phần còn lại 0,6 A: tổng 3,6 A / 5 A.\n    Chương trình không cho đĩa và trục vít chạy cùng lúc.\n"
        "3. Nguồn chỉ hở 20 mm phía trên. Hãng khuyên 40 mm nếu chạy đủ tải liên tục; ở đây không chạy đủ tải.\n"
        "4. Dừng khẩn cắt cuộn K1; K1 cắt 24 V của hai driver, tiếp điểm thứ hai báo về PLC.\n"
        "5. Ngõ vào: báo cốc, báo đĩa, chạy, dừng, K1. Ngõ ra: xung và chiều cho mỗi driver, ENA chung.\n"
        "6. Nối tiếp điện trở 2 kΩ ở PUL+, DIR+, ENA+ của TB6600, trừ khi driver ghi rõ chịu 24 V.\n"
        "7. Dây 230 V chỉ đi từ Q1 sang G1 ở góc dưới phải, không chung máng với cáp loadcell.\n"
        "8. Dấu *: phụ thuộc hãng. Đo hàng thật trước khi khoan.", fontsize=9, va="top", linespacing=1.55)
    return f

def machine():
    import build
    build.P.ir_sensor = lambda t: build.P.cx(-54, 0, 0, 0, 9)
    return [(*s.tessellate(.3, .3), col) for n, (s, col) in build.assembly().items() if n[0] != "V"]
def draw(a, MM, u, v, depth, sv=1):
    P, C, Z = [], [], []
    for V, F, col in MM:
        V = np.array([(p.X, p.Y, p.Z) for p in V]); q = V[np.array(F)]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); s = nn[:, depth] / (np.linalg.norm(nn, axis=1) + 1e-12)
        rgb = np.array(matplotlib.colors.to_rgb(col))
        for k in np.where(s > .01)[0]: P.append(q[k][:, [u, v]] * [1, sv]); C.append(.25 + .75 * rgb * (.55 + .45 * s[k])); Z.append(q[k][:, depth].mean())
    o = np.argsort(Z); C = [C[i] for i in o]; a.add_collection(PolyCollection([P[i] for i in o], facecolors=C, edgecolors=C, lw=.2))

def sheet2(MM):
    f = plt.figure(figsize=(16.54, 11.69)); f.text(.02, .955, "VỊ TRÍ BẢNG ĐIỆN THU GỌN CẠNH MÁY", fontsize=15, weight="bold"); f.text(.02, .935, "Đơn vị mm, vẽ đúng tỉ lệ. Mặt bằng cùng hướng với ảnh bạn gửi.", fontsize=9)
    a = f.add_axes([.02, .37, .96, .55]); a.set_aspect("equal"); a.axis("off"); a.set_xlim(-290, 790); a.set_ylim(-195, 325)                                    # ngang = Y may, dung = -X may
    rect(a, Y0, -XF, 620, 400, "none", "#b03a2e", 1.2, ls="--"); a.text(Y0 + 612, -XF + 392, "cỡ bảng bản 1 (400 × 620)", ha="right", va="top", fontsize=9, color="#b03a2e")
    panel(a, 7, Y0, -XF); draw(a, MM, 1, 0, 2, -1)
    dim(a, Y0, Y0 + W, "260", H - XF + 8, fs=11); dim(a, -XF, H - XF, "400", Y0 + W + 24, True, 11); dim(a, 104, Y0, "", -XF - 12); a.text(130, -XF - 30, "52", ha="center", fontsize=9)
    a.add_patch(FancyBboxPatch((245, -175), 150, 52, boxstyle="round,pad=0,rounding_size=6", fc="#f7dc6f", ec="#222"))
    for x, cc, r in ((275, "#c0392b", 18), (323, "#27ae60", 11), (362, "#e74c3c", 11)): a.add_patch(Circle((x, -149), r, fc=cc, ec="#222"))
    a.text(405, -149, "S1: dừng khẩn, chạy, dừng", fontsize=9, va="center"); a.text(-60, -160, "Phía người vận hành", fontsize=9, style="italic", ha="center")
    b = f.add_axes([.02, .03, .96, .33]); b.set_aspect("equal"); b.axis("off"); b.set_xlim(-290, 790); b.set_ylim(-20, 300)
    rect(b, Y0, 10, W, 15, "#ecd9b8")
    for x in (25, W - 45): rect(b, Y0 + x, 0, 20, 10, "#555")
    for d in sorted(DEV, key=lambda d: -d[5]): rect(b, Y0 + d[2], TOP + RAIL * d[8], d[3], d[6], d[7])
    rect(b, Y0 + M, TOP, D, DH, "#d5d8dc"); draw(b, MM, 1, 2, 0); b.plot([-290, 790], [0, 0], c="k", lw=1)
    b.text(-290, 270, "MẶT ĐỨNG\nnhìn từ phía người vận hành,\nkhông vẽ máng nhựa nằm ngang", fontsize=9.5, va="top")
    b.text(Y0 + 207, 152, "G1 cao 146", ha="center", fontsize=9); b.annotate("cầu đấu nằm dưới máng vào", (Y0 + 75, 60), (470, 60), fontsize=9, va="center", arrowprops=dict(arrowstyle="->", lw=.8))
    return f

if __name__ == "__main__":
    check(); MM = machine()
    with PdfPages(os.path.join(H_, "bang_dien.pdf")) as pdf:
        for i, f in enumerate((sheet1(), sheet2(MM)), 1): pdf.savefig(f); f.savefig(os.path.join(H_, f"bang_dien_{i}.png"), dpi=130); plt.close(f)
