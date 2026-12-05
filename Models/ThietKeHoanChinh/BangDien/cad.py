"""Cong cu ve ban ve AutoCAD: layer, khung A3, khung ten, ky hieu, kich thuoc, xuat DWG + PDF bang chinh AutoCAD.
Moi to nam trong Model (hinh that 1:1, khung phong theo ti le) va co mot Layout A3 nhin vao dung to do."""
import os, math, glob, shutil, subprocess, tempfile
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
import day_dien as E

LAYERS = {  # ten: (mau, net day 1/100 mm, kieu net)
    "KHUNG": (7, 50, "Continuous"), "KHUNG_MANH": (7, 18, "Continuous"), "NET_THAY": (7, 35, "Continuous"), "NET_MANH": (8, 18, "Continuous"), "NET_KHUAT": (2, 18, "KHUAT"),
    "NET_TRUC": (1, 18, "TRUC"), "KICH_THUOC": (3, 18, "Continuous"), "CHU": (7, 18, "Continuous"), "THIET_BI": (4, 35, "Continuous"), "KY_HIEU": (7, 25, "Continuous"), "BANG": (8, 18, "Continuous"),
    "MANG_DAY": (3, 25, "Continuous"), "RAY_DIN": (6, 25, "Continuous"), "THANH_NGUON": (7, 70, "Continuous"), "KHUNG_NHIN": (9, 18, "Continuous"),
    "DAY_L": (34, 35, "Continuous"), "DAY_N": (5, 35, "Continuous"), "DAY_PE": (3, 35, "Continuous"), "DAY_24V": (1, 35, "Continuous"), "DAY_0V": (7, 35, "Continuous"),
    "DAY_VAO": (8, 35, "Continuous"), "DAY_RA": (30, 35, "Continuous"), "DAY_DONG_CO": (6, 35, "Continuous"), "DAY_DO": (4, 35, "Continuous")}
WL = {"nau": "DAY_L", "xd": "DAY_N", "vl": "DAY_PE", "luoi": "DAY_PE", "do": "DAY_24V", "den": "DAY_0V", "trang": "DAY_VAO", "cam": "DAY_RA", "dc": "DAY_DONG_CO", "lc": "DAY_DO", "cb": "DAY_DO", "xoan": "DAY_DO"}
PR = .9                                                    # ban kinh cham dau noi

def new():
    d = ezdxf.new("R2018", setup=False, units=4); d.header["$LTSCALE"] = 1; d.header["$MEASUREMENT"] = 1; d.header["$LWDISPLAY"] = 1; d.header["$PSLTSCALE"] = 1
    d.linetypes.add("KHUAT", [4.5, 3, -1.5], description="Net khuat"); d.linetypes.add("TRUC", [14, 10, -1.5, 1, -1.5], description="Net truc")
    for n, (c, w, l) in LAYERS.items(): d.layers.add(n, color=c, lineweight=w, linetype=l)
    d.layers.get("KHUNG_NHIN").dxf.plot = 0
    d.styles.add("VN", font="arial.ttf")
    for n, s in (("KT_1_1", 1), ("KT_1_2.5", 2.5)):
        d.dimstyles.duplicate_entry("Standard", n); k = d.dimstyles.get(n).dxf
        k.dimscale, k.dimtxt, k.dimasz, k.dimexe, k.dimexo, k.dimgap, k.dimtad, k.dimdec, k.dimzin, k.dimdsep = s, 2.5, 2.5, 1.25, .6, .8, 1, 2, 8, 44
        k.dimtxsty = "VN"; k.dimtih = k.dimtoh = 0; k.dimlwd = k.dimlwe = 18; k.dimtofl = 1
    _blocks(d); return d

