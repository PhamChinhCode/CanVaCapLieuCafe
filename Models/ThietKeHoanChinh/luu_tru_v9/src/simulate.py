"""Mo phong ca chu trinh: coc truot mang -> dia quay 90 do -> rot BOT theo can (loss-in-weight) -> thanh gat day coc ra khay.
Coc va co cau: MuJoCo (cm, g, s). Bot ca phe: powder.py (can: pip install numba).
python simulate.py [--video] [--mu 0.3] [--target 10] [--cups 3] [--handling] [--bo 2]"""
import sys, os, json, argparse
import numpy as np, mujoco
from math import sin, cos, radians, pi, atan2, hypot, degrees
from shapely.geometry import Polygon, Point
from shapely.ops import triangulate
import params as C
import parts as P

ap = argparse.ArgumentParser()
ap.add_argument("--bo", type=float, default=2., help="do dinh cua bot: 0 toi, 2 xay vua, 5 rat min"); ap.add_argument("--grams", type=float, default=60., help="bot trong pheu"); ap.add_argument("--video", action="store_true"); ap.add_argument("--mu", type=float, default=.3)
ap.add_argument("--target", type=float, default=10.); ap.add_argument("--cups", type=int, default=3)
ap.add_argument("--handling", action="store_true", help="chi coc, khong bot")
ap.add_argument("--tmax", type=float, default=40); ap.add_argument("--seed", type=int, default=0); ap.add_argument("--rpm", type=float, default=60)
ap.add_argument("--push", type=float, default=55., help="khoi luong con day ke ca dai oc, g"); ap.add_argument("-v", action="store_true"); a = ap.parse_args()
HERE = P.HERE; VIS = os.path.join(HERE, "..", "sim", "visual"); OUT = os.path.join(HERE, "..", "sim")
S = .1                                     # mm -> cm
rng = np.random.default_rng(a.seed)
x = []                                      # xml geom tinh
f = lambda v: " ".join(f"{float(q):.5f}" for q in v)

def mat2quat(R):
    q = np.zeros(4); mujoco.mju_mat2Quat(q, np.asarray(R, float).flatten()); return q

MACH = 'contype="1" conaffinity="5" group="3"'     # va cham voi coc + hat
def bx(c, h, R=None, cls=MACH):
    q = f' quat="{f(mat2quat(R))}"' if R is not None else ""
    return f'<geom type="box" pos="{f(np.array(c)*S)}" size="{f(np.array(h)*S)}"{q} {cls}/>'
def bb(x0, x1, y0, y1, z0, z1, cls=MACH):
    return bx(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), ((x1-x0)/2, (y1-y0)/2, (z1-z0)/2), None, cls)
assets = []
def prism(name, poly, z0, z1, cls=MACH):
    v = " ".join(f"{px*S:.5f} {py*S:.5f} {z*S:.5f}" for z in (z0, z1) for px, py in poly)
    assets.append(f'<mesh name="{name}" vertex="{v}"/>')
    return f'<geom type="mesh" mesh="{name}" {cls}/>'

# --- san, vanh, mang, khay
x.append(bb(-99, 99, -C.LAND_Y, C.LAND_Y, 74, 80))
Ri = C.R_IN
e0 = degrees(np.arcsin(30.5 / Ri)); ex_r = degrees(atan2(-np.sqrt(Ri**2 - (C.XE + 30.5)**2), C.XE + 30.5)) % 360
def arc(a0, a1):
    n = max(1, round((a1 - a0) / 5)); d = (a1 - a0) / n
    for i in range(n):
        t = radians(a0 + d * (i + .5)); L = (Ri + 2) * radians(d) / 2 + .15
        R = np.array([[cos(t), -sin(t), 0], [sin(t), cos(t), 0], [0, 0, 1]])
        x.append(bx(((Ri + 2.05) * cos(t), (Ri + 2.05) * sin(t), 90), (2, L, 10), R))
