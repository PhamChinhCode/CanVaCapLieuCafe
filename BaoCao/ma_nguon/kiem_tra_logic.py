"""Kiem tra logic FB_Can.scl va FB_ChuTrinh.scl tren may tinh: dich SCL sang Python roi chay voi mo hinh don gian cua may.
Khong thay cho viec bien dich va mo phong trong TIA Portal. Chay: python kiem_tra_logic.py"""
import re, os, random, sys
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); DT = .005          # chu ky quet OB1 5 ms

def dich(ten):
    s = open(os.path.join(HERE, ten), encoding="utf-8").read()
    s = re.sub(r"//.*", "", s); khai, than = s.split("BEGIN", 1); than = than.replace("END_FUNCTION_BLOCK", "")
    bien = {}
    for n, kieu, v in re.findall(r"^\s*(\w+) : ([\w\[\]\. ]+?)(?: := ([^;]+))?;", khai, re.M):
        bien[n] = [0.] * 8 if "Array" in kieu else eval(v) if v else {"Bool": False, "Real": 0., "Int": 0}.get(kieu, 0)
    def bt(e):
        e = re.sub(r"T#(\d+)ms", lambda m: str(int(m[1]) / 1000), e); e = re.sub(r"T#(\d+)s", r"\1", e); e = re.sub(r"T#(\d+)h", lambda m: str(int(m[1]) * 3600), e)
        e = e.replace("<>", "!=").replace(":=", "§"); e = re.sub(r"(?<![<>!])=", "==", e).replace("§", "=")
        for a, b in (("AND", "and"), ("OR", "or"), ("NOT", "not"), ("TRUE", "True"), ("FALSE", "False"), ("MOD", "%")): e = re.sub(rf"\b{a}\b", b, e)
        return e.replace("INT_TO_REAL", "float").replace("#", "S.")
    out, lv, case = [], 0, None; than = re.sub(r"\s+", " ", than)
    tok = re.findall(r"\s*(IF .*? THEN|ELSIF .*? THEN|ELSE|END_IF;|FOR .*? DO|END_FOR;|CASE .*? OF|END_CASE;|\d+(?:, \d+)*: |[^;]+;)", than)
    p = lambda x: out.append("    " * (lv + 1) + x)
    for t in map(str.strip, tok):
        if t.startswith("IF"): p("if " + bt(t[3:-5]) + ":"); lv += 1
        elif t.startswith("ELSIF"): lv -= 1; p("elif " + bt(t[6:-5]) + ":"); lv += 1
        elif t == "ELSE": lv -= 1; p("else:"); lv += 1
        elif t in ("END_IF;", "END_FOR;"): lv -= 1
        elif t.startswith("FOR"): m = re.match(r"FOR #(\w+) := (\d+) TO (\d+) DO", t); p(f"for S.{m[1]} in range({m[2]}, {m[3]}+1):"); lv += 1
        elif t.startswith("CASE"): p("_c = " + bt(t[5:-3])); case = "if"; lv0 = lv
        elif t == "END_CASE;": lv = lv0
        elif re.match(r"\d+(, \d+)*:$", t): lv = lv0; p(f"{case} _c in ({t[:-1]},):"); case = "elif"; lv += 1
        elif m := re.match(r"#(ton\w+)\((.*)\);", t): p(f"S.{m[1]}({', '.join(bt(x) for x in re.split(', ', m[2]))})")
        else: p(bt(t[:-1]))
    ns = {}; exec("def chay(S):\n" + "\n".join(out), ns)
    return bien, ns["chay"]

class TON:
    ET, Q = 0., False
    def __call__(s, IN, PT): s.ET = min(s.ET + DT, PT) if IN else 0.; s.Q = IN and s.ET >= PT

class FB:
    def __init__(s, ten):
        b, s._f = dich(ten); s.__dict__.update(b)
        for k in b:
            if k.startswith("ton"): setattr(s, k, TON())
    def __call__(s, **kw): s.__dict__.update(kw); s._f(s)