def _blocks(d):
    def B(n): return d.blocks.new(n)
    def L(b, *p, layer="KY_HIEU", lt=None): b.add_lwpolyline(p, dxfattribs={"layer": layer, **({"linetype": lt} if lt else {})})
    A = {"layer": "KY_HIEU"}
    # khung A3 (ISO 5457 / TCVN 7285): le trai 20, cac le khac 10, chia o 50 mm
    b = B("KHUNG_A3"); b.add_lwpolyline([(0, 0), (420, 0), (420, 297), (0, 297)], close=True, dxfattribs={"layer": "KHUNG_MANH"}); b.add_lwpolyline([(20, 10), (410, 10), (410, 287), (20, 287)], close=True, dxfattribs={"layer": "KHUNG"})
    def zt(x, y, t): b.add_text(t, height=2.5, dxfattribs={"layer": "KHUNG_MANH", "style": "VN"}).set_placement((x, y), align=TA.MIDDLE_CENTER)
    for i in range(1, 8): x = 10 + 50 * i; L(b, (x, 5), (x, 10), layer="KHUNG_MANH"); L(b, (x, 287), (x, 292), layer="KHUNG_MANH")
    for i, c in enumerate("12345678"): x = 10 + 50 * i + 25 + (5 if i == 0 else 0); zt(x, 7.5, c); zt(x, 289.5, c)
    for i in range(1, 6): y = 287 - 277 / 6 * i; L(b, (15, y), (20, y), layer="KHUNG_MANH"); L(b, (410, y), (415, y), layer="KHUNG_MANH")
    for i, c in enumerate("ABCDEF"): y = 287 - 277 / 6 * (i + .5); zt(17.5, y, c); zt(412.5, y, c)
    # khung ten 180 x 40, goc duoi ben phai tai (0,0)
    b = B("KHUNG_TEN"); b.add_lwpolyline([(-180, 0), (0, 0), (0, 40), (-180, 40)], close=True, dxfattribs={"layer": "KHUNG"})
    for p in (((-180, 8), (-110, 8)), ((-180, 16), (-110, 16)), ((-180, 24), (0, 24)), ((-180, 32), (-110, 32)), ((-110, 12), (0, 12)), ((-160, 0), (-160, 32)), ((-128, 0), (-128, 32)), ((-110, 0), (-110, 40)), ((-40, 0), (-40, 24)), ((-75, 0), (-75, 12)), ((-20, 0), (-20, 12))): L(b, *p, layer="KHUNG_MANH")
    def st(x, y, t, h=1.8): b.add_text(t, height=h, dxfattribs={"layer": "KHUNG_MANH", "style": "VN"}).set_placement((x, y), align=TA.MIDDLE_LEFT)
    def at(tag, x, y, h, al=TA.MIDDLE_CENTER): b.add_attdef(tag, height=h, dxfattribs={"layer": "CHU", "style": "VN", "prompt": tag}).set_placement((x, y), align=al)
    for y, t in ((28, "Trách nhiệm"), (20, "Người vẽ"), (12, "Kiểm tra"), (4, "Duyệt")): st(-179, y, t)
    st(-159, 28, "Họ tên"); st(-127, 28, "Ngày"); st(-39, 21.5, "Ký hiệu"); st(-109, 9.8, "Tỉ lệ"); st(-74, 9.8, "Khổ giấy"); st(-39, 9.8, "Tờ"); st(-19, 9.8, "Số tờ"); st(-109, 21.5, "Trường – lớp")
    at("DE_TAI", -145, 36, 2.5); at("TEN_BAN_VE", -55, 32, 3.5); at("KY_HIEU", -20, 16.5, 2.5); at("TRUONG_LOP", -75, 16.5, 2.5); at("TI_LE", -92.5, 4.5, 3.5); at("KHO", -57.5, 4.5, 3.5); at("TO", -30, 4.5, 3.5); at("SO_TO", -10, 4.5, 3.5)
    for t, y in (("NGUOI_VE", 20), ("KIEM_TRA", 12), ("DUYET", 4)): at(t, -144, y, 2.2); at("NGAY_" + t, -119, y, 1.8)
    # ky hieu mach, chan tren (0,0), chan duoi (0,-18)
    b = B("DAU_NOI"); b.add_circle((0, 0), PR, dxfattribs=A)
    b = B("DIEM_NOI"); h = b.add_hatch(dxfattribs=A); h.paths.add_edge_path().add_arc((0, 0), .8, 0, 360); b.add_circle((0, 0), .8, dxfattribs=A)
    def contact(n):
        b = B(n); L(b, (0, -PR), (0, -5)); L(b, (0, -18 + PR), (0, -12.5)); L(b, (0, -12.5), (-3.6, -5.2)); return b
    b = contact("NUT_NHAN_NO"); L(b, (-1.9, -8.7), (-8, -8.7), lt="KHUAT"); L(b, (-6.8, -10.6), (-8, -10.6), (-8, -6.8), (-6.8, -6.8))
    b = contact("HANH_TRINH_NO"); L(b, (-3, -6.3), (-5.6, -9.2), (-1.2, -9.8)); b.add_circle((-6.4, -9.9), 1, dxfattribs=A)
    b = B("DIEN_TRO"); L(b, (-1.6, -5), (1.6, -5), (1.6, 5), (-1.6, 5), (-1.6, -5))
    b = B("DEN_LED"); L(b, (0, -PR), (0, -18 + PR)); L(b, (-3, -6.5), (3, -6.5), (0, -11.5), (-3, -6.5)); L(b, (-3, -11.5), (3, -11.5))
    for y in (0, -2.4): L(b, (3.6, -8.6 + y), (6.6, -6.4 + y)); L(b, (5.5, -6.6 + y), (6.6, -6.4 + y), (6.2, -7.5 + y))
    b = B("DAT_PE"); L(b, (0, 0), (0, -4)); L(b, (-4, -4), (4, -4)); L(b, (-2.6, -5.4), (2.6, -5.4)); L(b, (-1.2, -6.8), (1.2, -6.8))
    b = B("APTOMAT_1P"); L(b, (PR, 0), (7, 0)); L(b, (30 - PR, 0), (17, 0)); L(b, (17, 0), (8, 4)); L(b, (6, -1), (8, 1)); L(b, (6, 1), (8, -1)); L(b, (20, 0), (20, 2.4), (25, 2.4), (25, 0))

