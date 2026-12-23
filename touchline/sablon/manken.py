# Touchline Vault – 3B yüzsüz manken (VAR / ofsayt sahneleri için)
# Kaynak model: kullanıcının yüklediği ZBrush gövdesi (assets/manken.npz, tek gövde, ~13.900 köşe, birim ≈ cm, ayak y=0, yüz +z).
# motor.py'ye dokunmaz; sadece TEAMS / JDESEN renklerini okur.
import os
import numpy as np
SHOULDER = (17.0, 131.0, -3.0)   # sağ omuz (sol = x aynası)
WRIST = (43.0, 101.0, 8.0)
ELBOW_T = 0.5
HEAD_C = np.array([0.0, 159.0, 0.3]); HEAD_R = np.array([8.3, 9.6, 9.0])
from numba import njit
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
_REST = None

def _smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

def rest_mesh():
    """Dinlenme pozundaki gövde: kafa yumurta biçimine getirilir (yüz yok), kol/bacak ağırlıkları hesaplanır."""
    global _REST
    if _REST is not None: return _REST
    d = np.load(os.path.join(HERE, "assets", "manken.npz"))
    V = d["V"].astype(np.float64).copy(); F = d["F"].astype(np.int64)
    # yüzsüz kafa: modelin kafası (göz/ağız delikleri var) atılır, yerine pürüzsüz elipsoid konur
    c = HEAD_C; R = HEAD_R
    jaw = (V[:, 1] > 145.5) & (V[:, 1] < 152)
    V[jaw, 2] = np.minimum(V[jaw, 2], 3.6 + (V[jaw, 1] - 145.5) * 0.15)
    hj = jaw & (V[:, 1] > 148.5); V[hj, 0] = np.clip(V[hj, 0], -6.2, 6.2)
    head_f = (V[F][:, :, 1] > 150.5).all(1)
    F = F[~head_f]
    nu, nv = 48, 28
    th = np.linspace(0, np.pi, nv); ph = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    E = np.stack([np.sin(TH) * np.sin(PH), np.cos(TH), np.sin(TH) * np.cos(PH)], -1).reshape(-1, 3) * R + c
    idx = np.arange(nv * nu).reshape(nv, nu); a = idx[:-1]; b = np.roll(idx[:-1], -1, 1); cc = idx[1:]; d2 = np.roll(idx[1:], -1, 1)
    EF = np.concatenate([np.stack([a, cc, b], -1).reshape(-1, 3), np.stack([b, cc, d2], -1).reshape(-1, 3)])
    T = E[EF]; nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); out = ((T.mean(1) - c) * nrm).sum(1) < 0
    EF[out] = EF[out][:, ::-1]
    n0 = len(V); V = np.concatenate([V, E]); F = np.concatenate([F, EF + n0])
    w = np.zeros(len(V)); w[n0:] = 1.0
    # kollar: omuz→bilek ekseni etrafındaki köşeler (+ el)
    side = np.sign(V[:, 0]); side[side == 0] = 1
    sh = np.stack([SHOULDER[0] * side, np.full(len(V), SHOULDER[1]), np.full(len(V), SHOULDER[2])], 1)
    wr = np.stack([WRIST[0] * side, np.full(len(V), WRIST[1]), np.full(len(V), WRIST[2])], 1)
    ax = (wr - sh); L = np.linalg.norm(ax, axis=1, keepdims=True); ax /= L
    rel = V - sh; t = (rel * ax).sum(1) / L[:, 0]
    dist = np.linalg.norm(rel - ax * (rel * ax).sum(1, keepdims=True), axis=1)
    w_arm = _smooth(8.5, 6.5, dist) * _smooth(-0.05, 0.08, t)
    w_arm = np.maximum(w_arm, ((np.abs(V[:, 0]) > 21.5) & (V[:, 1] > 76) & (V[:, 1] < 128)).astype(float))
    w_arm = np.maximum(w_arm, ((t > 0.85) & (dist < 16)).astype(float))
    w_fore = w_arm * _smooth(0.42, 0.58, t)
    w_arm[w > 0] = 0; w_fore[w > 0] = 0
    w_leg = _smooth(93.0, 80.0, V[:, 1]) * (1 - w_arm)
    w_shin = _smooth(52.0, 44.0, V[:, 1]) * (1 - w_arm)
    _REST = dict(V=V, F=F, side=side, w_arm=w_arm, w_fore=w_fore, w_leg=w_leg, w_shin=w_shin, t_arm=t, w_head=w)
    return _REST

