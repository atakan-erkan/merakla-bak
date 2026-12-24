# Touchline Vault – iskeletli 3B oyuncu / kaleci / hakem (VAR ve maç anı sahneleri için)
#
# Gövde: "Male Body" – Alexander Antipov, https://sketchfab.com/3d-models/male-body-15a422001834483c9750ce6117d59cc1
# İskelet ve deri ağırlıkları: "neymar 3d free football model #free + animation" – Ltti....................Ttg,
# https://sketchfab.com/3d-models/neymar-3d-free-football-model-free-animation-abe6e9655ca24423ad3d34a7c773a765
# İkisi de CC-BY-4.0: bu modülü kullanan her videonun açıklamasına kaynak_satiri() eklenmeli.
#
# assets/oyuncu3d.npz = Male Body + aktarılmış Mixamo iskeleti (build_asset_govde ile kurulur; kafa işaret noktaları
# LM_MALE içinde, değişirse varlığı yeniden kur). assets/iskelet_neymar.npz yalnız iskelet kaynağıdır: içinde gerçek
# yüz fotoğrafı, dövme, arma ya da marka logosu yoktur. Forma, numara, ten, saç, sakal ve göz piksel başına,
# vücut konumuna göre boyanır.
#
# Kişi tanımı (Kisi): takım (motor.TEAMS adı), rol ("oyuncu" | "kaleci" | "hakem"), numara, isim (sırt),
# ten ("acik" | "bugday" | "esmer" | "koyu"), sac_renk ("siyah" | "kahve" | "sari" | "kizil" | "gri"),
# sac ("kisa" | "kazima" | "kel"), sakal ("yok" | "kirli" | "tam"), maske (True: siyah koruyucu yüz maskesi),
# forma renkleri isteğe bağlı elle (c1, c2, desen).
# Varsayılan görünüm "manken": VAR grafiklerindeki gibi gri ten, kel, kimliksiz yüz; ten/saç/sakal/göz seçenekleri
# yalnız gorunum="kisi" verilirse kullanılır. Gerçek yüz benzerliği yapılmaz.
import os, io, json, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "assets", "oyuncu3d.npz")          # kullanılan gövde (Male Body + aktarılmış iskelet)
DONOR = os.path.join(HERE, "assets", "iskelet_neymar.npz")    # iskelet ve deri ağırlıkları kaynağı
SCALE = 55.0  # model birimi → cm (boy ≈ 173 cm)
KAYNAK_SATIRI = ('3B oyuncu modeli: "neymar 3d free football model #free + animation" – Ltti....................Ttg '
                 '(Sketchfab), CC BY 4.0, dokular ve formalar Touchline Vault tarafından değiştirildi.')

MANKEN_GRI = (168, 170, 172)
TEN = {"acik": (232, 196, 170), "bugday": (205, 160, 120), "esmer": (160, 112, 78), "koyu": (98, 64, 44)}
SAC_RENK = {"siyah": (24, 20, 18), "kahve": (70, 46, 30), "sari": (196, 160, 96), "kizil": (140, 64, 30), "gri": (150, 148, 144)}

# Kafa işaret noktaları (cm, dinlenme pozu): saç çizgisi, kulak, dudak, sakal, maske, göz.
LM_NEYMAR = dict(hc=(-2.3, 160.0, 1.5), hair=(157.8, 7.3), hair_min=149.5, ear=(8.4, 9.2, 162.5, 164.0),
                 lips=(150.9, 151.6, 153.8, 154.5, 2.2, 3.0, 7.8, 8.8), beard=(146.3, 147.5, 155.0, 156.4),
                 neck=(149.5, 151.0, 3.5, 5.5), nosecut=(154.0, 154.6, 1.0, 1.8, 10.0, 11.0),
                 mask=(156.9, 162.9, 163.5, 7.0, 7.6, 160.4, 162.1, 155.0, 155.6, 9.0, 10.5),
                 kazima_top=(165.0, 167.0), face=(149, 152, 164.5, 167.5, 7.0, 9.0), eyes=None)
def lm():
    A = asset(); return A.get('lm') or LM_NEYMAR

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

