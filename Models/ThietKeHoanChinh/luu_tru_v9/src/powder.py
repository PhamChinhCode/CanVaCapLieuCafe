"""Mo phong bot ca phe xay bang DEM (numba): moi vien cau dai dien mot cum bot, co ma sat, can lan va luc dinh.
Bien dang lay tu chinh chi tiet CAD (than, nap, pheu, truc vit). Don vi: mm, g, s."""
import os, numpy as np, trimesh, shapely
from numba import njit, prange
from scipy.ndimage import distance_transform_edt as edt
import params as C
BULK = .38e-3                                   # g/mm3: bot ca phe xay, do long
PACK = .58                                      # he so dien day cua vien cau
CUP_R, CUP_RI, CUP_Z0, CUP_FL = C.CUP_OD/2, C.CUP_OD/2 - C.CUP_WALL, C.FLOOR_TOP, C.CUP_FLOOR

# ------------------------------------------------------------ truong khoang cach co dau (duong = vung trong)
def _slices(mesh, axis, pos, gu, gv):
    """Mat cat dac cua luoi tam giac tai cac toa do pos doc truc axis -> mang bool (len(pos), gu, gv)."""
    o = [i for i in range(3) if i != axis]; U, V = np.meshgrid(gu, gv, indexing="ij"); R = np.zeros((len(pos), len(gu), len(gv)), bool)
    n = np.zeros(3); n[axis] = 1
    for k, p in enumerate(pos):
        if not mesh.bounds[0][axis] < p < mesh.bounds[1][axis]: continue
        s = mesh.section(plane_origin=n*p, plane_normal=n)
        if s is None: continue
        g = None
        for c in s.discrete:
            if len(c) < 4: continue
            q = shapely.Polygon(c[:, o]).buffer(0); g = q if g is None else g.symmetric_difference(q)
        if g is not None: shapely.prepare(g); R[k] = shapely.contains_xy(g, U, V)
    return R
def _sdf(solid, h): return ((edt(~solid) - edt(solid))*h - np.where(solid, -.5, .5)*h).astype(np.float32)

def geometry(d, h=.5, ha=.4):
    """d: thu muc chua body/cover/hopper/auger.stl. Ket qua duoc luu dem."""
    fs = [f"{d}/{n}.stl" for n in ("body", "cover", "hopper", "auger")]; cf = f"{d}/sdf.npz"
    if os.path.exists(cf) and os.path.getmtime(cf) > max(map(os.path.getmtime, fs)):
        z = np.load(cf); return tuple(z[k] for k in ("W", "wo", "wh", "A", "ao", "ah"))
    M = [trimesh.load(f) for f in fs]
    lo = np.array([-180., -54., CUP_Z0 - 2]); hi = np.array([-38., 54., M[2].bounds[1][2] + 1])
    gx, gy, gz = (np.arange(a + h/2, b, h) for a, b in zip(lo, hi))
    S = np.zeros((len(gz), len(gx), len(gy)), bool)
    for m in M[:3]: S |= _slices(m, 2, gz, gx, gy)
    S = S.transpose(1, 2, 0)
    X, Y = np.meshgrid(gx, gy, indexing="ij"); r = np.hypot(X + C.R_PITCH, Y)[:, :, None]; Z = gz[None, None]      # coc dang rot
    S |= (Z < CUP_Z0) | ((r < CUP_R) & (Z < C.CUP_TOP) & ((r > CUP_RI) | (Z < CUP_Z0 + CUP_FL)))
    S |= (X[:, :, None] < C.BEAR_X1) & (Z > C.BODY_BOT) & (Z < C.AX_Z + C.COVER_H - 9)                              # ho o do coi nhu kin
    W = _sdf(S, h)
    m = M[3]; alo = np.array([C.BEAR_X1 - 4, -21., -21.]); ahi = np.array([m.bounds[1][0] + 2, 21., 21.]); m.apply_translation([0, 0, -C.AX_Z])
    ax_, ay, az = (np.arange(a + ha/2, b, ha) for a, b in zip(alo, ahi))
    A = _sdf(_slices(m, 0, ax_, ay, az), ha)
    r = dict(W=W, wo=lo + h/2, wh=np.float64(h), A=A, ao=alo + ha/2, ah=np.float64(ha)); np.savez(cf, **r); return tuple(r.values())