(gx, gy), (hx, hy) = P.OUT_GUIDE; gl = hypot(hx-gx, hy-gy); gu = np.array([(hx-gx)/gl, (hy-gy)/gl, 0]); gn = np.array([gu[1], -gu[0], 0])   # thanh dan ngoai
x.append(bx(np.array([(gx+hx)/2, (gy+hy)/2, 90]) + gn*2, (gl/2, 2, 10), np.stack([gu, gn, np.cross(gu, gn)], 1)))
arc(90 + e0, P.EXIT_LA); arc(ex_r, 360 + 90 - e0)
def chute(kind):
    L = P.chute_loc(kind); m = L.wrapped.Transformation()
    T = np.array([[m.Value(i, j) for j in range(1, 5)] for i in range(1, 4)]); R, t = T[:, :3], T[:, 3]
    def loc(u0, u1, v0, v1, w0, w1):
        c = np.array([(u0+u1)/2, (v0+v1)/2, (w0+w1)/2]); x.append(bx(R @ c + t, ((u1-u0)/2, (v1-v0)/2, (w1-w0)/2), R))
    Lc = C.CHUTE_L if kind == "entry" else C.CHUTE_LX
    loc(0, Lc, -30, 30, 0, 4); loc(0, Lc, 27, 30, 4, 22); loc(0, Lc, -30, -27, 4, 22)
    if kind == "exit":
        u, q, e = Lc + .4, C.CHUTE_T - .6, Lc + .4 + C.TRAY_L
        loc(u, e + 3, -57, 57, q - 10, q); loc(e, e + 4, -57, 57, q, q + 24)
        for sx in (-1, 1): loc(u, e, *sorted((sx*54, sx*57)), q, q + 24); loc(u - 3, u, *sorted((sx*30.5, sx*57)), q, q + 24)
    return R, t
chute("entry"); Rx, tx = chute("exit")
(ey, ez), Ue, We = P.chute_frame("entry"); Re = np.array([[1, 0, 0], [0, Ue[0], We[0]], [0, Ue[1], We[1]]])      # cot: ngang, doc mang len, phap tuyen
at_e = lambda u, w: np.array([0, *P.at_chute("entry", u, w)])
x.append(prism("ramp", [(-30, C.RAMP_Y), (30, C.RAMP_Y), (30, C.LAND_Y), (-30, C.LAND_Y)], 78, 80))
assets[-1] = '<mesh name="ramp" vertex="' + " ".join(f"{v*S:.5f}" for X in (-30, 30) for yz in ((C.RAMP_Y, 78), (C.LAND_Y, 78), (C.LAND_Y, 80 + P.RAMP_H), (C.RAMP_Y, 80 + C.DROP)) for v in (X, *yz)) + '"/>'
# --- thanh gat
inn, out = P.diverter_pts(); z0, z1 = 92, 106
kk = next(i for i, p in enumerate(out) if hypot(*p) > 72)
for i in range(len(inn) - 1):
    o0, o1 = out[min(i, kk)], out[min(i+1, kk)]
    if i >= kk: o0 = o1 = (out[kk][0] + 20, out[kk][1])
    pts = [inn[i], inn[i+1], o1, o0] if o0 != o1 else [inn[i], inn[i+1], o1]
    x.append(prism(f"div{i}", pts, z0, z1))
x.append(prism("div_end", [inn[-1], (inn[-1][0], -94.0), (25, -91), (25, -70)], z0, z1))
# --- dia quay (phan ra tam giac loi)
wp = Point(0, 0).buffer(C.WHEEL_R, 48)
from shapely import affinity
for k in range(4):
    cut = Point(C.POCKET_C, 0).buffer(C.POCKET_R, 24).union(Polygon([(C.POCKET_C,-26),(100,-26),(100,26),(C.POCKET_C,26)])).union(Polygon([(76,-26),(90,-33),(90,33),(76,26)]))
    wp = wp.difference(affinity.rotate(cut, 90*k, origin=(0, 0)))
wg = []
import mapbox_earcut as ec
V = np.array(wp.exterior.coords)[:-1]
for i, t in enumerate(ec.triangulate_float64(V, np.array([len(V)], dtype=np.uint32)).reshape(-1, 3)):
    q = V[t]
    if abs((q[1]-q[0])[0]*(q[2]-q[0])[1]-(q[1]-q[0])[1]*(q[2]-q[0])[0]) < .05: continue
    wg.append(prism(f"wh{i}", q, 82, 90))
