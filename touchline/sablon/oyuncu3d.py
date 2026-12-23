# Touchline Vault – iskeletli 3B oyuncu / kaleci / hakem (VAR ve maç anı sahneleri için)
#
# Temel model: "neymar 3d free football model #free + animation", yazar Ltti....................Ttg,
# https://sketchfab.com/3d-models/neymar-3d-free-football-model-free-animation-abe6e9655ca24423ad3d34a7c773a765
# Lisans CC-BY-4.0: bu modeli kullanan her videonun açıklamasına kaynak satırı (KAYNAK_SATIRI) eklenmeli.
#
# Modelden yalnızca geometri, iskelet (Mixamo, 58 eklem), UV ve genel göz dokusu alınır. Orijinal dokulardaki
# gerçek yüz fotoğrafı, dövmeler, kulüp arması, sponsor ve marka logoları KULLANILMAZ: forma, ten, saç ve sakal
# her kişi için bu dosyada sıfırdan üretilir (assets/oyuncu3d.npz, build_asset ile bir kez oluşturulur).
#
# Kişi tanımı (Kisi): takım (motor.TEAMS adı), rol ("oyuncu" | "kaleci" | "hakem"), numara, isim (sırt),
# ten ("acik" | "bugday" | "esmer" | "koyu"), sac_renk ("siyah" | "kahve" | "sari" | "kizil" | "gri"),
# sac ("kisa" | "kazima" | "kel"), sakal ("yok" | "kirli" | "tam"), maske (True: siyah koruyucu yüz maskesi),
# forma renkleri isteğe bağlı elle (c1, c2, desen).
# Bu özellikler oyuncuyu temsil etmek içindir; gerçek yüz benzerliği değildir.
import os, io, json, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "assets", "oyuncu3d.npz")
SCALE = 55.0  # model birimi → cm (boy ≈ 173 cm)
KAYNAK_SATIRI = ('3B oyuncu modeli: "neymar 3d free football model #free + animation" – Ltti....................Ttg '
                 '(Sketchfab), CC BY 4.0, dokular ve formalar Touchline Vault tarafından değiştirildi.')

TEN = {"acik": (232, 196, 170), "bugday": (205, 160, 120), "esmer": (160, 112, 78), "koyu": (98, 64, 44)}
SAC_RENK = {"siyah": (24, 20, 18), "kahve": (70, 46, 30), "sari": (196, 160, 96), "kizil": (140, 64, 30), "gri": (150, 148, 144)}

