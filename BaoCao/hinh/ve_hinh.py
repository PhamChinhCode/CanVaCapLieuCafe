"""Ve cac so do khoi, luu do va bo cuc WinCC cua bao cao (don vi cm, ti le 1:1). Chay: python ve_hinh.py  (can matplotlib)"""
import os, sys, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon, Circle
HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.family": "Times New Roman", "mathtext.fontset": "stix", "pdf.fonttype": 42}); FS = 11

class H:
    def __init__(s, w, h):
        s.w, s.h = w, h; s.f = plt.figure(figsize=(w / 2.54, h / 2.54)); s.a = s.f.add_axes([0, 0, 1, 1]); s.a.set(xlim=(0, w), ylim=(0, h)); s.a.axis("off")
    def chu(s, x, y, t, **k): k = {**dict(ha="center", va="center", fontsize=FS, linespacing=1.3), **k}; return s.a.text(x, y, t, **k)
    def hop(s, x, y, w, h, t="", lw=.9, fc="white", tron=False, **k):
        p = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle=f"round,pad=0,rounding_size={h/2 if tron is True else tron}", lw=lw, ec="k", fc=fc) if tron else Rectangle((x - w/2, y - h/2), w, h, lw=lw, ec="k", fc=fc)
        s.a.add_patch(p); s.chu(x, y, t, **k) if t else None
    def thoi(s, x, y, w, h, t): s.a.add_patch(Polygon([(x - w/2, y), (x, y + h/2), (x + w/2, y), (x, y - h/2)], lw=.9, ec="k", fc="white")); s.chu(x, y, t)
    def day(s, *p, mui=True, hai=False, lw=.9, ls="-"):
        X, Y = zip(*p); s.a.plot(X, Y, color="k", lw=lw, ls=ls, solid_joinstyle="miter", solid_capstyle="butt")
        for a, b in ([(p[-2], p[-1])] if mui else []) + ([(p[1], p[0])] if hai else []):
            d = math.dist(a, b); s.a.annotate("", xy=b, xytext=(b[0] - (b[0]-a[0])/d*.3, b[1] - (b[1]-a[1])/d*.3), arrowprops=dict(arrowstyle="-|>,head_width=0.16,head_length=0.36", lw=.6, color="k", shrinkA=0, shrinkB=0))
    def net(s, p, **k): s.a.plot(*zip(*p), color="k", **{**dict(lw=1.2), **k})
    def luu(s, ten): s.f.savefig(os.path.join(HERE, ten + ".pdf")); (s.f.savefig(os.path.join(sys.argv[1], "h_" + ten + ".png"), dpi=75) if len(sys.argv) > 1 else None); plt.close(s.f)

# 1. day chuyen
g = H(15.4, 1.7); x = [1.3, 4.2, 7.1, 10.6, 14.1]
for i, (t, w) in enumerate(zip(["Rang", "Làm nguội", "Xay", "Cấp liệu,\ncân định lượng", "Đóng gói"], [2.2, 2.2, 2.2, 3.2, 2.2])):
    g.hop(x[i], .85, w, 1.2, t, lw=1.8 if i == 3 else .9, fc="#e6e6e6" if i == 3 else "white", weight="bold" if i == 3 else "normal")
for a, b in ((2.4, 3.1), (5.3, 6), (8.2, 9), (12.2, 13)): g.day((a, .85), (b, .85))
g.luu("day_chuyen")