# ------------------------------------------------------------ loi tinh
@njit(fastmath=True, inline="always")
def samp(G, ox, oy, oz, h, x, y, z):
    fx, fy, fz = (x-ox)/h, (y-oy)/h, (z-oz)/h
    nx, ny, nz = G.shape
    if not (0 <= fx < nx-1 and 0 <= fy < ny-1 and 0 <= fz < nz-1): return 99., 0., 0., 1.
    i, j, k = int(fx), int(fy), int(fz); a, b, c = fx-i, fy-j, fz-k
    g000, g001, g010, g011 = G[i, j, k], G[i, j, k+1], G[i, j+1, k], G[i, j+1, k+1]
    g100, g101, g110, g111 = G[i+1, j, k], G[i+1, j, k+1], G[i+1, j+1, k], G[i+1, j+1, k+1]
    p00, p01, p10, p11 = g000+(g100-g000)*a, g001+(g101-g001)*a, g010+(g110-g010)*a, g011+(g111-g011)*a
    q0, q1 = p00+(p10-p00)*b, p01+(p11-p01)*b
    gx = ((g100-g000)*(1-b)+(g110-g010)*b)*(1-c)+((g101-g001)*(1-b)+(g111-g011)*b)*c
    gy = (p10-p00)*(1-c)+(p11-p01)*c; gz = q1-q0
    L = (gx*gx+gy*gy+gz*gz)**.5+1e-9
    return q0+(q1-q0)*c, gx/L, gy/L, gz/L

@njit(parallel=True, fastmath=True)
def neigh(x, r, live, nl, sh, skin, lo, hi):
    n = len(x); cs = 2*r.max()+skin; nx, ny, nz = int((hi[0]-lo[0])/cs)+1, int((hi[1]-lo[1])/cs)+1, int((hi[2]-lo[2])/cs)+1
    head = np.full(nx*ny*nz, -1, np.int32); nxt = np.full(n, -1, np.int32); ci = np.zeros((n, 3), np.int32)
    for i in range(n):
        if not live[i]: continue
        a = min(max(int((x[i, 0]-lo[0])/cs), 0), nx-1); b = min(max(int((x[i, 1]-lo[1])/cs), 0), ny-1); c = min(max(int((x[i, 2]-lo[2])/cs), 0), nz-1)
        ci[i] = (a, b, c); k = (a*ny+b)*nz+c; nxt[i] = head[k]; head[k] = i
    M = nl.shape[1]; nl2 = np.full(nl.shape, -1, np.int32); sh2 = np.zeros_like(sh)
    for i in prange(n):
        if not live[i]: continue
        q = 0
        for a in range(max(ci[i, 0]-1, 0), min(ci[i, 0]+2, nx)):
            for b in range(max(ci[i, 1]-1, 0), min(ci[i, 1]+2, ny)):
                for c in range(max(ci[i, 2]-1, 0), min(ci[i, 2]+2, nz)):
                    j = head[(a*ny+b)*nz+c]
                    while j >= 0:
                        if j != i and q < M:
                            R = r[i]+r[j]+skin
                            if (x[i, 0]-x[j, 0])**2+(x[i, 1]-x[j, 1])**2+(x[i, 2]-x[j, 2])**2 < R*R:
                                nl2[i, q] = j
                                for s in range(M):
                                    if nl[i, s] == j: sh2[i, q, 0] = sh[i, s, 0]; sh2[i, q, 1] = sh[i, s, 1]; sh2[i, q, 2] = sh[i, s, 2]; break
                                    if nl[i, s] < 0: break
                                q += 1
                        j = nxt[j]
    return nl2, sh2