class Sheet:
    ALL = []
    def __init__(s, d, title, code, scale=1):
        s.d, s.m, s.S, s.title, s.code = d, d.modelspace(), scale, title, code; s.ox = (Sheet.ALL[-1].ox + Sheet.ALL[-1].S * 420 + 80) if Sheet.ALL else 0; s.p = {}; s.rails = []; Sheet.ALL.append(s); s.n = len(Sheet.ALL)
    def P(s, x, y): return (s.ox + x * s.S, y * s.S)
    # ---- phan tu co ban, toa do mm tren giay
    def line(s, *pts, layer="NET_THAY", close=False, lt=None): s.m.add_lwpolyline([s.P(*p) for p in pts], close=close, dxfattribs={"layer": layer, **({"linetype": lt} if lt else {})})
    def rect(s, x0, y0, x1, y1, layer="THIET_BI", lt=None): s.line((x0, y0), (x1, y0), (x1, y1), (x0, y1), layer=layer, close=True, lt=lt)
    def ins(s, b, x, y, rot=0): s.m.add_blockref(b, s.P(x, y), dxfattribs={"layer": "KY_HIEU", "xscale": s.S, "yscale": s.S, "zscale": s.S, "rotation": rot})
    def t(s, x, y, v, h=1.8, al="l", rot=0, layer="CHU", dy=1.65):
        a = {"l": TA.MIDDLE_LEFT, "c": TA.MIDDLE_CENTER, "r": TA.MIDDLE_RIGHT, "b": TA.BOTTOM_CENTER}[al]; L = v.split("\n"); y += (len(L) - 1) * h * dy / 2 if rot == 0 else 0
        for i, u in enumerate(L):
            if u: s.m.add_text(u, height=h * s.S, dxfattribs={"layer": layer, "style": "VN", "rotation": rot}).set_placement(s.P(x, y - i * h * dy), align=a)
    def head(s, x, y, v): s.t(x, y, v, 3); s.line((x, y - 3), (x + len(v) * 1.95, y - 3), layer="KY_HIEU")
    def notes(s, x, y, L, h=1.8, gap=4.4):
        for i, t in enumerate(L, 1):
            for k, u in enumerate(t.split("\n")): s.t(x + 5, y, u, h); (s.t(x, y, f"{i}.", h) if k == 0 else None); y -= gap if k == t.count("\n") else 3.1
        return y
    def table(s, x, y, cols, rows, rh=4.6, h=1.8, hh=1.8):
        X = [x]; [X.append(X[-1] + c) for _, c in cols]; y0 = y
        for k, r in enumerate([[c for c, _ in cols]] + rows):
            for v, a in zip(r, X): s.t(a + 1.2, y - rh / 2, v, hh if k == 0 else h)
            y -= rh; s.line((x, y), (X[-1], y), layer="KY_HIEU" if k == 0 else "BANG")
        for a in X: s.line((a, y0), (a, y), layer="KY_HIEU" if a in (X[0], X[-1]) else "BANG")
        s.line((x, y0), (X[-1], y0), layer="KY_HIEU"); s.line((x, y), (X[-1], y), layer="KY_HIEU"); return y
    # ---- mach dien
    def pin(s, n, x, y, side=None, lab=None, h=1.8, show=True):
        s.p[n] = (x, y); s.ins("DAU_NOI", x, y) if show else None
        if side:
            dx, dy, al = {"t": (0, -3, "c"), "b": (0, 3, "c"), "l": (2, 0, "l"), "r": (-2, 0, "r")}[side]; s.t(x + dx, y + dy, (n.split(":")[1] if lab is None else lab).replace("-", "–"), h, al)
    def dev(s, x0, y0, x1, y1, tag, t="", lt=None):
        s.rect(x0, y0, x1, y1, lt=lt); s.t((x0 + x1) / 2, (y0 + y1) / 2 + (3 if t else 0), "-" + tag, 2.5, "c"); t and s.t((x0 + x1) / 2, (y0 + y1) / 2 - 1.5 - 1.5 * t.count("\n"), t, 1.8, "c")
    def w(s, n, *mid, at=None, cut=(True, True)):
        """Day so n: tu chan dau, qua cac diem giua, toi chan cuoi. Chi doan ngang/doc; so day ghi tren doan dai nhat (hoac doan thu `at`)."""
        _, a, b, c, *_ = E.BY[n]; p = [s.p[a], *mid, s.p[b]]; DRAWN[n] += 1; L = list(zip(p, p[1:]))
        for q, r in L: assert abs(q[0] - r[0]) < 1e-6 or abs(q[1] - r[1]) < 1e-6, (n, q, r)
        def trim(q, r): l = math.dist(q, r); return (q[0] + (r[0] - q[0]) * PR / l, q[1] + (r[1] - q[1]) * PR / l)
        z = [trim(p[0], p[1])] + p[1:-1] + [trim(p[-1], p[-2])]; s.line(*z, layer=WL[c])
        q, r = max(L, key=lambda e: math.dist(*e)) if at is None else L[at]; x, y = (q[0] + r[0]) / 2, (q[1] + r[1]) / 2
        s.t(x - .6, y, str(n), 2, "b", 90) if abs(q[0] - r[0]) < 1e-6 else s.t(x, y + .6, str(n), 2, "b")
    def rail(s, x0, x1, y, t): s.rails.append((y, x0, x1, [])); s.t(x0 - 2, y, t, 2.5, "r")
    def rp(s, n, x, y, up=True): s.pin(f"X1:{n}", x, y); next(r for r in s.rails if r[0] == y)[3].append(x); s.t(x, y + (3.2 if up else -3.2), f"X1:{n}", 1.8, "c")
    def res(s, x, y, t): s.ins("DIEN_TRO", x, y); s.t(x + 2.8, y, t, 1.8)
    # ---- hinh that, toa do mm that; g = (x giay, y giay) cua goc that
    def edges(s, es, g, layer="NET_THAY", k=1):
        gx, gy = s.P(*g); T = lambda v: (gx + v.X, gy + v.Y)
        for e in es:
            if e.length < .15: continue
            typ = e.geom_type.name; a, m, b = (T(e @ u) for u in (0, .5, 1)); at = {"layer": layer}
            if typ == "LINE": s.m.add_line(a, b, at)
            elif typ == "CIRCLE":
                c = T(e.arc_center); r = e.radius; an = lambda p: math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))
                if math.dist(a, b) < 1e-4 and e.length > r: s.m.add_circle(c, r, at)
                else:
                    u, v, q = an(a), an(b), an(m); ccw = (q - u) % 360 < (v - u) % 360; s.m.add_arc(c, r, *((u, v) if ccw else (v, u)), dxfattribs=at)
            else: s.m.add_lwpolyline([T(e @ (i / 24)) for i in range(25)], dxfattribs=at)
    def dim(s, p, q, base, g, rot=0, txt="<>"):
        """Kich thuoc that (entity DIMENSION); p, q, base la toa do that so voi goc g."""
        gx, gy = s.P(*g); A = lambda v: (gx + v[0], gy + v[1])
        s.m.add_linear_dim(A(base), A(p), A(q), angle=rot, text=txt, dimstyle=f"KT_1_{s.S:g}", dxfattribs={"layer": "KICH_THUOC"}).render()
    def lead(s, p, e, t, al="l", h=2):
        """Chu thich co mui ten: p diem chi, e cho dat chu (mm giay)."""
        x, y = e; a = math.atan2(y - p[1], x - p[0]); s.line(p, e, layer="KY_HIEU"); c, v = math.cos, math.sin
        z = [p] + [(p[0] + 2.5 * c(a + u), p[1] + 2.5 * v(a + u)) for u in (.16, -.16)]; h_ = s.m.add_hatch(dxfattribs={"layer": "KY_HIEU"}); h_.paths.add_polyline_path([s.P(*i) for i in z], is_closed=True)
        k = 1 if al == "l" else -1; s.line(e, (x + 3 * k, y), layer="KY_HIEU"); s.t(x + 4 * k, y, t, h, al)
    def finish(s, total):
        for y, x0, x1, xs in s.rails:
            q = [x0] + [v for x in sorted(xs) for v in (x - PR, x + PR)] + [x1]
            for a, b in zip(q[::2], q[1::2]): s.line((a, y), (b, y), layer="THANH_NGUON")
        s.ins("KHUNG_A3", 0, 0); r = s.m.add_blockref("KHUNG_TEN", s.P(410, 10), dxfattribs={"layer": "KHUNG", "xscale": s.S, "yscale": s.S, "zscale": s.S})
        r.add_auto_attribs({"DE_TAI": "MÁY CÂN VÀ CẤP LIỆU CÀ PHÊ", "TEN_BAN_VE": s.title, "KY_HIEU": s.code, "TI_LE": "1:" + f"{s.S:g}".replace(".", ",") if s.code in ("BT-01", "BT-02", "BT-03") else "—", "KHO": "A3", "TO": str(s.n), "SO_TO": str(total), **{k: "" for k in ("TRUONG_LOP", "NGUOI_VE", "KIEM_TRA", "DUYET", "NGAY_NGUOI_VE", "NGAY_KIEM_TRA", "NGAY_DUYET")}})
        if len(s.title) > 32: r.get_attrib("TEN_BAN_VE").dxf.height = 2.8 * s.S
        s.name = f"{s.n:02d}_{s.code}"; l = s.d.layouts.new(s.name); l.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units="mm", name="ISO_full_bleed_A3_(420.00_x_297.00_MM)", device="DWG To PDF.pc3"); l.dxf.current_style_sheet = "monochrome.ctb"
        l.add_viewport(center=(210, 148.5), size=(420, 297), view_center_point=s.P(210, 148.5), view_height=297 * s.S, status=2).dxf.layer = "KHUNG_NHIN"; l.viewports()[0].dxf.layer = "0"  # AutoCAD buoc khung nhin chinh nam o layer 0