# 2. hai cach can
g = H(15.4, 6.8)
for k, ox in enumerate((2.9, 10.9)):
    P = lambda *q: [(ox + a, b + .9) for a, b in q]
    g.net(P((-.9, 5), (-.3, 4.1), (-.3, 3.9), (-1, 3.9), (-1, 3.2), (.75, 3.2))); g.net(P((.9, 5), (.3, 4.1), (.3, 3.9), (1.6, 3.9), (1.6, 3.2), (1.2, 3.2)))
    for i in range(6): g.net(P((-.85 + i*.4, 3.28), (-.62 + i*.4, 3.82)), lw=.8)
    g.chu(ox + 2.1, 5.35, "Phễu, trục vít", ha="left"); g.day(*P((2.0, 4.3), (1.2, 3.95)), lw=.6)
    g.net(P((-2.1, .7), (2.6, .7))); [g.net(P((-2 + i*.3, .7), (-2.15 + i*.3, .5)), lw=.6) for i in range(16)]
    if k == 0:
        g.day(*P((.97, 3.1), (.97, 1.6)), ls="--"); g.net(P((.5, 2.3), (.6, 1.1), (1.35, 1.1), (1.45, 2.3))); g.hop(ox + .95, 1.78, 2.1, .4, "Loadcell", fc="#d9d9d9", fontsize=10)
        g.net(P((-1, 3.55), (-1.6, 3.55), (-1.6, .7))); g.chu(ox + 1.65, 2.75, "Cốc", ha="left")
        g.chu(ox + .3, .65, "a) Cân trên cốc: khối lượng\nđo được tăng khi rót")
    else:
        g.day(*P((.97, 3.1), (.97, 1.1)), ls="--"); g.net(P((.5, 1.9), (.6, .75), (1.35, .75), (1.45, 1.9))); g.hop(ox - .9, 3.9, 2, .4, "Loadcell", fc="#d9d9d9", fontsize=10)
        g.net(P((-1.85, 2.8), (-1.85, .7))); g.net(P((-1.55, 2.8), (-1.55, .7))); g.chu(ox + 1.65, 2.35, "Cốc", ha="left")
        g.chu(ox + .3, .65, "b) Cân cả bộ cấp liệu: khối\nlượng đo được giảm khi rót")
g.luu("hai_cach_can")

# 3. cau Wheatstone
g = H(10, 6); cx, cy, r = 5, 3, 1.9; T, R, B, L = (cx, cy + r), (cx + r, cy), (cx, cy - r), (cx - r, cy)
for a, b, t, dx, dy in ((L, T, r"$R-\Delta R$", -1.05, .45), (T, R, r"$R+\Delta R$", 1.05, .45), (L, B, r"$R+\Delta R$", -1.05, -.45), (B, R, r"$R-\Delta R$", 1.05, -.45)):
    g.net([a, b], lw=.9); m = ((a[0]+b[0])/2, (a[1]+b[1])/2); an = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
    q = Rectangle((m[0] - .45, m[1] - .16), .9, .32, lw=.9, ec="k", fc="white", zorder=3, angle=an, rotation_point="center"); g.a.add_patch(q); g.chu(m[0] + dx, m[1] + dy, t)
for p, e, t, ha in ((T, (cx, cy + 2.4), "$E+$", 0), (B, (cx, cy - 2.4), "$E-$", 0), (R, (cx + 3.6, cy), "$S+$", 1), (L, (cx - 3.6, cy), "$S-$", 1)):
    g.net([p, e], lw=.9); g.a.add_patch(Circle(p, .06, color="k", zorder=4)); g.chu(e[0] + (.4 if e[0] > cx + 1 else -.4 if ha else 0), e[1] + (0 if ha else .25 if e[1] > cy else -.25), t)
g.luu("cau_wheatstone")

# 4. quy trinh
g = H(15.4, 3.8); X = (2.5, 7.7, 12.9); t = ["1. Cốc rỗng trượt\ntừ máng vào đĩa", "2. Đĩa quay 90°\ntới trạm rót", "3. Kiểm tra có cốc", "4. Rót nhanh,\nrót chậm theo cân", "5. Chờ ổn định,\nghi khối lượng", "6. Đĩa quay 90°,\ncốc ra khay"]
for i in range(6): g.hop(X[i] if i < 3 else X[5 - i], 3 if i < 3 else .8, 4, 1.25, t[i])
for a, b in (((4.5, 3), (5.7, 3)), ((9.7, 3), (10.9, 3)), ((12.9, 2.375), (12.9, 1.425)), ((10.9, .8), (9.7, .8)), ((5.7, .8), (4.5, .8))): g.day(a, b)
g.day((2.5, 1.425), (2.5, 2.375), ls="--"); g.luu("quy_trinh")