@njit(fastmath=True)
def force(i, x, v, w, r, ms, nl, sh, sw, sa, par, W, wo, wh, A, ao, ah, axz, cth, sth, om, dt, F, T):
    k, cn, mu, muw, mur, Fc, hc, g = par; kt = .6*k; tq = 0.
    xi, yi, zi = x[i, 0], x[i, 1], x[i, 2]; ri = r[i]; m = ms[i]
    fx, fy, fz, tx, ty, tz = 0., 0., -m*g, 0., 0., 0.
    for s in range(nl.shape[1]+2):
        if s < nl.shape[1]:                                            # vien - vien
            j = nl[i, s]
            if j < 0: continue
            nxx, nyy, nzz = x[j, 0]-xi, x[j, 1]-yi, x[j, 2]-zi; D = (nxx*nxx+nyy*nyy+nzz*nzz)**.5+1e-12; ov = ri+r[j]-D
            if ov < -hc: sh[i, s, 0] = 0.; sh[i, s, 1] = 0.; sh[i, s, 2] = 0.; continue
            nxx /= D; nyy /= D; nzz /= D; rj = r[j]; m_ = mu; fc = Fc
            ux = v[j, 0]-(w[j, 1]*nzz-w[j, 2]*nyy)*rj; uy = v[j, 1]-(w[j, 2]*nxx-w[j, 0]*nzz)*rj; uz = v[j, 2]-(w[j, 0]*nyy-w[j, 1]*nxx)*rj
            wx, wy, wz = w[i, 0]-w[j, 0], w[i, 1]-w[j, 1], w[i, 2]-w[j, 2]; h0, h1, h2 = sh[i, s, 0], sh[i, s, 1], sh[i, s, 2]
        elif s == nl.shape[1]:                                         # thanh co dinh
            p, gx, gy, gz = samp(W, wo[0], wo[1], wo[2], wh, xi, yi, zi); ov = ri-p
            if ov < -hc: sw[i, 0] = 0.; sw[i, 1] = 0.; sw[i, 2] = 0.; continue
            nxx, nyy, nzz = -gx, -gy, -gz; ux = uy = uz = 0.; wx, wy, wz = w[i, 0], w[i, 1], w[i, 2]; m_ = muw; fc = .5*Fc; h0, h1, h2 = sw[i, 0], sw[i, 1], sw[i, 2]
        else:                                                          # truc vit
            yr, zr = yi, zi-axz
            if yr*yr+zr*zr > 400.: continue
            p, gx, g1, g2 = samp(A, ao[0], ao[1], ao[2], ah, xi, cth*yr+sth*zr, -sth*yr+cth*zr); ov = ri-p
            if ov < -hc: sa[i, 0] = 0.; sa[i, 1] = 0.; sa[i, 2] = 0.; continue
            gy, gz = cth*g1-sth*g2, sth*g1+cth*g2; nxx, nyy, nzz = -gx, -gy, -gz
            cy, cz = yr+nyy*ri, zr+nzz*ri; ux = 0.; uy = -om*cz; uz = om*cy; wx, wy, wz = w[i, 0]-om, w[i, 1], w[i, 2]; m_ = muw; fc = .5*Fc; h0, h1, h2 = sa[i, 0], sa[i, 1], sa[i, 2]
        if ov <= 0:                                                    # chi con luc dinh, giam dan theo khe
            q = fc*(1+ov/hc); fx += q*nxx; fy += q*nyy; fz += q*nzz; h0 = h1 = h2 = 0.
        else:
            ux -= v[i, 0]+(w[i, 1]*nzz-w[i, 2]*nyy)*ri; uy -= v[i, 1]+(w[i, 2]*nxx-w[i, 0]*nzz)*ri; uz -= v[i, 2]+(w[i, 0]*nyy-w[i, 1]*nxx)*ri
            un = ux*nxx+uy*nyy+uz*nzz; fn = max(0., k*ov-cn*un); ux -= un*nxx; uy -= un*nyy; uz -= un*nzz
            h0 += ux*dt; h1 += uy*dt; h2 += uz*dt; q = h0*nxx+h1*nyy+h2*nzz; h0 -= q*nxx; h1 -= q*nyy; h2 -= q*nzz
            a0, a1, a2 = kt*h0+.5*cn*ux, kt*h1+.5*cn*uy, kt*h2+.5*cn*uz; L = (a0*a0+a1*a1+a2*a2)**.5; lim = m_*fn
            if L > lim:
                q = lim/(L+1e-12); a0 *= q; a1 *= q; a2 *= q; h0, h1, h2 = a0/kt, a1/kt, a2/kt
            q = fc-fn; px, py, pz = q*nxx+a0, q*nyy+a1, q*nzz+a2
            fx += px; fy += py; fz += pz
            tx += ri*(nyy*a2-nzz*a1); ty += ri*(nzz*a0-nxx*a2); tz += ri*(nxx*a1-nyy*a0)
            L = (wx*wx+wy*wy+wz*wz)**.5; q = mur*ri*fn/max(L, 20.); tx -= q*wx; ty -= q*wy; tz -= q*wz
            if s == nl.shape[1]+1: tq += -(cy*pz-cz*py)
        if s < nl.shape[1]: sh[i, s, 0] = h0; sh[i, s, 1] = h1; sh[i, s, 2] = h2
        elif s == nl.shape[1]: sw[i, 0] = h0; sw[i, 1] = h1; sw[i, 2] = h2
        else: sa[i, 0] = h0; sa[i, 1] = h1; sa[i, 2] = h2
    F[i, 0] = fx; F[i, 1] = fy; F[i, 2] = fz; T[i, 0] = tx; T[i, 1] = ty; T[i, 2] = tz
    return tq