def _rot(axis, deg):
    a = np.radians(deg); x, y, z = axis
    c, s = np.cos(a), np.sin(a); C = 1 - c
    return np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s], [y*x*C + z*s, c + y*y*C, y*z*C - x*s], [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])

def _about(P, piv, M): return (P - piv) @ M.T + piv

def pose(stride=0.0, arms=1.0, lean=6.0, phase=1.0):
    """Koşu pozu. stride: bacak açısı (derece), phase ±1 hangi bacağın önde olduğu. Döner: (pozlu V, kol maskesi)."""
    m = rest_mesh(); V = m["V"].copy(); side = m["side"]
    out = V.copy()
    for s in (-1, 1):
        sel = side == s
        P = V[sel]
        # kol: aşağı indir, dirsek bük, ileri/geri salla
        S = np.array([SHOULDER[0] * s, SHOULDER[1], SHOULDER[2]])
        Wr = np.array([WRIST[0] * s, WRIST[1], WRIST[2]])
        Mab = _rot((0, 0, 1), -30 * s)
        Pa = _about(P, S, Mab)
        elbow = _about((S + (Wr - S) * ELBOW_T)[None], S, Mab)[0]
        swing_a = -s * phase * stride * 1.2 * arms
        Pf = _about(Pa, elbow, _rot((1, 0, 0), -70 * arms))
        wf = m["w_fore"][sel][:, None]
        Pa = Pa * (1 - wf) + Pf * wf
        Pa = _about(Pa, S, _rot((1, 0, 0), swing_a))
        # bacak: kalçadan salla, arkadaki bacağın dizini bük
        swing_l = s * phase * stride
        knee = 40 if swing_l > 0 else 12
        Pk = _about(P, np.array([8.5 * s, 48, 0]), _rot((1, 0, 0), knee * min(1, abs(stride) / 18)))
        ws = m["w_shin"][sel][:, None]
        Pl = P * (1 - ws) + Pk * ws
        Pl = _about(Pl, np.array([8.5 * s, 90, 0]), _rot((1, 0, 0), swing_l))
        wa = m["w_arm"][sel][:, None]; wl = m["w_leg"][sel][:, None]
        out[sel] = P * (1 - wa - wl) + Pa * wa + Pl * wl
    out = _about(out, np.array([0, 0, 0.0]), _rot((1, 0, 0), -lean))
    out[:, 1] -= out[:, 1].min()
    return out

def place(P, x, z, yaw=90.0):
    """Mankeni sahaya koy: yaw=90 → yüzü +x (hücum yönü)."""
    return P @ _rot((0, 1, 0), yaw).T + np.array([x, 0, z])

# ---------------- forma ----------------
def kit_colors(rest, c1, c2, desen="plain", skin=(150, 155, 162)):
    """Piksel başına dinlenme koordinatlarından renk. rest: (...,3) + arm ağırlığı (...,)"""
    x, y, z, wa = rest[..., 0], rest[..., 1], rest[..., 2], rest[..., 3]
    col = np.empty(x.shape + (3,)); col[:] = skin
    c1 = np.array(c1, float); c2 = np.array(c2, float)
    arm = wa > 0.5
    torso = (~arm) & (y > 98) & (y < 146.5)
    sleeve = arm & (rest[..., 4] < 0.36)
    shorts = (~arm) & (y > 74) & (y <= 98)
    socks = (y > 9) & (y < 44) & (~arm)
    boots = (y <= 9) & (~arm)
    body = c1[None] * np.ones_like(col)
    if desen == "stripes":
        st = (np.floor((x + 100) / 4.6) % 2 == 1)
        body[st] = c2
        slv = c1
    elif desen == "halves":
        body[x < 0] = c2; slv = None
    elif desen == "sleeves":
        slv = c2
    else:
        slv = c1
    col[torso] = body[torso]
    if slv is None:
        col[sleeve & (x >= 0)] = c1; col[sleeve & (x < 0)] = c2
    else:
        col[sleeve] = slv
    collar = torso & (y > 143.8)
    col[collar] = c2 if desen != "halves" else (240, 240, 240)
    cuff = sleeve & (rest[..., 4] > 0.31)
    col[cuff] = c2 if desen != "sleeves" else c1
    sh_col = c2 if desen != "plain" else c2
    col[shorts] = sh_col
    col[socks] = c1
    col[(y > 38) & (y < 44) & (~arm)] = c2
    col[boots] = (22, 22, 26)
    return col