# 5. so do khoi
g = H(15.4, 10.6); cx, cy = 7.7, 5.3
g.hop(cx, cy, 3.4, 5.6, "PLC S7-1200\nCPU 1214C\nDC/DC/DC", lw=1.8); g.chu(cx, cy + 2, "KHỐI ĐIỀU KHIỂN", weight="bold", fontsize=10)
g.hop(cx, 9.9, 3.8, 1.2, "Giao diện WinCC\n(máy tính)"); g.day((cx, 8.1), (cx, 9.3), hai=True); g.chu(cx + .2, 8.7, "PROFINET", ha="left", fontsize=10)
g.hop(cx, .7, 3.8, 1.2, "Nguồn\n220 V AC → 24 V DC"); g.day((cx, 1.3), (cx, 2.5), lw=1.6)
for y, t in ((7.4, "Loadcell, module\ncân 0–10 V"), (6, "Công tắc hành trình\n(vị trí đĩa)"), (4.6, "Cảm biến cốc,\nmạch chuyển mức"), (3.2, "Nút CHẠY, DỪNG")): g.hop(2.65, y, 3.6, 1.1, t); g.day((4.45, y), (6, y))
for y, t in ((7.1, "Driver TB6600,\nđộng cơ đĩa quay"), (5.3, "Driver TB6600,\nđộng cơ trục vít"), (3.5, "Đèn báo\ntrên nút")): g.hop(12.75, y, 3.6, 1.1, t); g.day((9.4, y), (10.95, y))
g.day((9.6, .7), (15.05, .7), (15.05, 7.1), (14.55, 7.1), lw=1.6); g.day((15.05, 5.3), (14.55, 5.3), lw=1.6)
g.day((5.8, .7), (.35, .7), (.35, 7.4), (.85, 7.4), lw=1.6); g.day((.35, 4.6), (.85, 4.6), lw=1.6); g.chu(11.2, .95, "24 V DC", fontsize=10); g.luu("so_do_khoi")

# 6. luu do chinh
g = H(15.4, 19.4); x = 5.2; Y = dict(s=18.9, a=17.2, b=15.4, c=13.5, d=11.7, e=9.9, f=7.9, g=6, h=4.4, i=2.7)
g.hop(x, Y["s"], 3, .8, "Bắt đầu", tron=True)
for k, t in (("a", "Nhấn CHẠY?"), ("c", "Khay còn chỗ?"), ("e", "Đĩa đúng trạm?"), ("f", "Có cốc?")): g.thoi(x, Y[k], 4.2, 1.5, t)
for k, t in (("b", "Tìm gốc đĩa theo B1"), ("d", "Quay đĩa 90°"), ("g", "Chờ 0,5 s, lưu $W_0$"), ("h", "Rót bột theo cân"), ("i", "Chờ 0,8 s, ghi $W_0-W$,\ntăng số cốc")): g.hop(x, Y[k], 4.6, 1.1 if k == "i" else .9, t)
v = lambda k: .4 if k == "s" else .75 if k in "acef" else .55 if k == "i" else .45
ks = "sabcdefghi"
for a, b in zip(ks, ks[1:]): g.day((x, Y[a] - v(a)), (x, Y[b] + v(b)))
for k, t in (("a", "Có"), ("c", "Có"), ("e", "Đúng"), ("f", "Có")): g.chu(x + .15, Y[k] - 1, t, ha="left")
g.day((x + 2.1, Y["a"]), (x + 3.4, Y["a"]), (x + 3.4, 18.2), (x, 18.2)); g.chu(x + 2.7, Y["a"] + .25, "Không")
g.hop(12.2, Y["c"], 4.6, 1.1, "Báo khay đầy, chờ người\nvận hành xác nhận"); g.day((x + 2.1, Y["c"]), (9.9, Y["c"])); g.chu(8.5, Y["c"] + .25, "Không"); g.day((12.2, Y["c"] + .55), (12.2, 14.45), (x, 14.45))
g.hop(12.2, Y["e"], 4.6, 1.1, "Báo lỗi trượt bước,\ndừng hai trục"); g.day((x + 2.1, Y["e"]), (9.9, Y["e"])); g.chu(8.5, Y["e"] + .25, "Sai")
g.thoi(11.6, Y["f"], 5.2, 1.9, "4 trạm liền\nkhông có cốc?"); g.day((x + 2.1, Y["f"]), (9, Y["f"])); g.chu(8.1, Y["f"] + .25, "Không")
g.hop(11.6, 5.8, 4, .9, "Báo hết cốc, dừng"); g.day((11.6, Y["f"] - .95), (11.6, 6.25)); g.chu(11.75, 6.65, "Có", ha="left")
g.day((14.2, Y["f"]), (15, Y["f"]), (15, 14.75), (x, 14.75)); g.chu(14.85, Y["f"] + .5, "Không", ha="right")
g.day((x, Y["i"] - .55), (x, 1.5), (1.4, 1.5), (1.4, 14.6), (x, 14.6)); g.chu(3.3, 1.75, "Cốc tiếp theo"); g.a.set_ylim(1.1, 19.4); g.f.set_size_inches(15.4/2.54, 18.3/2.54); g.luu("luu_do_chinh")