# ======================= varlık (asset) üretimi: bir kez =======================
_CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def _trs(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    T = np.eye(4); T[:3, 3] = n.get('translation', [0, 0, 0])
    x, y, z, w = n.get('rotation', [0, 0, 0, 1])
    R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
    M = np.eye(4); M[:3, :3] = R @ np.diag(n.get('scale', [1, 1, 1])); return T @ M

def build_asset(glb_path, out=ASSET):
    """GLB'den iskelet + geometri + UV alır; dokulardan yalnız göz dokusu ve yüzün yumuşak gölge haritası (fotoğraf değil) saklanır."""
    b = open(glb_path, 'rb').read(); cl = struct.unpack('<I', b[12:16])[0]
    J = json.loads(b[20:20+cl]); off = 20 + cl; bl = struct.unpack('<I', b[off:off+4])[0]; BIN = b[off+8:off+8+bl]
    def acc(i):
        a = J['accessors'][i]; bv = J['bufferViews'][a['bufferView']]
        dt = np.dtype(_CT[a['componentType']]); n = _NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        st = bv.get('byteStride', 0) or dt.itemsize * n
        raw = np.frombuffer(BIN, dtype=np.uint8, count=st*(a['count']-1)+dt.itemsize*n, offset=o)
        arr = np.lib.stride_tricks.as_strided(raw, (a['count'], n*dt.itemsize), (st, 1)).copy().view(dt).reshape(a['count'], n)
        if a.get('normalized'): arr = arr.astype(np.float32) / np.iinfo(dt).max
        return arr
    def image(i):
        bv = J['bufferViews'][J['images'][i]['bufferView']]; o = bv.get('byteOffset', 0)
        return Image.open(io.BytesIO(BIN[o:o+bv['byteLength']])).convert('RGB')
    par = {}
    for i, n in enumerate(J['nodes']):
        for c in n.get('children', []): par[c] = i
    sk = J['skins'][0]; joints = sk['joints']; ibm = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    # dinlenme pozu = animasyonun ilk karesi (ayakta duruş)
    anim = {}
    for ch in J['animations'][0]['channels']:
        sm = J['animations'][0]['samplers'][ch['sampler']]
        anim[(ch['target']['node'], ch['target']['path'])] = acc(sm['output'])[0]
    def local(i):
        n = dict(J['nodes'][i])
        for p in ('translation', 'rotation', 'scale'):
            if (i, p) in anim: n[p] = list(anim[(i, p)])
        return _trs(n)
    def world(i):
        M = local(i)
        while i in par: i = par[i]; M = local(i) @ M
        return M
    jidx = {j: k for k, j in enumerate(joints)}
    parent = np.array([jidx.get(par.get(j, -1), -1) for j in joints])
    root_par = par[joints[0]]
    loc = np.stack([local(j) for j in joints]); rootW = world(root_par)
    names = [J['nodes'][j]['name'].split(':')[-1].rsplit('_', 1)[0] for j in joints]
    data = dict(ibm=ibm, loc=loc, parent=parent, rootW=rootW, names=np.array(names))
    keep = []
    for n in J['nodes']:
        if 'mesh' not in n: continue
        for p in J['meshes'][n['mesh']]['primitives']:
            nm = J['meshes'][n['mesh']]['name']
            if 'wire' in nm: continue  # küpe vb. aksesuar
            A = p['attributes']; k = len(keep)
            data[f'm{k}_P'] = acc(A['POSITION']).astype(np.float32); data[f'm{k}_UV'] = acc(A['TEXCOORD_0']).astype(np.float32)
            data[f'm{k}_J'] = acc(A['JOINTS_0']).astype(np.int16); data[f'm{k}_W'] = acc(A['WEIGHTS_0']).astype(np.float32)
            data[f'm{k}_F'] = acc(p['indices']).reshape(-1, 3).astype(np.int32)
            mat = J['materials'][p['material']]; tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
            keep.append((nm, J['textures'][tex]['source']))
    # rol sırası: 0 forma, 1 kollar, 2 bacaklar, 3 krampon, 4 kafa, 5-6 gözler
    data['n_mesh'] = len(keep)
    data['eye_tex'] = np.asarray(image(keep[5][1]).resize((256, 256), Image.LANCZOS))
    # yüz gölge haritası: orijinal yüz dokusunun yalnız kaba ışık-gölge oranı (kaş, göz kapağı, dudak kıvrımı), renk ve doku yok
    L = np.asarray(image(keep[4][1]).convert('L').resize((512, 512), Image.LANCZOS)).astype(np.float32) + 8
    big = np.asarray(Image.fromarray(L.astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))).astype(np.float32) + 8
    det = np.clip(L / big, 0.6, 1.2)
    det = np.asarray(Image.fromarray((det * 200).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) / 200
    data['face_detail'] = det.astype(np.float32)
    np.savez_compressed(out, **data)
    return out

# ======================= yükleme, iskelet, deri =======================
_A = None
def asset():
    global _A
    if _A is not None: return _A
    d = np.load(ASSET)
    A = dict(ibm=d['ibm'], loc=d['loc'], parent=d['parent'], rootW=d['rootW'], names=list(d['names']),
             eye_tex=d['eye_tex'], face_detail=d['face_detail'], meshes=[])
    for k in range(int(d['n_mesh'])):
        A['meshes'].append(dict(P=d[f'm{k}_P'].astype(np.float64), UV=d[f'm{k}_UV'].astype(np.float64), J=d[f'm{k}_J'].astype(np.int64),
                                W=d[f'm{k}_W'].astype(np.float64), F=d[f'm{k}_F'].astype(np.int64)))
    A['jid'] = {n: i for i, n in enumerate(A['names'])}
    rest = skin_mesh(A, {})
    for m, V in zip(A['meshes'], rest):
        m['R'] = V  # dinlenme pozunda cm cinsinden konum (boyama için)
        m['dom'] = m['J'][np.arange(len(m['J'])), m['W'].argmax(1)]
    A['rest_world'] = _world(A, {})
    _A = A
    return A

def _rotm(axis, deg):
    a = np.radians(deg); x, y, z = np.array(axis, float) / np.linalg.norm(axis); c, s = np.cos(a), np.sin(a); C = 1 - c
    return np.array([[c+x*x*C, x*y*C-z*s, x*z*C+y*s], [y*x*C+z*s, c+y*y*C, y*z*C-x*s], [z*x*C-y*s, z*y*C+x*s, c+z*z*C]])

def _world(A, rots):
    """rots: {eklem adı: 3x3 dünya ekseninde dönüş (dinlenme yönelimine göre)}"""
    n = len(A['names']); W = [None] * n
    rw = A.get('rest_world')
    for j in range(n):
        L = A['loc'][j].copy()
        nm = A['names'][j]
        if nm in rots and rw is not None:
            R0 = rw[j][:3, :3]; R0 = R0 / np.linalg.norm(R0, axis=0)
            O = np.eye(4); O[:3, :3] = R0.T @ rots[nm] @ R0
            L = L @ O
        p = A['parent'][j]
        W[j] = (W[p] if p >= 0 else A['rootW']) @ L
    return np.stack(W)

def skin_mesh(A, rots):
    S = _world(A, rots) @ A['ibm']
    out = []
    for m in A['meshes']:
        P = np.c_[m['P'], np.ones(len(m['P']))]
        M = (S[m['J']] * m['W'][:, :, None, None]).sum(1)
        out.append(np.einsum('nij,nj->ni', M, P)[:, :3] * SCALE)
    return out

# ======================= pozlar =======================
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def poz(tur="kos", adim=1.0, faz=1.0, egim=8.0):
    """Eklem dönüşleri (dünya ekseni, karakter +z'ye bakar). tur: 'kos' | 'dur' | 'sprint' | 'kayma' | 'kafa'."""
    r = {}
    def add(n, ax, d):
        R = _rotm(ax, d); r[n] = R @ r[n] if n in r else R
    s = faz
    if tur == "dur":
        add("LeftArm", Z, 8); add("RightArm", Z, -8)
        return r
    k = {"kos": 1.0, "sprint": 1.35}.get(tur, 1.0) * adim
    if tur in ("kos", "sprint"):
        add("Spine", X, egim * k * 0.6); add("Spine1", X, egim * k * 0.4)
        add("LeftUpLeg", X, -32 * s * k); add("RightUpLeg", X, 26 * s * k)
        add("LeftLeg", X, 20 * k if s > 0 else 70 * k); add("RightLeg", X, 70 * k if s > 0 else 20 * k)
        add("LeftFoot", X, -10 * s * k); add("RightFoot", X, 15 * s * k)
        add("LeftArm", Z, 10); add("RightArm", Z, -10)
        add("LeftArm", X, 34 * s * k); add("RightArm", X, -34 * s * k)
        add("LeftForeArm", X, -75); add("RightForeArm", X, -75)
        add("Head", X, -egim * k * 0.6)
    elif tur == "kayma":
        add("Hips", Z, 0); add("Spine", X, -25); add("LeftUpLeg", X, -80); add("LeftLeg", X, 10)
        add("RightUpLeg", X, -20); add("RightLeg", X, 80); add("LeftArm", Z, 60); add("RightArm", Z, -40)
    elif tur == "kafa":
        add("Spine", X, -12); add("Head", X, 15); add("LeftArm", Z, 55); add("RightArm", Z, -55)
        add("LeftUpLeg", X, -10); add("RightLeg", X, 35)
    return r

def oyuncu_mesh(rots, x=0.0, z=0.0, yaw=90.0, yukseklik=0.0):
    """Pozlanmış ve sahaya yerleştirilmiş köşeler (cm). yaw=90 → yüz +x (hücum yönü)."""
    A = asset(); Vs = skin_mesh(A, rots)
    ymin = min(v[:, 1].min() for v in Vs[:4])
    R = _rotm(Y, yaw)
    return [(v - np.array([0, ymin - yukseklik, 0])) @ R.T + np.array([x, 0, z]) for v in Vs]

KOL = ("Arm", "ForeArm", "Hand")
def ofsayt_x(Vs):
    """Ofsayt için en ileri geçerli nokta (+x): kollar ve eller sayılmaz."""
    A = asset(); best = -1e9
    for m, V in zip(A['meshes'], Vs):
        ok = np.array([not any(A['names'][j].replace("Left", "").replace("Right", "").startswith(KOL) for j in [d]) for d in m['dom']]) \
            if 'ok' not in m else m['ok']
        m['ok'] = ok
        if ok.any(): best = max(best, V[ok, 0].max())
    return best

# ======================= boyama (kişiye özel) =======================
# Model UV'leri sol/sağ aynalı olduğu için forma, saç ve sakal dokuya değil, her pikselin dinlenme pozundaki
# vücut konumuna göre boyanır (render sırasında).
def _sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def _hash3(P, scale, seed):
    q = np.floor(P / scale)
    h = np.sin(q[:, 0] * 127.1 + q[:, 1] * 311.7 + q[:, 2] * 74.7 + seed * 13.13) * 43758.5453
    return (h - np.floor(h)) * 2 - 1

def _font(size, bold=True):
    fd = os.path.join(os.path.dirname(HERE), "fonts")
    return ImageFont.truetype(os.path.join(fd, "Anton-Regular.ttf" if bold else "Inter-ExtraBold.otf"), size)

_YC = {}
def _yazi_img(text, size, w, h, stroke=0):
    key = (text, size, w, h, stroke)
    if key not in _YC:
        im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
        d.text((w / 2, h / 2), text, font=_font(size), fill=255, anchor="mm", stroke_width=stroke, stroke_fill=255)
        _YC[key] = np.asarray(im).astype(np.float32) / 255
    return _YC[key]

def _yazi_maske(text, x, y, cx, top, wcm, hcm, size, W, H, stroke=0):
    img = _yazi_img(text, size, W, H, stroke)
    u = ((cx - x) / wcm + 0.5) * W; v = ((top - y) / hcm) * H
    ok = (u >= 0) & (u < W - 1) & (v >= 0) & (v < H - 1)
    a = np.zeros(len(x)); a[ok] = img[v[ok].astype(int), u[ok].astype(int)]; return a

class Kisi:
    """Bir oyuncu / kaleci / hakem: renkler ve görünüm. paint() piksel başına renk döndürür."""
    def __init__(self, k):
        import motor as MO
        self.k = k; rol = self.rol = k.get("rol", "oyuncu")
        if rol == "hakem":
            c1, c2, desen = k.get("c1", (18, 18, 20)), k.get("c2", (235, 235, 235)), "plain"
        elif "c1" in k:
            c1, c2, desen = k["c1"], k["c2"], k.get("desen", "plain")
        else:
            c1, c2 = MO.TEAMS[k["takim"]]; desen = MO.JDESEN.get(k["takim"], "stripes")
            if rol == "kaleci": c1, c2, desen = k.get("kaleci_renk", (40, 170, 90)), (20, 20, 24), "plain"
        self.c1 = np.array(c1, float); self.c2 = np.array(c2, float); self.desen = desen
        lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
        # numara rengi: desenli formada beyaz (koyu kontur), düz formada ikinci renk
        self.num = np.array((245, 245, 240.)) if desen != "plain" else self.c2
        self.num_kontur = np.array((15, 15, 20.)) if desen != "plain" else None
        self.ten = np.array(TEN.get(k.get("ten", "bugday"), TEN["bugday"]), float)
        self.sac = np.array(SAC_RENK.get(k.get("sac_renk", "siyah")), float)
        self.seed = sum(ord(c) for c in json.dumps({a: str(b) for a, b in k.items()}, sort_keys=True)) % 997

    def paint(self, mi, P, N, nm, uv):
        A = asset(); x, y, z = P[:, 0], P[:, 1], P[:, 2]; n = len(P)
        if mi == 0: return self._forma(x, y, z, N, nm)
        if mi in (1, 2):
            col = np.tile(self.ten, (n, 1)) * (1 + 0.03 * _hash3(P, 1.6, self.seed))[:, None]
            if mi == 1 and self.rol == "kaleci":
                hand = np.char.find(nm, "Hand") >= 0; col[hand] = self.k.get("eldiven", (235, 235, 235))
            return col
        if mi == 3:
            col = np.tile(np.array(self.k.get("krampon", (26, 26, 30)), float), (n, 1))
            col[y < 1.2] = (200, 200, 200) if self.rol != "hakem" else (30, 30, 30); return col
        if mi == 4: return self._kafa(P, uv)
        T = A['eye_tex'].astype(float); th, tw = T.shape[:2]
        return T[np.clip((np.mod(uv[:, 1], 1) * th).astype(int), 0, th - 1), np.clip((np.mod(uv[:, 0], 1) * tw).astype(int), 0, tw - 1)]

    def _forma(self, x, y, z, N, nm):
        c1, c2, desen, rol = self.c1, self.c2, self.desen, self.rol
        sleeve = np.char.find(nm, "Arm") >= 0
        shoulder = np.char.find(nm, "Shoulder") >= 0
        leg = (np.char.find(nm, "Leg") >= 0) | (np.char.find(nm, "Foot") >= 0) | (np.char.find(nm, "Toe") >= 0)
        upleg = np.char.find(nm, "UpLeg") >= 0
        shorts = ((y < 101) & ~leg & ~sleeve) | (upleg & (y > 62))
        socks = leg & ~(upleg & (y > 62))
        shirt = ~shorts & ~socks
        col = np.tile(c1, (len(x), 1))
        if desen == "stripes":
            col[(np.floor((x + 100) / 4.8) % 2 == 1) & shirt & ~sleeve] = c2
        elif desen == "halves":
            col[shirt & (x < 0)] = c2
        elif desen == "sleeves":
            col[shirt & sleeve] = c2
        col[shirt & ~sleeve & (y > 145.3)] = c2 if desen != "halves" else (240, 240, 240)
        cuff = shirt & sleeve & (np.abs(x) > 26.5)
        col[cuff] = c2 if desen != "sleeves" else c1
        col[shorts] = c2 if rol != "hakem" else c1
        col[socks] = c1
        col[socks & (y > 40) & (y < 44)] = c2 if rol != "hakem" else (235, 235, 235)
        back = shirt & ~sleeve & ~shoulder & (N[:, 2] < -0.3)
        k = self.k
        for text, top, wcm, hcm, size, W, H in ([(str(k["numara"]), 133, 26, 21, 300, 400, 320)] if k.get("numara") is not None else []) + \
                ([(k["isim"].replace("i", "İ").replace("ı", "I").upper(), 141, 30, 4.2, 90, 900, 126)] if k.get("isim") else []):
            if self.num_kontur is not None:
                a = _yazi_maske(text, x, y, 0.0, top, wcm, hcm, size, W, H, stroke=max(3, size // 22)) * back
                col = col * (1 - a[:, None]) + self.num_kontur * a[:, None]
            a = _yazi_maske(text, x, y, 0.0, top, wcm, hcm, size, W, H) * back
            col = col * (1 - a[:, None]) + self.num * a[:, None]
        # küçük göğüs numarası
        if k.get("numara") is not None:
            front = shirt & ~sleeve & (N[:, 2] > 0.3)
            a = _yazi_maske(str(k["numara"]), -x, y, 9.0, 133, 8, 7, 300, 400, 340) * front
            col = col * (1 - a[:, None]) + self.num * a[:, None]
        P = np.stack([x, y, z], 1)
        return col * (1 + 0.025 * _hash3(P, 0.8, self.seed))[:, None]

    def sac_yogunluk(self, P):
        """Kafa yüzeyinde saç yoğunluğu (0..1); boyama ve saç hacmi için."""
        stil = self.k.get("sac", "kisa")
        if stil == "kel": return np.zeros(len(P))
        hc = np.array([-2.3, 160.0, 1.5]); rel = P - hc; y = P[:, 1]
        phi = np.arctan2(rel[:, 0], rel[:, 2])
        yh = 157.8 + 7.3 * np.cos(phi) + 0.9 * np.exp(-((np.abs(phi) - 0.55) / 0.22) ** 2)   # şakaklarda hafif geri çekilme
        yh = yh + 0.12 * _hash3(P, 0.3, self.seed + 7)
        ear = _sm(8.4, 9.2, np.abs(rel[:, 0])) * (1 - _sm(162.5, 164.0, y))
        edge = _sm(yh - 0.3, yh + 0.9, y) * _sm(149.5, 151.0, y) * (1 - ear)
        if stil == "kazima":
            top = np.maximum(1 - _sm(0.9, 1.3, np.abs(phi)), _sm(165.0, 167.0, y))
            return edge * (top + (1 - top) * (0.3 + 0.7 * _sm(yh + 2.5, yh + 5.0, y)))
        return edge * 0.95

    def sac_kalinlik(self):
        return {"kisa": 0.55, "kazima": 0.7, "kel": 0.0}.get(self.k.get("sac", "kisa"), 0.55)

    def _kafa(self, P, uv):
        A = asset(); k = self.k
        hc = np.array([-2.3, 160.0, 1.5]); rel = P - hc; y = P[:, 1]
        det = A['face_detail']; th, tw = det.shape
        d = det[np.clip((np.mod(uv[:, 1], 1) * th).astype(int), 0, th - 1), np.clip((np.mod(uv[:, 0], 1) * tw).astype(int), 0, tw - 1)]
        fm = _sm(1.0, 4.0, rel[:, 2]) * _sm(149, 152, y) * (1 - _sm(164.5, 167.5, y)) * (1 - _sm(7.0, 9.0, np.abs(rel[:, 0])))
        col = np.tile(self.ten, (len(P), 1)) * (1 + (d - 1) * 0.9 * fm)[:, None]
        col *= (1 + 0.025 * _hash3(P, 0.5, self.seed))[:, None]
        lips = _sm(150.9, 151.6, y) * (1 - _sm(153.8, 154.5, y)) * (1 - _sm(2.2, 3.0, np.abs(rel[:, 0]))) * _sm(7.8, 8.8, rel[:, 2])
        col *= (1 - lips[:, None] * np.array([0.06, 0.2, 0.22]))
        ear = _sm(8.4, 9.2, np.abs(rel[:, 0])) * (1 - _sm(162.5, 164.0, y))
        dens = self.sac_yogunluk(P)
        if dens.any():
            streak = _hash3(P * np.array([1.0, 0.25, 1.0]), 0.22, self.seed + 1)
            root = 0.75 + 0.25 * _sm(0.0, 1.0, dens)
            hcol = self.sac[None] * (root * (1 + 0.16 * streak))[:, None]
            col = col * (1 - dens[:, None]) + hcol * dens[:, None]
        if k.get("maske"):   # siyah koruyucu yüz maskesi (göz delikleri açık, arkadan bant)
            front = _sm(2.0, 4.0, rel[:, 2])
            low = 156.9 + 1.2 * _sm(3.0, 7.0, np.abs(rel[:, 0]))        # yanaklarda yukarı kıvrılan alt kenar
            m = front * _sm(low - 0.3, low + 0.3, y) * (1 - _sm(162.9, 163.5, y)) * (1 - _sm(7.0, 7.6, np.abs(rel[:, 0])))
            band = _sm(160.4, 160.7, y) * (1 - _sm(161.8, 162.1, y)) * (1 - front)
            nose = (1 - _sm(1.5, 2.1, np.abs(rel[:, 0]))) * _sm(155.0, 155.6, y) * _sm(9.0, 10.5, rel[:, 2])
            m = np.clip(np.maximum.reduce([m, band, nose]), 0, 1)
            mc = np.array(k.get("maske_renk", (18, 18, 20)), float)
            col = col * (1 - m[:, None]) + mc * m[:, None]
        sak = k.get("sakal", "yok")
        if sak != "yok":
            m = _sm(146.3, 147.5, y) * (1 - _sm(155.0, 156.4, y)) * _sm(-3.5, -1.5, rel[:, 2]) * (1 - ear)
            m *= 1 - (1 - _sm(149.5, 151.0, y)) * (1 - _sm(3.5, 5.5, rel[:, 2]))          # boyun
            m *= 1 - lips
            m *= 1 - _sm(154.0, 154.6, y) * (1 - _sm(1.0, 1.8, np.abs(rel[:, 0]))) * _sm(10.0, 11.0, rel[:, 2])
            dens = (0.42 if sak == "kirli" else 0.88) * m * (1 + 0.2 * _hash3(P, 0.3, self.seed + 2))
            dens = np.clip(dens, 0, 1)
            col = col * (1 - dens[:, None]) + self.sac[None] * dens[:, None]
        return col

# ======================= çizim =======================
def render(kisiler, cam, pitch_fn=None, planes=(), ss=2, plane_h=195, plane_a=0.09):
    """kisiler: [dict(Vs=oyuncu_mesh(...), kisi=Kisi({...}))]. Döner: RGB PIL."""
    from manken import Camera, _raster, vertex_normals
    A = asset()
    W, H = cam.W * ss, cam.H * ss
    C = Camera(cam.eye, cam.eye + cam.R[2], 1, W, H); C.R = cam.R; C.fl = cam.fl * ss
    Vl, Fl, UVl, Nl, Ml = [], [], [], [], []; off = 0; parts = []
    for pi, p in enumerate(kisiler):
        for mi, (m, V) in enumerate(zip(A['meshes'], p['Vs'])):
            if mi == 4 and p['kisi'].sac_kalinlik() > 0:   # saça hafif hacim: kafa yüzeyini normal yönünde it
                d = p['kisi'].sac_yogunluk(m['R'])
                V = V + vertex_normals(V, m['F']) * (p['kisi'].sac_kalinlik() * np.clip(d * 1.3, 0, 1))[:, None]
            Vl.append(V); Fl.append(m['F'] + off); UVl.append(m['UV']); Nl.append(vertex_normals(V, m['F']))
            Ml.append(np.full(len(V), len(parts))); parts.append((p['kisi'], mi, off)); off += len(V)
    V = np.concatenate(Vl); F = np.concatenate(Fl); UV = np.concatenate(UVl); N = np.concatenate(Nl); MID = np.concatenate(Ml)
    RP = np.concatenate([A['meshes'][mi]['R'] for (_, mi, _) in parts])
    RN = np.concatenate([A['meshes'][mi].setdefault('RN', vertex_normals(A['meshes'][mi]['R'], A['meshes'][mi]['F'])) for (_, mi, _) in parts])
    DOM = np.concatenate([A['meshes'][mi]['dom'] for (_, mi, _) in parts])
    sx, sy, sz = C.project(V)
    zb = np.full((H, W), 1e18); fid = np.full((H, W), -1, np.int64); b0 = np.zeros((H, W)); b1 = np.zeros((H, W))
    _raster(sx, sy, sz, F, W, H, zb, fid, b0, b1)
    D = C.rays(); img = np.zeros((H, W, 3))
    tg = -C.eye[1] / np.where(D[..., 1] < -1e-6, D[..., 1], -1e-6)
    G = C.eye + D * tg[..., None]
    img[:] = pitch_fn(G, D) if pitch_fn else (30, 90, 50)
    sky = D[..., 1] >= -1e-6; img[sky] = (14, 40, 26)
    for p in kisiler:
        Vb = np.concatenate(p['Vs'][:4]); cx, cz = Vb[:, 0].mean(), Vb[:, 2].mean()
        r2 = ((G[..., 0] - cx) / 30) ** 2 + ((G[..., 2] - cz) / 20) ** 2
        img *= (1 - 0.45 * np.exp(-r2 * 2.0) * (~sky))[..., None]
    for (px, col) in planes:
        img[(np.abs(G[..., 0] - px) < 1.6) & (~sky)] = col
    hit = fid >= 0; f = fid[hit]; w0 = b0[hit]; w1 = b1[hit]; w2 = 1 - w0 - w1; tri = F[f]
    uv = UV[tri[:, 0]] * w0[:, None] + UV[tri[:, 1]] * w1[:, None] + UV[tri[:, 2]] * w2[:, None]
    nrm = N[tri[:, 0]] * w0[:, None] + N[tri[:, 1]] * w1[:, None] + N[tri[:, 2]] * w2[:, None]
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    view = -D[hit] / np.linalg.norm(D[hit], axis=1, keepdims=True)
    nrm *= np.where((nrm * view).sum(1) < 0, -1.0, 1.0)[:, None]
    mm = MID[tri[:, 0]]; base = np.zeros((len(f), 3))
    rp = RP[tri[:, 0]] * w0[:, None] + RP[tri[:, 1]] * w1[:, None] + RP[tri[:, 2]] * w2[:, None]
    rn = RN[tri[:, 0]] * w0[:, None] + RN[tri[:, 1]] * w1[:, None] + RN[tri[:, 2]] * w2[:, None]
    rn /= np.linalg.norm(rn, axis=1, keepdims=True) + 1e-9
    names = np.array(A['names']).astype(str)
    for t in np.unique(mm):
        s = mm == t; kisi, mi, _ = parts[t]
        base[s] = kisi.paint(mi, rp[s], rn[s], names[DOM[tri[s, 0]]], uv[s])
    Lk = np.array([-0.45, 0.8, 0.55]); Lk /= np.linalg.norm(Lk); Lf = np.array([0.6, 0.3, -0.5]); Lf /= np.linalg.norm(Lf)
    dif = np.clip(nrm @ Lk, 0, 1) * 0.72 + np.clip(nrm @ Lf, 0, 1) * 0.2 + 0.3
    hv = Lk + view; hv /= np.linalg.norm(hv, axis=1, keepdims=True)
    spec = np.clip((nrm * hv).sum(1), 0, 1) ** 30 * 0.12
    rim = (1 - np.clip((nrm * view).sum(1), 0, 1)) ** 3 * 0.18
    img[hit] = np.clip(base / 255 * dif[:, None] + spec[:, None] + rim[:, None] * np.array([0.8, 0.9, 1.0]), 0, 1) * 255
    for (px, col) in planes:
        t = (px - C.eye[0]) / np.where(np.abs(D[..., 0]) > 1e-9, D[..., 0], 1e-9)
        Pp = C.eye + D * t[..., None]
        on = (t > 0) & (Pp[..., 1] >= 0) & (Pp[..., 1] < plane_h) & (np.abs(Pp[..., 2]) < 900)
        front = on & ((t < zb) | ~hit)
        img[front] = img[front] * (1 - plane_a) + np.array(col) * plane_a
    return Image.fromarray(img.astype(np.uint8)).resize((cam.W, cam.H), Image.LANCZOS)