# ---------------- yazılım rasterleyici ----------------
@njit(cache=True)
def _raster(sx, sy, sz, F, W, H, zb, fid, b0, b1):
    for i in range(F.shape[0]):
        a, b, c = F[i, 0], F[i, 1], F[i, 2]
        if sz[a] <= 1 or sz[b] <= 1 or sz[c] <= 1: continue
        x0, y0, x1, y1, x2, y2 = sx[a], sy[a], sx[b], sy[b], sx[c], sy[c]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9: continue
        minx = max(int(min(x0, x1, x2)), 0); maxx = min(int(max(x0, x1, x2)) + 1, W - 1)
        miny = max(int(min(y0, y1, y2)), 0); maxy = min(int(max(y0, y1, y2)) + 1, H - 1)
        iz0, iz1, iz2 = 1.0 / sz[a], 1.0 / sz[b], 1.0 / sz[c]
        for py in range(miny, maxy + 1):
            for px in range(minx, maxx + 1):
                qx, qy = px + 0.5, py + 0.5
                w0 = ((x1 - qx) * (y2 - qy) - (x2 - qx) * (y1 - qy)) / area
                w1 = ((x2 - qx) * (y0 - qy) - (x0 - qx) * (y2 - qy)) / area
                w2 = 1.0 - w0 - w1
                if w0 < 0 or w1 < 0 or w2 < 0: continue
                iz = w0 * iz0 + w1 * iz1 + w2 * iz2
                z = 1.0 / iz
                if z < zb[py, px]:
                    zb[py, px] = z; fid[py, px] = i
                    b0[py, px] = w0 * iz0 * z; b1[py, px] = w1 * iz1 * z

class Camera:
    def __init__(self, eye, target, fov=30.0, W=1080, H=1920):
        self.eye = np.array(eye, float); f = np.array(target, float) - self.eye; f /= np.linalg.norm(f)
        r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
        self.R = np.stack([r, u, f]); self.W, self.H = W, H
        self.fl = 0.5 * H / np.tan(np.radians(fov) / 2)
    def project(self, P):
        q = (P - self.eye) @ self.R.T
        z = q[..., 2]
        return self.W / 2 + self.fl * q[..., 0] / z, self.H / 2 - self.fl * q[..., 1] / z, z
    def rays(self):
        ys, xs = np.mgrid[0:self.H, 0:self.W].astype(np.float64)
        d = np.stack([(xs + 0.5 - self.W / 2) / self.fl, -(ys + 0.5 - self.H / 2) / self.fl, np.ones_like(xs)], -1)
        return d @ self.R  # dünya yönleri (z=1 ölçekli)

def vertex_normals(V, F):
    T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)