# --- visual
col = json.load(open(f"{VIS}/colors.json")); vg = {"st": [], "wh": [], "au": [], "pu": []}
def rgba(h, al=1): h = h.lstrip("#"); return f"{int(h[:2],16)/255:.3f} {int(h[2:4],16)/255:.3f} {int(h[4:],16)/255:.3f} {al}"
vis = 'contype="0" conaffinity="0" group="1" mass="0"'
for nme, c in list(col.items()) + [("vit", "#c0c4c8")]:
    if "11_coc" in nme: continue
    assets.append(f'<mesh name="v_{nme}" file="{nme}.stl" scale=".1 .1 .1" inertia="shell"/>')
    al = .28 if nme[:2] in ("15", "16") else (.45 if nme[:2] == "14" else 1)
    key = "wh" if nme[:2] == "05" else "pu" if nme[:2] == "08" else "au" if nme[:2] in ("17", "18", "19") else "st"
    vg[key].append(f'<geom type="mesh" mesh="v_{nme}" {vis} rgba="{rgba(c, al)}"/>')
assets.append('<mesh name="v_coc" file="coc.stl" scale=".1 .1 .1" inertia="shell"/>')
# --- coc
cups = []
cup_m = 21.0
for i in range(a.cups):
    p, q = (at_e(P.U_WAIT + 4 + 50.4*(i - 1), C.CHUTE_T + .3), mat2quat(Re)) if i else (np.array([0, 66.5, 80.4]), (1, 0, 0, 0))
    cups.append(f'<body name="cup{i}" pos="{f(p*S)}" quat="{f(q)}"><freejoint/><inertial pos="0 0 2.2" mass="{cup_m}" diaginertia="105 105 115"/>'
                f'<geom type="cylinder" pos="0 0 2.75" size="2.5 2.75" contype="1" conaffinity="1" group="3"/><geom type="mesh" mesh="v_coc" {vis} rgba="{rgba("#e08e1b", .55)}"/></body>')
PM = 'contype="1" conaffinity="1" group="3"'
pbx = lambda hw, u0, u1: bx(at_e((u0 + u1)/2, 17.2), (hw, (u1 - u0)/2, 12.8), Re, PM)
xml = f'''<mujoco><compiler angle="radian" meshdir="{VIS}" autolimits="true" boundmass="1e-6" boundinertia="1e-7"/>
<option timestep=".0005" gravity="0 0 -981" integrator="implicitfast" cone="elliptic" iterations="30" impratio="3"/>
<size memory="600M"/>
<visual><global offwidth="1280" offheight="720" fovy="32"/><map znear=".01"/><quality shadowsize="4096"/><headlight ambient=".35 .35 .35" diffuse=".35 .35 .35"/></visual>
<default><geom friction="{a.mu} .003 .0003" solref=".003 1" condim="3"/></default>
<asset><texture type="skybox" builtin="gradient" rgb1=".93 .95 .98" rgb2=".75 .8 .87" width="64" height="256"/>{"".join(assets)}</asset>
<worldbody><light pos="-20 -60 120" dir=".2 .5 -1" directional="true" diffuse=".55 .55 .55"/>
<geom type="plane" size="150 150 1" {MACH} rgba=".86 .88 .9 1"/>
{"".join(x)}{"".join(vg["st"])}
<body name="wheel"><joint name="jw" axis="0 0 1" damping="20" armature="57"/><inertial pos="0 0 8.5" mass="60" diaginertia="900 900 1800"/>{"".join(wg)}{"".join(vg["wh"])}</body>
<body name="auger"><joint name="ja" axis="1 0 0" pos="0 0 {C.AX_Z*S}" damping="20" armature="57"/><inertial pos="-11 0 {C.AX_Z*S}" mass="20" diaginertia="30 60 60"/>
<body pos="{C.X0*S} 0 {C.AX_Z*S}" quat="1 0 0 0"/>{"".join(vg["au"])}</body>
<body name="pusher"><joint name="jp" type="slide" axis="{f(Re[:, 1])}" range="{(P.PUSH_STOP-P.PUSH_U0)*S} 12" damping="50" frictionloss="{a.mu*a.push*981*We[1]}"/>
<inertial pos="{f(at_e(P.PUSH_U0 + 15, 15)*S)}" mass="{a.push}" diaginertia="100 100 100"/>{pbx(16, P.PUSH_U0 - P.PUSH_NOSE, P.PUSH_U0 + 1)}{pbx(26, P.PUSH_U0, P.PUSH_U0 + P.PUSH_L)}{"".join(vg["pu"])}</body>
{"".join(cups)}</worldbody>
<actuator><position name="mw" joint="jw" kp="4e6" kv="6e4" forcerange="-4.2e6 4.2e6"/><velocity name="ma" joint="ja" kv="3e5" forcerange="-4.2e6 4.2e6"/></actuator></mujoco>'''
open(f"{OUT}/model.xml", "w").write(xml.replace(VIS, "visual"))
m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m)
cid = [m.body(f"cup{i}").id for i in range(a.cups)]
jp = m.joint("jp").qposadr[0]; d.qpos[jp] = (4.4 + 50.4*(a.cups - 2))*S
print("geom", m.ngeom, "body", m.nbody, "dt", m.opt.timestep, flush=True)