import collections
DRAWN = collections.Counter()

def save(d, path):
    """Luu DXF tam, dung AutoCAD (accoreconsole) doi sang DWG va in tung Layout ra PDF, roi ghep PDF."""
    import pymupdf
    N = len(Sheet.ALL); [s.finish(N) for s in Sheet.ALL]
    if "Layout1" in d.layout_names(): d.layouts.delete("Layout1")
    d.set_modelspace_vport(height=1100, center=(Sheet.ALL[-1].ox / 2, 350)); a = d.audit(); assert not a.errors, a.errors[:5]
    ac = glob.glob(r"C:\Program Files\Autodesk\AutoCAD *\accoreconsole.exe"); tmp = tempfile.mkdtemp(); dxf = os.path.join(tmp, "bv.dxf"); dwg = os.path.join(tmp, "bv.dwg"); d.saveas(dxf)
    scr = ["FILEDIA", "0", "BACKGROUNDPLOT", "0", "_.REGENALL", "_.AUDIT", "_Y", *[f'(progn (command "_.-DIMSTYLE" "_R" "{k}") (command "_.-DIMSTYLE" "_A" (ssget "_X" (list (cons 0 "DIMENSION") (cons 3 "{k}"))) "") (princ))' for k in ("KT_1_1", "KT_1_2.5")], "_.SAVEAS", "2018", f'"{dwg}"']
    for s in Sheet.ALL: scr += ["_.-PLOT", "_Y", s.name, "DWG To PDF.pc3", "ISO full bleed A3 (420.00 x 297.00 MM)", "_M", "_L", "_N", "_L", "1:1", "0,0", "_Y", "monochrome.ctb", "_Y", "_N", "_N", "_N", f'"{os.path.join(tmp, s.name)}.pdf"', "_N", "_Y"]
    sp = os.path.join(tmp, "a.scr"); open(sp, "w", encoding="mbcs").write("\n".join(scr) + "\n_.QUIT\n_Y\n")
    o = subprocess.run([ac[-1], "/i", dxf, "/s", sp, "/l", "en-US"], capture_output=True, timeout=540, stdin=subprocess.DEVNULL).stdout.decode("utf-16-le", "ignore"); open(os.path.join(tmp, "log.txt"), "w", encoding="utf-8").write(o)
    out = pymupdf.open()
    for s in Sheet.ALL:
        f = os.path.join(tmp, s.name + ".pdf"); assert os.path.exists(f), ("khong in duoc", s.name, tmp, o[-1500:]); out.insert_pdf(pymupdf.open(f))
    out.set_metadata({"title": "May can va cap lieu ca phe - bo ban ve bang dien"}); out.save(path + ".pdf", garbage=4, deflate=True); shutil.copy(dwg, path + ".dwg"); print([l for l in o.splitlines() if "rror" in l][:8]); print("xong:", path, N, "to;", tmp)