@njit(parallel=True, fastmath=True)
def run(nst, dt, x, v, w, r, ms, live, nl, sh, sw, sa, par, W, wo, wh, A, ao, ah, axz, th, om, lo, hi, skin):
    """nst buoc; om: toc do vit (rad/s, quanh +x). Tra ve goc vit, mo men trung binh tren vit (g.mm2/s2)."""
    n = len(x); tqs = 0.
    x0 = x.copy(); first = True; F = np.zeros((n, 3)); T = np.zeros((n, 3))
    for st in range(nst):
        dm = 0.
        for i in prange(n):
            if live[i]: dm = max(dm, (x[i, 0]-x0[i, 0])**2+(x[i, 1]-x0[i, 1])**2+(x[i, 2]-x0[i, 2])**2)
        if first or 4*dm > skin*skin:
            a_, b_ = neigh(x, r, live, nl, sh, skin, lo, hi); nl[:] = a_; sh[:] = b_; x0[:] = x; first = False
        cth, sth = np.cos(th), np.sin(th); tq = 0.
        for i in prange(n):
            if live[i]: tq += force(i, x, v, w, r, ms, nl, sh, sw, sa, par, W, wo, wh, A, ao, ah, axz, cth, sth, om, dt, F, T)
        for i in prange(n):
            if not live[i]: continue
            I = .4*ms[i]*r[i]*r[i]
            for c in range(3):
                v[i, c] += F[i, c]/ms[i]*dt; w[i, c] += T[i, c]/I*dt; x[i, c] += v[i, c]*dt
        th += om*dt; tqs += tq
    return th, tqs/nst

class Powder:
    def __init__(s, geo, grams=70., d=3., bo=2., mu=.6, muw=.4, mur=.15, seed=0, dt=5e-5):
        s.W, s.wo, s.wh, s.A, s.ao, s.ah = geometry(geo) if isinstance(geo, str) else geo
        rng = np.random.default_rng(seed); rho = BULK/PACK; m0 = rho*np.pi/6*d**3; n = int(grams/m0); s.n, s.m0, s.dt, s.d = n, m0, dt, d
        s.r = d/2*rng.uniform(.88, 1.12, n); s.ms = rho*4/3*np.pi*s.r**3; s.ms *= grams/s.ms.sum()
        k = 5e4; s.par = (k, 2*.35*(k*m0/2)**.5, mu, muw, mur, bo*m0*9810, .06*d, 9810.)
        s.hi = s.wo + s.wh*np.array(s.W.shape); s.skin = .4*d; s.th = 0.; s.om = 0.; s.t = 0.; s.tq = 0.
        s.x = np.zeros((n, 3)); s.v = np.zeros((n, 3)); s.w = np.zeros((n, 3)); s.live = np.ones(n, np.bool_)
        s.nl = np.full((n, 30), -1, np.int32); s.sh = np.zeros((n, 30, 3)); s.sw = np.zeros((n, 3)); s.sa = np.zeros((n, 3)); s.rng = rng
    def fill(s):
        """Xep vien theo luoi trong co va long pheu, tu duoi len."""
        a = s.d*1.14; k = 0; xc, h0, zc, H = (C.IN_X0 + C.IN_X1)/2, C.IN_W/2, C.AX_Z + C.COVER_H + 2, C.HOP_H1
        for z in np.arange(C.AX_Z + C.MOUTH_Z1, zc + H + C.HOP_H2 - 4, a):
            h = h0 + (C.HOP_T/2 - h0)*np.clip((z - zc)/H, 0, 1); q = np.arange(-h, h, a)
            X, Y = np.meshgrid(xc + q, q); P = np.stack([X.ravel(), Y.ravel(), np.full(X.size, z)], 1); s.rng.shuffle(P)
            for p in P:
                if k < s.n and abs(p[0]-xc) + abs(p[1]) < 2*h - 8*(h > 25) and samp(s.W, *s.wo, s.wh, *p)[0] > .6*s.d: s.x[k] = p + s.rng.uniform(-.02, .02, 3)*s.d; k += 1
        s.x = s.x[s.rng.permutation(s.n)]                                      # xao de chia deu viec cho cac luong
        if k < s.n: raise ValueError(f"pheu chi chua duoc {k*s.m0:.0f} g")
    def step(s, T, om=0., acc=60.):
        """Chay T giay, toc do vit tien toi om voi gia toc gioi han."""
        for _ in range(max(1, round(T/1e-3))):
            s.om += np.clip(om - s.om, -acc*1e-3, acc*1e-3); ns = round(1e-3/s.dt)
            s.th, s.tq = run(ns, s.dt, s.x, s.v, s.w, s.r, s.ms, s.live, s.nl, s.sh, s.sw, s.sa, s.par, s.W, s.wo, s.wh, s.A, s.ao, s.ah, C.AX_Z, s.th, s.om, s.wo, s.hi, s.skin); s.t += 1e-3
    def hopper_mass(s): return float(s.ms[s.live & (s.x[:, 2] > C.BODY_BOT)].sum())          # tin hieu loadcell
    def in_cup(s): return s.live & (np.hypot(s.x[:, 0] + C.R_PITCH, s.x[:, 1]) < CUP_R - .5) & (s.x[:, 2] < C.CUP_TOP + 5)
    def spilled(s): return s.live & (s.x[:, 2] < C.CUP_TOP - 2) & ~s.in_cup()