# 7. luu do rot
g = H(15.4, 11.6); x = 6.2
g.hop(x, 11.1, 3.2, .8, "Bắt đầu rót", tron=True); g.hop(x, 9.6, 5, 1.2, "Tính lượng còn thiếu\n$r=m_{đ}-(W_0-W)$".replace("m_{đ}", "m_{\\mathrm{đ}}")); g.thoi(x, 7.9, 3.8, 1.4, r"$r\leq b$ ?"); g.hop(12.6, 7.9, 3.2, .8, "Dừng vít", tron=True)
g.thoi(x, 5.9, 3.8, 1.4, r"$r\leq 3$ g ?"); g.hop(x, 4.1, 4.4, 1.1, "Vít quay chậm\n18 vòng/phút"); g.hop(12.6, 5.9, 3.6, 1.1, "Vít quay nhanh\n60 vòng/phút"); g.thoi(x, 2.1, 3.8, 1.4, "Kẹt?"); g.hop(12.6, 2.1, 3.8, 1.1, "Lùi 0,5 vòng,\ntiến bù 0,5 vòng")
for a, b in ((10.7, 10.2), (9, 8.6), (7.2, 6.6), (5.2, 4.65), (3.55, 2.8)): g.day((x, a), (x, b))
g.chu(x + .15, 6.95, "Không", ha="left"); g.chu(x + .15, 4.97, "Đúng", ha="left")
g.day((x + 1.9, 7.9), (11, 7.9)); g.chu(9.4, 8.15, "Đúng"); g.day((x + 1.9, 5.9), (10.8, 5.9)); g.chu(9.4, 6.15, "Không"); g.day((12.6, 5.35), (12.6, 3.2), (x, 3.2)); g.day((x + 1.9, 2.1), (10.7, 2.1)); g.chu(9.4, 2.35, "Có")
g.day((x - 1.9, 2.1), (2.4, 2.1), (2.4, 9.6), (x - 2.5, 9.6)); g.chu(3.3, 2.35, "Không"); g.day((12.6, 1.55), (12.6, .7), (2.4, .7), (2.4, 2.1), mui=False); g.luu("luu_do_rot")

# 8. cau truc chuong trinh
g = H(15.4, 5.4); g.hop(2, 3.9, 3.4, 1.2, "OB1\n(chu kỳ quét)"); g.hop(2, .9, 3.4, 1.2, "OB30\n(ngắt 20 ms)"); g.hop(7.7, 4.6, 4, 1.2, "FB_ChuTrinh\ntrình tự, báo lỗi"); g.hop(7.7, 2.75, 4, 1.2, "FB_Truc\nlệnh chuyển động"); g.hop(7.7, .9, 4, 1.2, "FB_Can\nlọc, đổi ra gam"); g.hop(13.4, 2.75, 3.4, 1.4, "DB_HMI\nbiến của WinCC")
g.day((3.7, 3.9), (4.7, 3.9), (4.7, 4.6), (5.7, 4.6)); g.day((4.7, 3.9), (4.7, 2.75), (5.7, 2.75)); g.day((3.7, .9), (5.7, .9)); g.day((7.7, 4), (7.7, 3.35), hai=True)
g.day((9.7, 4.6), (13.4, 4.6), (13.4, 3.45), hai=True); g.day((9.7, .9), (13.4, .9), (13.4, 2.05), hai=True); g.luu("cau_truc_ct")