class May:
    """Mo hinh: vit 3,76 g/vong, bot roi tre 0,3 s; dia quay theo toc do; cam dong +-12 do; ngo analog 1024 nac tren 200 g, nhieu 0,1 g."""
    def __init__(s, bot=120., coc=99, truot=0., ket=0., b1=True, hong_can=False, seed=1):
        s.can, s.ct = FB("FB_Can.scl"), FB("FB_ChuTrinh.scl"); s.t = 0.; s.bot = bot; s.goc = 33.; s.coc = coc; s.truot = truot; s.ket = ket; s.b1 = b1; s.hong = hong_can
        s.vit = 0.; s.bay = []; s.trong_coc = 0.; s.kq = []; s.dich = None; s.xong = False; s.cu = {}; s.r = random.Random(seed); s.buoc = []; s.vv = 0.; s.dung = True; s.n = 0; s.cung = False; s.lui = 0
    def quet(s, **nut):
        c = s.ct; s.t += DT; s.n += 1
        if s.n % 4 == 0:
            g = s.bot + s.r.gauss(0, .1); tho = round(g / 200 * 1023) * 27648 // 1023
            s.can(iTho=32767 if s.hong and s.t > 5 else max(0, tho))
        lech = (s.goc + 45) % 90 - 45; tram = s.b1 and abs(lech) <= 12
        c(**{**dict(bChay=False, bDung=False, bLayKhay=False, bXoaLoi=False), **nut}, bTaiTram=tram, bCoCoc=s.coc > 0 and abs(lech) < 3, rCan=s.can.rGam, bLoiCan=s.can.bLoi,
          rViTriVit=s.vit, bSanSang=True, bDiaXong=s.xong, bDiaDung=s.dung, bVitDung=s.vv == 0, bLoiTruc=False)
        if not s.buoc or s.buoc[-1] != c.nBuoc:
            if c.nBuoc == 61: s.lui += 1
            if c.nBuoc == 19 and s.buoc and s.buoc[-1] == 70: s.kq.append((c.rKetQua, s.trong_coc)); s.trong_coc = 0.; s.coc -= 1
            s.buoc.append(c.nBuoc)
        # truc dia
        if c.bDiaBuoc and not s.cu.get("b"): s.dich = s.goc + c.rGocDia - (s.truot if c.rGocDia == 90 else 0)
        if not c.bDiaBuoc: s.xong = False
        v = 0.
        if c.bDungDia: s.dich = None
        elif s.dich is not None: v = c.rVanTocDia * .75; s.goc += v * DT
        elif c.bDiaTimGoc: v = c.rVanTocDia; s.goc += v * DT
        if s.dich is not None and s.goc >= s.dich: s.goc = s.dich; s.dich = None; s.xong = True
        s.dung = v == 0; s.cu["b"] = c.bDiaBuoc
        # truc vit, bot
        s.vv = c.rVanTocVit; s.vit += s.vv * DT
        if not (s.dung or s.vv == 0): s.cung = True                    # hai truc cung chay: vi pham khoa lien dong
        if s.vv < 0: s.ket = max(0., s.ket - 180 * DT / .5)            # lui lam vo vom dan
        if s.vv > 0 and s.ket <= 0 and s.bot > 0: s.bay.append((s.t + .3, 3.76 * s.vv * DT / 360))
        while s.bay and s.bay[0][0] <= s.t: m = min(s.bay.pop(0)[1], s.bot); s.bot -= m; s.trong_coc += m
    def chay(s, giay, **nut):
        for _ in range(int(giay / DT)): s.quet(**nut)

def ca(ten, dk, m): print(("ĐẠT " if dk else "SAI ") + ten, "| lỗi", m.ct.nMaLoi, "| bước", m.ct.nBuoc, "| cốc", [f"{a:.2f}/{b:.2f}" for a, b in m.kq[:4]], "| lùi", m.lui); return dk
def bat_dau(**k): m = May(**k); m.chay(1); m.quet(bChay=True); return m

ok = []
m = bat_dau(); m.chay(45); ok.append(ca("chạy 3 cốc rồi chờ lấy khay", len(m.kq) == 4 and m.ct.bKhayDay or len(m.kq) == 3 and m.ct.bKhayDay, m))
n = len(m.kq); m.quet(bLayKhay=True); m.chay(12); ok.append(ca("lấy khay xong chạy tiếp", len(m.kq) > n, m))
m.quet(bDung=True); m.chay(1); ok.append(ca("nhấn DỪNG", m.ct.nBuoc == 0 and m.dung and m.vv == 0, m))
m = bat_dau(coc=0); m.chay(30); ok.append(ca("không có cốc", m.ct.nMaLoi == 3 and not m.kq, m))
m = bat_dau(truot=20.); m.chay(20); ok.append(ca("đĩa trượt 20 độ", m.ct.nMaLoi == 2, m))
m = bat_dau(b1=False); m.chay(20); ok.append(ca("công tắc hành trình hỏng", m.ct.nMaLoi == 1, m))
m = bat_dau(ket=150.); m.chay(20); ok.append(ca("vòm bột vỡ sau khi lùi", m.lui >= 1 and m.ct.nMaLoi == 0 and len(m.kq) >= 1, m))
m = bat_dau(ket=1e9); m.chay(60); ok.append(ca("tắc hẳn", m.ct.nMaLoi == 5, m))
m = bat_dau(bot=20.); m.chay(20); ok.append(ca("ít bột", m.ct.nMaLoi == 4 and not m.kq, m))
m = bat_dau(hong_can=True); m.chay(20); ok.append(ca("mất tín hiệu cân", m.ct.nMaLoi == 6, m))
kq = {}
for dat in (5., 10., 15., 20.):
    e = []; cung = False
    for seed in range(10):
        m = May(seed=seed); m.ct.rMucDat = dat; m.chay(1); m.quet(bChay=True); m.chay(60); e += [b - dat for _, b in m.kq[:3]]; cung |= m.cung
    kq[dat] = (len(e), sum(e) / len(e), min(e), max(e)); ok.append(not cung)
    print(f"mức {dat:g} g: {len(e)} cốc, sai số trung bình {kq[dat][1]:+.2f} g, từ {kq[dat][2]:+.2f} tới {kq[dat][3]:+.2f} g, hai trục chạy cùng lúc: {cung}")
print("TẤT CẢ ĐẠT" if all(ok) else "CÓ CA SAI")