def prime(p, rpm=60, tmax=8.):
    """Moi vit: quay toi khi bot ra cua xa."""
    while p.t < tmax and p.ms[p.in_cup()].sum() < 2: p.step(.02, -rpm*2*np.pi/60)
    t = p.t; p.step(.5); p.live &= ~p.in_cup(); return t

def dose(p, target=10., rpm=60., slow=.3, near=3., comp=.6, tmax=40., rev=.5, cb=None):
    """Mot lieu theo can: nhanh -> cham -> dung som 'comp' -> cho on dinh. 1,2 vong can khong giam thi lui rev vong."""
    w0 = f = wj = p.hopper_mass(); t0 = p.t; vt = vj = 0.; vk = None; lui = False; nrev = 0; tq = 0.; T = .01
    def tick(om, mode):
        nonlocal f, tq
        p.step(T, om); f += (p.hopper_mass() - f)*T/.08; tq = max(tq, abs(p.tq)*1e-9)
        if cb: cb(p, w0 - f, mode)
    while p.t - t0 < tmax:
        rem = target - (w0 - f)
        if rem <= comp: break
        sp = rpm if rem > near else rpm*slow; mode = "Rót nhanh" if rem > near else "Rót chậm"
        if wj - f > .15: wj, vj = f, vt
        if vk is None and vt - vj > 1.2: vk, lui = vt, True; nrev += 1
        if vk is not None:
            if lui and vt <= vk - rev: lui = False
            if not lui and vt >= vk: vj, vk = vt, None
            else: sp, mode = (-60 if lui else 60), "Đảo chiều chống kẹt"
        vt += sp/60*T; tick(-sp*2*np.pi/60, mode)
    ts = p.t - t0
    for _ in range(80): tick(0., "Cân ổn định")
    c = p.in_cup(); r = dict(trong_coc_g=round(float(p.ms[c].sum()), 2), can_bao_g=round(w0 - p.hopper_mass(), 2), thoi_gian_s=round(ts, 1), so_vong=round(vt, 1), dao_chieu=nrev, mo_men_Nm=round(tq, 3))
    return r

if __name__ == "__main__":
    import sys, json
    g, bo = sys.argv[1], float(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0; kg = float(sys.argv[4]) if len(sys.argv) > 4 else 70.
    p = Powder(g, grams=kg, bo=bo, seed=seed); p.fill(); p.step(.4); print(json.dumps(dict(dinh=bo, moi_s=round(prime(p), 1), con_g=round(p.hopper_mass(), 1))), flush=True)
    for k in range(3): print(k+1, dose(p), "vung", round(float(p.ms[p.spilled()].sum()), 2), flush=True); p.live &= ~p.in_cup()