def render(players, cam, pitch_fn=None, planes=(), ss=2):
    """players: [dict(V=pozlu+yerleştirilmiş köşeler, c1, c2, desen)]; planes: [(x, renk)] ofsayt düzlemleri.
    Döner: RGB PIL görüntü (cam.W x cam.H)."""
    m = rest_mesh()
    W, H = cam.W * ss, cam.H * ss
    C = Camera(cam.eye, cam.eye + cam.R[2], 1, W, H); C.R = cam.R; C.fl = cam.fl * ss
    Vs, Fs, attr, Ns, cols = [], [], [], [], []
    off = 0
    rest_attr = np.concatenate([m["V"], m["w_arm"][:, None], m["t_arm"][:, None]], 1)
    for k, p in enumerate(players):
        Nv = vertex_normals(p["V"], m["F"])
        hw = m["w_head"]; hm = hw > 0
        hc = p["V"][hw > 0.99].mean(0)
        ha = (p["V"][hm] - hc); ha /= np.linalg.norm(ha, axis=1, keepdims=True) + 1e-9
        Nv[hm] = Nv[hm] * (1 - hw[hm, None]) + ha * hw[hm, None]
        Nv /= np.linalg.norm(Nv, axis=1, keepdims=True) + 1e-9
        Vs.append(p["V"]); Fs.append(m["F"] + off); Ns.append(Nv)
        attr.append(np.concatenate([rest_attr, np.full((len(p["V"]), 1), k)], 1)); off += len(p["V"])
    V = np.concatenate(Vs); F = np.concatenate(Fs); N = np.concatenate(Ns); A = np.concatenate(attr)
    sx, sy, sz = C.project(V)
    zb = np.full((H, W), 1e18); fid = np.full((H, W), -1, np.int64)
    b0 = np.zeros((H, W)); b1 = np.zeros((H, W))
    _raster(sx, sy, sz, F, W, H, zb, fid, b0, b1)
    # zemin
    D = C.rays(); img = np.zeros((H, W, 3))
    tg = -C.eye[1] / np.where(D[..., 1] < -1e-6, D[..., 1], -1e-6)
    G = C.eye + D * tg[..., None]
    gdepth = tg  # z=1 ölçekli yönler → t = görüş derinliği
    img[:] = pitch_fn(G, D) if pitch_fn else (30, 90, 50)
    sky = D[..., 1] >= -1e-6
    img[sky] = (14, 40, 26)
    # gölgeler (yumuşak elips)
    for p in players:
        cx, cz = p["V"][:, 0].mean(), p["V"][:, 2].mean()
        r2 = ((G[..., 0] - cx) / 26) ** 2 + ((G[..., 2] - cz) / 18) ** 2
        img *= (1 - 0.45 * np.exp(-r2 * 2.2) * (~sky))[..., None]
    # ofsayt düzlemleri: zeminde çizgi
    for (px, col) in planes:
        line = (np.abs(G[..., 0] - px) < 1.6) & (~sky)
        img[line] = col
    # mankenler
    hit = fid >= 0
    f = fid[hit]; w0 = b0[hit]; w1 = b1[hit]; w2 = 1 - w0 - w1
    tri = F[f]
    nrm = N[tri[:, 0]] * w0[:, None] + N[tri[:, 1]] * w1[:, None] + N[tri[:, 2]] * w2[:, None]
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    ra = A[tri[:, 0]] * w0[:, None] + A[tri[:, 1]] * w1[:, None] + A[tri[:, 2]] * w2[:, None]
    pid = np.rint(A[tri[:, 0], 5]).astype(int)
    base = np.zeros((len(f), 3))
    for k, p in enumerate(players):
        s = pid == k
        base[s] = kit_colors(ra[s], p["c1"], p["c2"], p.get("desen", "plain"))
    view = -D[hit] / np.linalg.norm(D[hit], axis=1, keepdims=True)
    Lk = np.array([-0.45, 0.8, 0.55]); Lk /= np.linalg.norm(Lk)
    Lf = np.array([0.6, 0.3, -0.5]); Lf /= np.linalg.norm(Lf)
    dif = np.clip(nrm @ Lk, 0, 1) * 0.75 + np.clip(nrm @ Lf, 0, 1) * 0.22 + 0.28
    hv = (Lk + view); hv /= np.linalg.norm(hv, axis=1, keepdims=True)
    spec = np.clip((nrm * hv).sum(1), 0, 1) ** 40 * 0.35
    rim = (1 - np.clip((nrm * view).sum(1), 0, 1)) ** 3 * 0.35
    shade = base / 255 * dif[:, None] + spec[:, None] + rim[:, None] * np.array([0.75, 0.9, 1.0])
    img[hit] = np.clip(shade, 0, 1) * 255
    # yarı saydam dikey düzlemler (oyuncunun önündeyse üstüne biner)
    for (px, col) in planes:
        t = (px - C.eye[0]) / np.where(np.abs(D[..., 0]) > 1e-9, D[..., 0], 1e-9)
        P = C.eye + D * t[..., None]
        on = (t > 0) & (P[..., 1] >= 0) & (P[..., 1] < 195) & (np.abs(P[..., 2]) < 900)
        front = on & ((t < zb) | ~hit)
        a = 0.09
        img[front] = img[front] * (1 - a) + np.array(col) * a
    im = Image.fromarray(img.astype(np.uint8))
    return im.resize((cam.W, cam.H), Image.LANCZOS)

def front_x(Vp, rest=None):
    """Ofsayt için geçerli en ileri nokta (kollar/eller sayılmaz): hücum yönü +x."""
    m = rest_mesh()
    ok = m["w_arm"] < 0.5
    return Vp[ok, 0].max()