def u_exit(i): return (Rx.T @ (d.xpos[cid[i]]/S - tx))[0] if d.xpos[cid[i]][1] < -10 else -999
def cup_xy(i): return d.xpos[cid[i]] / S
def at_fill(): return any(hypot(cup_xy(i)[0] + C.R_PITCH, cup_xy(i)[1]) < 4.5 and abs(cup_xy(i)[2]-80) < 3 for i in range(a.cups))
FPS = 25; log = []; ev = []; pw = None; inc = {}                              # inc: vien bot da nam trong tung coc (toa do theo coc)
if not a.handling:
    import powder; from build123d import export_stl
    G = f"{OUT}/geo"; os.makedirs(G, exist_ok=True)
    if not os.path.exists(f"{G}/auger.stl") or os.path.getmtime(f"{G}/auger.stl") < max(os.path.getmtime(f"{HERE}/{q}.py") for q in ("params", "parts")):
        for q, fn in (("body", P.feeder_body), ("cover", P.feeder_cover), ("hopper", P.hopper), ("auger", P.auger)): export_stl(fn(), f"{G}/{q}.stl", tolerance=.05, angular_tolerance=.15)
    pw = powder.Powder(G, grams=a.grams, bo=a.bo, seed=a.seed); pw.fill(); pw.step(.4); powder.prime(pw, a.rpm); print("da moi vit, con", round(pw.hopper_mass(), 1), "g", flush=True)
if a.video:
    from video import Video; vid = Video(f"{OUT}/mo_phong_hoat_dong.mp4", FPS, a.target)
    ren = mujoco.Renderer(m, 720, 1280, max_geom=30000); cam = mujoco.MjvCamera(); opt = mujoco.MjvOption(); opt.geomgroup[:] = [1, 1, 0, 0, 0, 0]
    ren.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = True
    def grains():
        if pw is None: return
        X = [(pw.x[pw.live]*S, pw.r[pw.live]*S)] + [(d.xpos[cid[i]] + q @ d.xmat[cid[i]].reshape(3, 3).T, rr) for i, (q, rr) in inc.items()]
        sc = ren.scene; e = np.eye(3).ravel()
        for q, rr in X:
            for k in range(len(q)):
                g_ = sc.geoms[sc.ngeom]; mujoco.mjv_initGeom(g_, mujoco.mjtGeom.mjGEOM_SPHERE, np.array([rr[k]*1.1, 0, 0]), q[k], e, np.array([.30, .17, .08, 1], np.float32)); sc.ngeom += 1
    def shot(t, gross, dosed, mode, tq):
        cam.lookat[:] = (-4, -5, 9); cam.distance = 88; cam.elevation = -27; cam.azimuth = 62 + 14*sin(2*pi*t/40)
        ren.update_scene(d, cam, opt); grains(); im1 = ren.render().copy()
        cam.lookat[:] = (-9.5, 0, 15); cam.distance = 42; cam.elevation = -14; cam.azimuth = 90
        ren.update_scene(d, cam, opt); grains(); im2 = ren.render().copy()
        vid.add(im1, im2, t, gross, dosed, mode, len(res), res, tq)
W90, TW = pi/2, 1.6
state, t0, ang, ang0, idx = "settle", 0., 0., 0., 0
res = []; entry = []; ok_fill = []; tq_w = 0; toff = 0.; nxt = 0.; mode = ""
def frame(dosed=0., tq=0.):
    """Ghi 1 khung hinh + tin hieu can"""
    global nxt
    t = d.time + toff
    if t < nxt - 1e-6: return
    nxt += 1/FPS; w = pw.hopper_mass() if pw else 0.; log.append((round(t, 3), round(w, 3), state, d.actuator_force[0]*1e-7, tq, degrees(d.qpos[m.joint("jw").qposadr[0]])))
    if a.video: shot(t, w, dosed, mode, tq)