# 9, 10. bo cuc WinCC
def nut(g, x, y, w, t, fc="#e8e8e8"): g.hop(x, y, w, .8, t, fc=fc, tron=.12)
g = H(15.4, 8.6); g.hop(7.7, 4.3, 15.1, 8.3, lw=1.4); g.hop(7.7, 8.05, 15.1, .8, "HỆ THỐNG CẤP LIỆU VÀ CÂN ĐỊNH LƯỢNG CÀ PHÊ", fc="#e8e8e8", weight="bold")
for y, t, v in ((7, "Mức đặt", "10,0 g"), (5.9, "Đang rót", "##,# g"), (4.8, "Cốc vừa xong", "##,# g"), (3.7, "Bột còn lại", "### g"), (2.6, "Số cốc", "###")): g.chu(.5, y, t, ha="left"); g.hop(4.4, y, 2.4, .75, v)
g.hop(9, 4.8, 5.4, 5.2); g.a.add_patch(Circle((9.5, 4.4), 1.5, fc="white", ec="k", lw=.9))
for i in range(4): an = i*math.pi/2; g.a.add_patch(Circle((9.5 + math.cos(an), 4.4 + math.sin(an)), .36, fc="#d9d9d9", ec="k", lw=.8))
g.net([(7.4, 7), (7.8, 6.2), (8.5, 6.2), (8.9, 7), (7.4, 7)], lw=.9); g.chu(9.1, 6.65, "Phễu", ha="left"); g.day((8.15, 6.2), (8.15, 4.4), (8.12, 4.4), mui=False, ls="--"); g.chu(9, 2.5, "Hình động: đĩa, cốc, trục vít", fontsize=10)
for y, t in ((7, "CHẠY"), (6, "DỪNG"), (5, "Đã lấy khay"), (4, "Xóa lỗi")): nut(g, 13.5, y, 2.8, t)
g.hop(13.5, 2.9, 2.8, .7, "Bước: ##"); g.hop(7.7, 1.75, 15.1, .6); g.chu(.5, 1.75, "Thông báo:", ha="left")
for x, t in ((2.2, "Chính"), (5.4, "Cài đặt"), (8.6, "Lịch sử")): nut(g, x, .8, 2.8, t)
g.luu("wincc_chinh")
g = H(15.4, 6.8); g.hop(7.7, 3.4, 15.1, 6.5, lw=1.4); g.hop(7.7, 6.25, 15.1, .8, "CÀI ĐẶT", fc="#e8e8e8", weight="bold")
for x, w, t in ((2.95, 5.3, "Thông số rót"), (8.1, 4.6, "Hiệu chuẩn cân"), (12.85, 4.5, "Thủ công")): g.hop(x, 3, w, 5.4); g.chu(x, 5.3, t, weight="bold")
for y, t, v in ((4.4, "Mức đặt (g)", "10,0"), (3.4, "Ngưỡng rót chậm (g)", "3,0"), (2.4, "Lượng bù (g)", "0,9"), (1.4, "Bột tối thiểu (g)", "25")): g.chu(.5, y, t, ha="left"); g.hop(4.75, y, 1.4, .7, v)
g.chu(6, 4.4, "Đang đọc", ha="left"); g.hop(9.4, 4.4, 1.6, .7, "###,#"); nut(g, 8.1, 3.4, 3.6, "Lấy không"); g.chu(6, 2.4, "Quả cân (g)", ha="left"); g.hop(9.4, 2.4, 1.6, .7, "100,0"); nut(g, 8.1, 1.4, 3.6, "Hiệu chuẩn")
for y, t in ((4.4, "Bật thủ công"), (3.4, "Đĩa quay 90°"), (2.4, "Vít quay tới"), (1.4, "Vít quay lùi")): nut(g, 12.85, y, 3.6, t)
g.luu("wincc_cai_dat")