LM_MALE = dict(hc=(0.0, 161.0, 0.5), hair=(159.4, 7.0), hair_min=151.5, ear=(7.7, 8.5, 163.5, 165.0),
               lips=(154.8, 155.3, 156.6, 157.1, 2.6, 3.4, 8.7, 9.6), beard=(149.5, 150.5, 158.0, 159.2),
               neck=(151.5, 152.8, 4.0, 6.0), nosecut=(157.4, 158.0, 1.6, 2.4, 10.3, 11.3),
               mask=(160.3, 165.0, 165.6, 7.0, 7.6, 162.3, 163.8, 158.6, 159.2, 10.0, 11.5),
               kazima_top=(166.5, 168.5), face=None,
               eyes=dict(c=(2.85, 162.7), rx=1.3, ry=0.62, zmin=7.0, iris=0.48, pupil=0.2))
KAYNAK_MALE = ('3B oyuncu modelleri: "Male Body" – Alexander Antipov (Sketchfab) ve iskelet için "neymar 3d free '
               'football model #free + animation" – Ltti....................Ttg (Sketchfab), ikisi de CC BY 4.0; '
               'Touchline Vault tarafından birleştirildi, formalar ve görünüm değiştirildi.')

def build_asset_govde(glb_path, donor=DONOR, out=ASSET, landmarks=LM_MALE, kaynak=KAYNAK_MALE):
    """İskeletsiz bir gövdeye (GLB) iskelet kaynağının Mixamo iskeletini ve deri ağırlıklarını aktarır.
    Gövde iskelet boyuna ölçeklenir, iskelet gövdenin duruşuna (A-poz) getirilir, her köşe en yakın kaynak
    köşelerin ağırlıklarını ve bölgesini (forma/kol/bacak/krampon/kafa) alır."""
    from scipy.spatial import cKDTree
    b = open(glb_path, 'rb').read(); cl = struct.unpack('<I', b[12:16])[0]
    J = json.loads(b[20:20+cl]); off = 20 + cl; bl = struct.unpack('<I', b[off:off+4])[0]; BIN = b[off+8:off+8+bl]
    def acc(i):
        a = J['accessors'][i]; bv = J['bufferViews'][a['bufferView']]
        dt = np.dtype(_CT[a['componentType']]); n = _NC[a['type']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        st = bv.get('byteStride', 0) or dt.itemsize * n
        raw = np.frombuffer(BIN, dtype=np.uint8, count=st*(a['count']-1)+dt.itemsize*n, offset=o)
        return np.lib.stride_tricks.as_strided(raw, (a['count'], n*dt.itemsize), (st, 1)).copy().view(dt).reshape(a['count'], n)
    par = {}
    for i, n in enumerate(J['nodes']):
        for c in n.get('children', []): par[c] = i
    Ps, Fs, off_v = [], [], 0
    for i, n in enumerate(J['nodes']):
        if 'mesh' not in n: continue
        M = _trs(n); j = i
        while j in par: j = par[j]; M = _trs(J['nodes'][j]) @ M
        for p in J['meshes'][n['mesh']]['primitives']:
            P = acc(p['attributes']['POSITION']).astype(float); P = (np.c_[P, np.ones(len(P))] @ M.T)[:, :3]
            Ps.append(P); Fs.append(acc(p['indices']).reshape(-1, 3).astype(np.int64) + off_v); off_v += len(P)
    P = np.concatenate(Ps); F = np.concatenate(Fs)
    # dikiş köşelerini birleştir (yumuşak normaller için)
    q = np.round(P / (np.ptp(P[:, 1]) * 1e-5)).astype(np.int64); u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel()
    V = np.zeros((len(u), 3)); np.add.at(V, inv, P); V /= np.bincount(inv)[:, None]; F = inv[F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    D = _load(donor)
    dv = skin_mesh(D, {}); dall = np.concatenate(dv[:5])
    V = (V - np.array([0, V[:, 1].min(), 0])) * (dall[:, 1].max() / np.ptp(V[:, 1]))   # gövde boyu = iskelet kaynağının boyu
    V[:, 0] -= V[:, 0].mean() if abs(V[:, 0].mean()) > 0.5 else 0.0
    tor = lambda Q: Q[(Q[:, 1] > 100) & (Q[:, 1] < 140) & (np.abs(Q[:, 0]) < 15)].mean(0)
    sh = tor(V) - tor(dall); sh[1] = 0          # iskeleti gövdeye kaydır (gövde ölçüleri sabit kalsın)
    T = np.eye(4); T[:3, 3] = sh / SCALE; D['rootW'] = T @ D['rootW']; D['rest_world'] = _world(dict(D, rest_world=None), {})
    # iskeleti gövdenin duruşuna getir: kol ve bacak açıları
    def ang(Q, side, y0, y1, xmin):
        m = (np.sign(Q[:, 0]) == side) & (Q[:, 1] > y0) & (Q[:, 1] < y1) & (np.abs(Q[:, 0]) > xmin)
        return Q[m].mean(0)
    rots = {}
    W0 = D['rest_world']
    jp = lambda nm, W: W[D['names'].index(nm)][:3, 3] * SCALE
    for side, nm, hand in ((1, "LeftArm", "LeftHand"), (-1, "RightArm", "RightHand")):
        if np.sign(jp(nm, W0)[0]) != side: side = -side
        sp = jp(nm, W0); hp = jp(hand, W0)
        tgt = ang(V, side, 80, 100, abs(sp[0]) + 8)
        a0 = np.degrees(np.arctan2(hp[0] - sp[0], sp[1] - hp[1])); a1 = np.degrees(np.arctan2(tgt[0] - sp[0], sp[1] - tgt[1]))
        rots[nm] = _rotm(Z, a1 - a0)
    for nm, foot in (("LeftUpLeg", "LeftFoot"), ("RightUpLeg", "RightFoot")):
        hp = jp(nm, W0); fp = jp(foot, W0); side = np.sign(fp[0])
        tgt = ang(V, side, 5, 15, 2)
        a0 = np.degrees(np.arctan2(fp[0] - hp[0], hp[1] - fp[1])); a1 = np.degrees(np.arctan2(tgt[0] - hp[0], hp[1] - tgt[1]))
        rots[nm] = _rotm(Z, a1 - a0)
    Wm = _world(D, rots)
    dv = skin_mesh(D, rots)
    src = np.concatenate(dv[:5])
    nj = len(D['names']); dense_src = []
    for m in D['meshes'][:5]:
        d = np.zeros((len(m['P']), nj)); np.add.at(d, (np.repeat(np.arange(len(m['P'])), 4), m['J'].ravel()), m['W'].ravel()); dense_src.append(d)
    dense_src = np.concatenate(dense_src)
    tree = cKDTree(src); dist, idx = tree.query(V, k=8)
    w = 1 / (dist + 0.4) ** 2; w /= w.sum(1, keepdims=True)
    dense = (dense_src[idx] * w[:, :, None]).sum(1)
    # simetri: iskelet (Left* = +x tarafı esas) ve -x köşelerinin ağırlıkları aynadan
    names = list(D['names']); mir = np.array([names.index(n.replace("Left", "#").replace("Right", "Left").replace("#", "Right"))
                                              if ("Left" in n or "Right" in n) else i for i, n in enumerate(names)])
    lside = 1.0 if Wm[names.index("LeftArm")][0, 3] > 0 else -1.0
    Mx = np.diag([-1.0, 1, 1, 1])
    for i, n in enumerate(names):
        src_side = "Left" if lside > 0 else "Right"
        if (("Right" in n) and lside > 0) or (("Left" in n) and lside < 0):
            Wm[i] = Mx @ Wm[mir[i]] @ Mx
        elif "Left" not in n and "Right" not in n:
            Wm[i][0, 3] = 0.0
    mt = cKDTree(V * np.array([-1, 1, 1])); _, mv = mt.query(V)
    neg = V[:, 0] * lside < 0
    dense[neg] = dense[mv[neg]][:, mir]
    top = np.argsort(-dense, 1)[:, :4]; tw = np.take_along_axis(dense, top, 1); tw /= tw.sum(1, keepdims=True)
    # bölgeler: eklem ve ölçü kuralları (0 forma, 1 kol teni, 2 bacak teni, 3 krampon, 4 kafa)
    dn = np.array([names[j].replace("Left", "").replace("Right", "") for j in top[:, 0]])
    jpos = lambda n: Wm[names.index(n)][:3, 3] * SCALE
    vrole = np.zeros(len(V), int)
    sh_ = np.where((V[:, 0] * lside >= 0)[:, None], jpos("LeftArm"), jpos("RightArm"))
    el_ = np.where((V[:, 0] * lside >= 0)[:, None], jpos("LeftForeArm"), jpos("RightForeArm"))
    ax_ = el_ - sh_; tt = ((V - sh_) * ax_).sum(1) / (ax_ * ax_).sum(1)
    KOL_SONU = 0.55
    isarm = np.char.startswith(dn, "Arm") | np.char.startswith(dn, "ForeArm") | np.char.startswith(dn, "Hand")
    vrole[isarm & ((tt > KOL_SONU) | ~np.char.startswith(dn, "Arm"))] = 1
    kne = jpos("LeftLeg")[1]
    vrole[np.char.startswith(dn, "UpLeg") & (V[:, 1] < kne + 16)] = 2
    vrole[np.char.startswith(dn, "Leg") & (V[:, 1] > kne - 4)] = 2
    vrole[(V[:, 1] < 11.0) | np.char.startswith(dn, "Foot") | np.char.startswith(dn, "Toe")] = 3
    vrole[(V[:, 1] > 147.0) & (np.abs(V[:, 0]) < 12)] = 4
    vrole[np.char.startswith(dn, "Head")] = 4
    a_ac = float(np.degrees(np.arctan2(abs(jpos("LeftForeArm")[0] - jpos("LeftArm")[0]), jpos("LeftArm")[1] - jpos("LeftForeArm")[1])))
    landmarks = dict(landmarks, kol=dict(omuz=[float(v) for v in jpos("LeftArm")], dirsek=[float(v) for v in jpos("LeftForeArm")],
                                         kol_sonu=KOL_SONU, ac=a_ac, sorta=float(kne + 16), corap=float(kne - 4)))
    frole = np.array([np.bincount(r, minlength=5).argmax() for r in vrole[F]])
    data = dict(ibm=np.linalg.inv(Wm), loc=np.stack([np.linalg.inv(Wm[D['parent'][j]] if D['parent'][j] >= 0 else D['rootW']) @ Wm[j] for j in range(nj)]),
                parent=D['parent'], rootW=D['rootW'], names=np.array(D['names']), lm=json.dumps(landmarks), kaynak=kaynak)
    for k in range(5):
        Fk = F[frole == k]; used = np.unique(Fk); r = -np.ones(len(V), int); r[used] = np.arange(len(used))
        data[f'm{k}_P'] = (V[used] / SCALE).astype(np.float32); data[f'm{k}_UV'] = np.zeros((len(used), 2), np.float32)
        data[f'm{k}_J'] = top[used].astype(np.int16); data[f'm{k}_W'] = tw[used].astype(np.float32); data[f'm{k}_F'] = r[Fk].astype(np.int32)
    data['n_mesh'] = 5
    np.savez_compressed(out, **data)
    global _A; _A = None
    return out

def kaynak_satiri():
    return asset().get('kaynak') or KAYNAK_SATIRI

# ======================= yükleme, iskelet, deri =======================
_A = None
def asset():
    global _A
    if _A is None: _A = _load(ASSET)
    return _A

def _load(path):
    d = np.load(path)
    A = dict(ibm=d['ibm'], loc=d['loc'], parent=d['parent'], rootW=d['rootW'], names=list(d['names']),
             eye_tex=d['eye_tex'] if 'eye_tex' in d.files else None,
             face_detail=d['face_detail'] if 'face_detail' in d.files else None,
             lm=json.loads(str(d['lm'])) if 'lm' in d.files else None,
             kaynak=str(d['kaynak']) if 'kaynak' in d.files else None, meshes=[])
    for k in range(int(d['n_mesh'])):
        A['meshes'].append(dict(P=d[f'm{k}_P'].astype(np.float64), UV=d[f'm{k}_UV'].astype(np.float64), J=d[f'm{k}_J'].astype(np.int64),
                                W=d[f'm{k}_W'].astype(np.float64), F=d[f'm{k}_F'].astype(np.int64)))
    A['jid'] = {n: i for i, n in enumerate(A['names'])}
    rest = skin_mesh(A, {})
    for m, V in zip(A['meshes'], rest):
        m['R'] = V  # dinlenme pozunda cm cinsinden konum (boyama için)
        m['dom'] = m['J'][np.arange(len(m['J'])), m['W'].argmax(1)]
    A['rest_world'] = _world(A, {})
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
    kol = (lm() or {}).get("kol")
    if kol:   # A-pozda duran gövde: kolları önce yanlara indir
        ac = kol["ac"] - 4
        add("LeftArm", Z, -ac); add("RightArm", Z, ac)
    if tur == "dur":
        add("LeftArm", Z, 8); add("RightArm", Z, -8)
        return r
    k = {"kos": 1.0, "sprint": 1.35}.get(tur, 1.0) * adim
    if tur in ("kos", "sprint"):
        add("Spine", X, egim * k * 0.6); add("Spine1", X, egim * k * 0.4)
        add("LeftUpLeg", X, -32 * s * k); add("RightUpLeg", X, 26 * s * k)
        add("LeftLeg", X, (45 - 25 * s) * k); add("RightLeg", X, (45 + 25 * s) * k)   # faz -1..1 sürekli: akıcı koşu döngüsü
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

def _hraw(q, seed):
    h = np.sin(q[:, 0] * 127.1 + q[:, 1] * 311.7 + q[:, 2] * 74.7 + seed * 13.13) * 43758.5453
    return (h - np.floor(h)) * 2 - 1

def _hash3(P, scale, seed):
    """Yumuşak değer gürültüsü (köşeler arası üç doğrusal ara değer), -1..1."""
    g = P / scale; q = np.floor(g); f = g - q; f = f * f * (3 - 2 * f)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * _hraw(q + np.array([dx, dy, dz]), seed)
    return out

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
        # görünüm: "manken" (varsayılan, VAR grafiklerindeki gibi gri, kel, kimliksiz yüz) | "kisi" (ten/saç/sakal/göz)
        self.manken = k.get("gorunum", "manken") == "manken"
        if self.manken:
            k = self.k = dict(k, sac="kel", sakal="yok", maske=k.get("maske", False))
        self.ten = np.array(MANKEN_GRI if self.manken else TEN.get(k.get("ten", "bugday"), TEN["bugday"]), float)
        self.sac = np.array(SAC_RENK.get(k.get("sac_renk", "siyah")), float)
        self.seed = sum(ord(c) for c in json.dumps({a: str(b) for a, b in k.items()}, sort_keys=True)) % 997

    def paint(self, mi, P, N, nm, uv):
        A = asset(); x, y, z = P[:, 0], P[:, 1], P[:, 2]; n = len(P)
        kol = lm().get("kol")
        if kol and mi <= 4:   # tek parça gövde: bölge piksel başına, düz kenarlarla
            reg = self._bolge(P, nm, kol)
            col = np.zeros((n, 3))
            for r in range(5):
                s = reg == r
                if s.any(): col[s] = self.paint(r + 10, P[s], N[s], nm[s], uv[s])
            return col
        if mi >= 10: mi -= 10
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
        if self.manken: return np.tile(self.ten, (n, 1))
        T = A['eye_tex'].astype(float); th, tw = T.shape[:2]
        return T[np.clip((np.mod(uv[:, 1], 1) * th).astype(int), 0, th - 1), np.clip((np.mod(uv[:, 0], 1) * tw).astype(int), 0, tw - 1)]

    def _bolge(self, P, nm, kol):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        om = np.array(kol["omuz"]); de = np.array(kol["dirsek"]); sg = np.where(x >= 0, 1.0, -1.0)
        omv = np.c_[om[0] * sg, np.full(len(x), om[1]), np.full(len(x), om[2])]
        axv = np.c_[(de[0] - om[0]) * sg, np.full(len(x), de[1] - om[1]), np.full(len(x), de[2] - om[2])]
        tt = ((P - omv) * axv).sum(1) / (axv * axv).sum(1)
        arm = (np.char.find(nm, "Arm") >= 0) | (np.char.find(nm, "Hand") >= 0)
        upleg = np.char.find(nm, "UpLeg") >= 0
        leg = (np.char.find(nm, "Leg") >= 0) & ~upleg
        foot = (np.char.find(nm, "Foot") >= 0) | (np.char.find(nm, "Toe") >= 0)
        reg = np.zeros(len(x), int)
        reg[arm & ((tt > kol["kol_sonu"]) | (np.char.find(nm, "ForeArm") >= 0) | (np.char.find(nm, "Hand") >= 0))] = 1
        reg[(upleg & (y < kol["sorta"])) | (leg & (y > kol["corap"]))] = 2
        reg[(y < 11.0) | foot] = 3
        reg[((y > 147.0) & (np.abs(x) < 12)) | (np.char.find(nm, "Head") >= 0)] = 4
        return reg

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
        kol = lm().get("kol")
        if kol:
            om = np.array(kol["omuz"]); de = np.array(kol["dirsek"]); sg = np.where(x >= 0, 1.0, -1.0)[:, None]
            omv = np.c_[om[0] * sg[:, 0], np.full(len(x), om[1]), np.full(len(x), om[2])]
            axv = np.c_[(de[0] - om[0]) * sg[:, 0], np.full(len(x), de[1] - om[1]), np.full(len(x), de[2] - om[2])]
            tt = ((np.stack([x, y, z], 1) - omv) * axv).sum(1) / (axv * axv).sum(1)
            cuff = shirt & sleeve & (tt > kol["kol_sonu"] - 0.09)
        else:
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
        L = lm(); rel = P - np.array(L["hc"]); y = P[:, 1]
        phi = np.arctan2(rel[:, 0], rel[:, 2])
        base, amp = L["hair"]
        yh = base + amp * np.cos(phi) + 0.9 * np.exp(-((np.abs(phi) - 0.55) / 0.22) ** 2)   # şakaklarda hafif geri çekilme
        yh = yh + 0.12 * _hash3(P, 0.3, self.seed + 7)
        e = L["ear"]; ear = _sm(e[0], e[1], np.abs(rel[:, 0])) * (1 - _sm(e[2], e[3], y))
        edge = _sm(yh - 0.3, yh + 0.9, y) * _sm(L["hair_min"], L["hair_min"] + 1.5, y) * (1 - ear)
        if stil == "kazima":
            t0, t1 = L["kazima_top"]
            top = np.maximum(1 - _sm(0.9, 1.3, np.abs(phi)), _sm(t0, t1, y))
            return edge * (top + (1 - top) * (0.3 + 0.7 * _sm(yh + 2.5, yh + 5.0, y)))
        return edge * 0.95

    def sac_kalinlik(self):
        return {"kisa": 0.55, "kazima": 0.7, "kel": 0.0}.get(self.k.get("sac", "kisa"), 0.55)

    def _kafa(self, P, uv):
        A = asset(); k = self.k; L = lm()
        rel = P - np.array(L["hc"]); y = P[:, 1]; ax = np.abs(rel[:, 0])
        col = np.tile(self.ten, (len(P), 1))
        if A.get('face_detail') is not None and L.get("face"):
            det = A['face_detail']; th, tw = det.shape; f = L["face"]
            d = det[np.clip((np.mod(uv[:, 1], 1) * th).astype(int), 0, th - 1), np.clip((np.mod(uv[:, 0], 1) * tw).astype(int), 0, tw - 1)]
            fm = _sm(1.0, 4.0, rel[:, 2]) * _sm(f[0], f[1], y) * (1 - _sm(f[2], f[3], y)) * (1 - _sm(f[4], f[5], ax))
            col *= (1 + (d - 1) * 0.9 * fm)[:, None]
        col *= (1 + 0.025 * _hash3(P, 0.5, self.seed))[:, None]
        l = L["lips"]
        lips = _sm(l[0], l[1], y) * (1 - _sm(l[2], l[3], y)) * (1 - _sm(l[4], l[5], ax)) * _sm(l[6], l[7], rel[:, 2])
        if not self.manken: col *= (1 - lips[:, None] * np.array([0.06, 0.2, 0.22]))
        e = L["ear"]; ear = _sm(e[0], e[1], ax) * (1 - _sm(e[2], e[3], y))
        dens = self.sac_yogunluk(P)
        if dens.any():
            streak = _hash3(P * np.array([1.0, 0.25, 1.0]), 0.22, self.seed + 1)
            root = 0.75 + 0.25 * _sm(0.0, 1.0, dens)
            hcol = self.sac[None] * (root * (1 + 0.16 * streak))[:, None]
            col = col * (1 - dens[:, None]) + hcol * dens[:, None]
        if L.get("eyes") and not self.manken:   # gözleri geometri üzerine boya (ayrı göz küresi olmayan gövde)
            g = L["eyes"]
            for sx in (1, -1):
                dx = (P[:, 0] - sx * g["c"][0]); dy = (y - g["c"][1]); r = np.sqrt(dx ** 2 + dy ** 2)
                inside = ((dx / g["rx"]) ** 2 + (dy / g["ry"]) ** 2 < 1) & (P[:, 2] > g["zmin"])
                ew = np.array((236, 232, 226.)); ir = np.array(k.get("goz", (72, 48, 30)), float)
                c = np.where((r < g["pupil"])[:, None], np.array((10, 8, 8.)), np.where((r < g["iris"])[:, None], ir, ew))
                col[inside] = c[inside]
        if k.get("maske"):   # siyah koruyucu yüz maskesi (göz delikleri açık, arkadan bant)
            mk = L["mask"]
            front = _sm(2.0, 4.0, rel[:, 2])
            low = mk[0] + 1.2 * _sm(3.0, 7.0, ax)        # yanaklarda yukarı kıvrılan alt kenar
            m = front * _sm(low - 0.3, low + 0.3, y) * (1 - _sm(mk[1], mk[2], y)) * (1 - _sm(mk[3], mk[4], ax))
            band = _sm(mk[5], mk[5] + 0.3, y) * (1 - _sm(mk[6] - 0.3, mk[6], y)) * (1 - front)
            nose = (1 - _sm(1.5, 2.1, ax)) * _sm(mk[7], mk[8], y) * _sm(mk[9], mk[10], rel[:, 2])
            m = np.clip(np.maximum.reduce([m, band, nose]), 0, 1)
            if L.get("eyes"):   # göz delikleri
                g = L["eyes"]
                for sx in (1, -1):
                    m *= 1 - (((P[:, 0] - sx * g["c"][0]) / (g["rx"] * 1.1)) ** 2 + ((y - g["c"][1]) / (g["ry"] * 1.6)) ** 2 < 1)
            mc = np.array(k.get("maske_renk", (18, 18, 20)), float)
            col = col * (1 - m[:, None]) + mc * m[:, None]
        sak = k.get("sakal", "yok")
        if sak != "yok":
            bd = L["beard"]; nk = L["neck"]; nc = L["nosecut"]
            m = _sm(bd[0], bd[1], y) * (1 - _sm(bd[2], bd[3], y)) * _sm(-3.5, -1.5, rel[:, 2]) * (1 - ear)
            m *= 1 - (1 - _sm(nk[0], nk[1], y)) * (1 - _sm(nk[2], nk[3], rel[:, 2]))          # boyun
            m *= 1 - lips
            m *= 1 - _sm(nc[0], nc[1], y) * (1 - _sm(nc[2], nc[3], ax)) * _sm(nc[4], nc[5], rel[:, 2])
            dens = (0.42 if sak == "kirli" else 0.88) * m * (1 + 0.2 * _hash3(P, 0.3, self.seed + 2))
            dens = np.clip(dens, 0, 1)
            col = col * (1 - dens[:, None]) + self.sac[None] * dens[:, None]
        return col

def _kumas_kalinlik(P, nm, kol):
    """Forma/şort/çorap için köşe başına kumaş kalınlığı (cm); bölge sınırlarında yumuşakça sıfıra iner."""
    x, y = P[:, 0], P[:, 1]
    om = np.array(kol["omuz"]); de = np.array(kol["dirsek"]); sg = np.where(x >= 0, 1.0, -1.0)
    omv = np.c_[om[0] * sg, np.full(len(x), om[1]), np.full(len(x), om[2])]
    axv = np.c_[(de[0] - om[0]) * sg, np.full(len(x), de[1] - om[1]), np.full(len(x), de[2] - om[2])]
    tt = ((P - omv) * axv).sum(1) / (axv * axv).sum(1)
    arm = np.char.find(nm, "Arm") >= 0; fore = (np.char.find(nm, "ForeArm") >= 0) | (np.char.find(nm, "Hand") >= 0)
    upleg = np.char.find(nm, "UpLeg") >= 0; leg = (np.char.find(nm, "Leg") >= 0) & ~upleg
    kal = 0.8 + 0.5 * _sm(103, 99, y)                                   # şort biraz daha bol
    kal *= 1 - _sm(144.8, 146.8, y)                                    # yaka
    kal = np.where(arm, kal * (1 - _sm(kol["kol_sonu"] - 0.07, kol["kol_sonu"], tt)), kal)
    kal = np.where(fore, 0.0, kal)
    kal = np.where(upleg, kal * _sm(kol["sorta"] - 1.2, kol["sorta"] + 0.3, y), kal)
    sock = 0.35 * (1 - _sm(kol["corap"] - 0.3, kol["corap"] + 1.2, y)) * _sm(9.0, 12.0, y)
    kal = np.where(leg, sock, kal)
    kal = np.where((y < 12) | (np.char.find(nm, "Foot") >= 0) | (np.char.find(nm, "Toe") >= 0), 0.0, kal)
    kal = np.where((y > 147.0) | (np.char.find(nm, "Head") >= 0), 0.0, kal)
    return kal

# ======================= çizim =======================
def render(kisiler, cam, pitch_fn=None, planes=(), ss=2, plane_h=195, plane_a=0.09, kontur=True):
    """kisiler: [dict(Vs=oyuncu_mesh(...), kisi=Kisi({...}))]. Döner: RGB PIL."""
    from manken import Camera, _raster, vertex_normals
    A = asset()
    W, H = cam.W * ss, cam.H * ss
    C = Camera(cam.eye, cam.eye + cam.R[2], 1, W, H); C.R = cam.R; C.fl = cam.fl * ss
    Vl, Fl, UVl, Nl, Ml = [], [], [], [], []; off = 0; parts = []
    for pi, p in enumerate(kisiler):
        for mi, (m, V) in enumerate(zip(A['meshes'], p['Vs'])):
            kol = lm().get("kol")
            if kol and mi <= 3:   # forma bölgesine kumaş hacmi: gövdeden biraz dışarı it
                if 'kal' not in m: m['kal'] = _kumas_kalinlik(m['R'], np.array(A['names'])[m['dom']].astype(str), kol)
                if m['kal'].any(): V = V + vertex_normals(V, m['F']) * m['kal'][:, None]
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
    if kontur:   # oyuncu siluetinin çevresine ince koyu çizgi (yayın grafiği görünümü)
        from scipy import ndimage
        pid = np.full(fid.shape, -1)
        owner = np.array([pi for pi, p in enumerate(kisiler) for _ in range(len(A['meshes']))])
        pid[hit] = owner[mm]
        edge = np.zeros(fid.shape, bool)
        r = max(2, int(1.6 * ss))
        grown = ndimage.grey_dilation(np.where(hit, zb, 1e18) * -1, size=(2 * r + 1, 2 * r + 1)) * -1
        edge |= (~hit) & (grown < 1e17)
        # oyuncular üst üste gelirse arkadakinin kenarı
        zn = ndimage.grey_erosion(np.where(hit, zb, 1e18), size=(2 * r + 1, 2 * r + 1))
        edge |= hit & (zb - zn > 40)
        img[edge] = img[edge] * 0.15 + np.array([8, 10, 9.]) * 0.85
    for (px, col) in planes:
        t = (px - C.eye[0]) / np.where(np.abs(D[..., 0]) > 1e-9, D[..., 0], 1e-9)
        Pp = C.eye + D * t[..., None]
        on = (t > 0) & (Pp[..., 1] >= 0) & (Pp[..., 1] < plane_h) & (np.abs(Pp[..., 2]) < 900)
        front = on & ((t < zb) | ~hit)
        img[front] = img[front] * (1 - plane_a) + np.array(col) * plane_a
    return Image.fromarray(img.astype(np.uint8)).resize((cam.W, cam.H), Image.LANCZOS)