while d.time < a.tmax:
    t = d.time
    if state == "settle":
        mode = "Khởi động"
        if t - t0 > .6: state, t0, ang0 = "index", t, ang
    elif state == "index":
        mode = "Đĩa quay 90°"
        s = min(1, (t - t0)/TW); ss = s - sin(2*pi*s)/(2*pi)                   # bien dang toc do cycloid
        d.ctrl[0] = ang0 + W90*ss
        if s >= 1 and t - t0 > TW + .5:
            ang = ang0 + W90; idx += 1
            ok_fill.append(any(hypot(cup_xy(i)[0] + C.R_PITCH, cup_xy(i)[1]) < 4.5 and abs(cup_xy(i)[2]-80) < 1 and d.xmat[cid[i]][8] > .999 for i in range(a.cups)))
            ev.append((round(t, 2), "index", idx, [[round(v, 1) for v in cup_xy(i)] for i in range(a.cups)]))
            if at_fill() and pw:                                               # rot: coc dung yen nen chi chay phan bot
                state = "dose"; i = min(range(a.cups), key=lambda i: hypot(cup_xy(i)[0] + C.R_PITCH, cup_xy(i)[1])); ja = m.joint("ja").qposadr[0]
                def cb(p, dosed, md):
                    global toff, mode
                    toff += .01; mode = md; d.qpos[ja] = p.th; mujoco.mj_kinematics(m, d); frame(dosed, p.tq*1e-9)
                q = powder.dose(pw, a.target, a.rpm, cb=cb); g_ = pw.in_cup()
                inc[i] = ((pw.x[g_]*S - d.xpos[cid[i]]) @ d.xmat[cid[i]].reshape(3, 3), pw.r[g_]*S); pw.live &= ~g_
                res.append(dict(coc=i + 1, dat_g=a.target, **q)); print(res[-1], flush=True); state, t0, ang0 = "index", t, ang
            else: state, t0 = "settle2", t
    elif state == "settle2":
        if t - t0 > .3: state, t0, ang0 = "index", t, ang
    frame()
    mujoco.mj_step(m, d)
    if a.cups == 3 and idx == 1 and state == "index" and t - t0 > len(entry)*.025 - 1e-6:      # quy dao 2 coc o ngo vao (cho Motion Study SolidCraft)
        entry.append([round(float(v), 5) for v in (t - t0, P.PUSH_U0 + d.qpos[jp]/S, *cup_xy(1), *d.xmat[cid[1]][2::3], *cup_xy(2), *d.xmat[cid[2]][2::3], degrees(d.qpos[m.joint("jw").qposadr[0]]))])     # t, con day, (tam day, truc) cua 2 coc, goc dia
    if state == "index": tq_w = max(tq_w, abs(d.actuator_force[0]))
    done = all(u_exit(i) > C.CHUTE_LX - 25 for i in range(a.cups))
    if done and state in ("index", "settle2") and t - t0 > TW: break
    if not np.isfinite(d.qpos).all() or d.warning[mujoco.mjtWarning.mjWARN_BADQACC].number: print("KHONG ON DINH", t); break
up = [float(d.xmat[c][8]) for c in cid]
summ = dict(coc_dung_thang_o_tram_rot=sum(ok_fill[:a.cups]), mu=a.mu, t=round(d.time + toff, 2), so_lan_quay=idx, vi_tri_tren_doc_ra_mm=[round(float(u_exit(i))) for i in range(a.cups)], nghieng_do=[round(degrees(np.arccos(min(1, u)))) for u in up],
            mo_men_dia_quay_Nm=round(tq_w*1e-7, 3), do_dinh=a.bo, dinh_luong=res)
if pw: summ["bot_vung_g"] = round(float(pw.ms[pw.spilled()].sum()), 2)
print(json.dumps(summ, ensure_ascii=False), flush=True)
if a.video: vid.close()
json.dump(dict(summary=summ, ev=ev, log=log, entry=entry), open(f"{OUT}/result_{'handling' if a.handling else 'full'}.json", "w"))
