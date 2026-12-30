# Touchline Vault – dikey Shorts/Reels motoru (1080x1920, 30 fps)
# Bölüm dosyası (episodes/<NNN-konu>/make.py) sadece SCENES verisini yazar ve run(SCENES) çağırır.
# Motor: arka plan, rozet, ilerleme çubuğu, üst etiket + dev başlık, bloklar (kartlar, VS, çubuklar,
# liste, forma, gol zaman çizelgesi, etiketler), sesle eşzamanlı altyazı, takip düğmesi, ses miksajı.
import os, re, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(ROOT, "fonts")
_fc = {}
def font(name, s):
    k = (name, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FD, {"anton": "Anton-Regular.ttf", "xb": "Inter-ExtraBold.otf",
                                                       "b": "Inter-Bold.otf", "blk": "Inter-Black.otf"}[name]), s)
    return _fc[k]

GOLD, GOLD2 = (233, 184, 66), (196, 140, 30)
CREAM, INK = (247, 244, 236), (6, 26, 16)
PANEL = (10, 30, 20)
TEAMS = {  # forma renkleri: (ana, ikinci)
    "Galatasaray": ((169, 0, 40), (253, 185, 19)), "Fenerbahçe": ((255, 221, 0), (0, 32, 96)),
    "Beşiktaş": ((20, 20, 20), (240, 240, 240)), "Trabzonspor": ((128, 0, 32), (102, 178, 232)),
    "Başakşehir": ((240, 90, 30), (20, 40, 90)), "Samsunspor": ((220, 20, 30), (245, 245, 245)),
    "Göztepe": ((250, 200, 0), (200, 16, 46)), "Kasımpaşa": ((0, 50, 120), (245, 245, 245)),
    "Kocaelispor": ((0, 120, 60), (20, 20, 20)), "Rizespor": ((0, 120, 70), (0, 60, 140)),
    "Amedspor": ((200, 0, 30), (0, 140, 70)), "Konyaspor": ((0, 120, 60), (245, 245, 245)),
    "Alanyaspor": ((255, 130, 0), (0, 120, 60)), "Gençlerbirliği": ((200, 0, 30), (20, 20, 20)),
    "Gaziantep FK": ((200, 0, 30), (20, 20, 20)), "Eyüpspor": ((120, 40, 140), (250, 200, 0)),
    "Erzurumspor": ((0, 90, 160), (245, 245, 245)), "Çorum FK": ((200, 0, 30), (245, 245, 245)),
    "Türkiye": ((227, 10, 23), (245, 245, 245)), "AEK": ((250, 210, 0), (20, 20, 20)),
    "Leverkusen": ((227, 6, 19), (20, 20, 20)), "Kızılyıldız": ((200, 16, 46), (245, 245, 245)),
    "Antalyaspor": ((215, 10, 30), (245, 245, 245)),
    "Real Madrid": ((245, 245, 245), (200, 160, 60)), "Elche": ((245, 245, 245), (0, 120, 60)),
    "Bursaspor": ((0, 135, 70), (245, 245, 245)), "Kayserispor": ((220, 20, 30), (250, 200, 0)),
}
def team(n): return TEAMS.get(n, ((60, 110, 80), (230, 230, 230)))

def tr_upper(s): return s.replace("i", "İ").replace("ı", "I").upper()
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0.0, min(1.0, x)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t
def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))
def A(c, a): return c + (int(255 * max(0, min(1, a))),)

# ---------------- ses zamanlaması (altyazı) ----------------
# Sahneler arası boşluk: eskiden 0.25 + 0.4 (+ wav'daki sessizlik) ~1 sn duraksama yaratıyordu.
# Ses dosyaları artık akicilik.py ile kırpıldığından toplam geçiş ~0.4 sn = cümle arası doğal duraksama.
LEAD, TAIL, HOOK_HEAD = 0.05, 0.26, 1.4
GIRIS, CIKIS = 0.32, 0.22   # sahne içeriğinin giriş / çıkış hareket süreleri
def probe(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
def speech_segments(p, dur):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "silencedetect=n=-35dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    sil = list(zip(st, en + [dur] * (len(st) - len(en))))
    segs, cur = [], 0.0
    for a, b in sil:
        if a - cur > 0.05: segs.append((cur, a))
        cur = b
    if dur - cur > 0.05: segs.append((cur, dur))
    return segs or [(0, dur)]
VOW = set("aeıioöuüAEIİOÖUÜâîû")
def weight(w): return max(1, sum(c in VOW for c in w)) + (0.8 if w[-1] in ",.:;?!" else 0)
def split_phrases(words):
    ph, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if w[-1] in ",.:;?!": ph.append(cur); cur = []
    if cur: ph.append(cur)
    return ph
def spread(idxs, words, t0, t1, out):
    tot = sum(weight(words[i]) for i in idxs); t = t0
    for i in idxs:
        d = (t1 - t0) * weight(words[i]) / tot; out[i] = (t, t + d); t += d
def timings(s, wav):
    dur = probe(wav)
    words = s["say"].split(); shown = s.get("show", s["say"]).split()
    if len(shown) != len(words): raise SystemExit(f"show ile say kelime sayısı farklı: {s['say']!r}")
    segs = speech_segments(wav, dur); ph = split_phrases(words); tm = [None] * len(words)
    if len(segs) == len(ph):
        for p, (a, b) in zip(ph, segs): spread(p, words, a, b, tm)
    else: spread(list(range(len(words))), words, segs[0][0], segs[-1][1], tm)
    return dur, [(shown[i], tm[i][0] + LEAD, tm[i][1] + LEAD) for i in range(len(words))]

CAP_F = None
_m = ImageDraw.Draw(Image.new("RGB", (8, 8)))
def chunk(words, maxw=930, maxn=4):
    out, cur = [], []
    for w in words:
        trial = " ".join(x[0] for x in cur + [w])
        if cur and (len(cur) >= maxn or _m.textlength(trial, font=CAP_F) > maxw): out.append(cur); cur = []
        cur.append(w)
        if w[0][-1] in ",.:;?!": out.append(cur); cur = []
    if cur: out.append(cur)
    return out

# ---------------- sabit katmanlar ----------------
def make_bg():
    bg = Image.new("RGB", (W, H)); d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=mix((10, 40, 24), (4, 16, 10), t))
    vig = Image.new("L", (W, H), 0); dv = ImageDraw.Draw(vig)
    for k in range(40):
        r = k / 40; dv.ellipse([-W * 0.6 + W * r * 0.5, -H * 0.3 + H * r * 0.35, W * 1.6 - W * r * 0.5, H * 1.3 - H * r * 0.35], fill=int(255 * r))
    dark = Image.new("RGB", (W, H), (2, 8, 5))
    return Image.composite(bg, dark, vig).convert("RGBA")
BG = None
ROZET = None
GLOW = None
_GC = {}
def make_glow():
    g = Image.new("L", (900, 900), 0); dg = ImageDraw.Draw(g)
    for k in range(60):
        r = 450 * (1 - k / 60); dg.ellipse([450 - r, 450 - r, 450 + r, 450 + r], fill=int(38 * (k / 60) ** 2))
    im = Image.new("RGBA", (900, 900), GOLD + (0,)); im.putalpha(g); return im
def _glow(a):
    q = round(a, 2)
    if q not in _GC:
        im = GLOW.copy(); im.putalpha(GLOW.getchannel("A").point(lambda v: int(v * q))); _GC[q] = im
    return _GC[q]

def stripes(d, gt):
    off = (gt * 18) % 180
    for k in range(-1, 8):
        x = k * 180 - off
        d.rectangle([x, 0, x + 90, H], fill=(255, 255, 255, 9))
    cx, cy = W / 2, 1000 + 30 * math.sin(gt * 0.3)
    d.ellipse([cx - 330, cy - 330, cx + 330, cy + 330], outline=(255, 255, 255, 16), width=4)
    d.line([(0, cy), (W, cy)], fill=(255, 255, 255, 14), width=4)

# ---------------- bloklar ----------------
def card(d, x, y, w, h, value, label, a, k, col=GOLD):
    if a <= 0: return
    y = y + (1 - ease(a)) * 40
    d.rounded_rectangle([x, y, x + w, y + h], 14, fill=A(PANEL, 0.88 * a), outline=A((255, 255, 255), 0.12 * a), width=2)
    d.rectangle([x, y + 10, x + 9, y + h - 10], fill=A(col, a))
    v = value
    m = re.match(r"^(\D*)(\d+)(.*)$", value)
    if m and k < 1: v = f"{m.group(1)}{int(round(int(m.group(2)) * ease(k)))}{m.group(3)}"
    fv = font("anton", 104)
    while d.textlength(v, font=fv) > w - 60 and fv.size > 40: fv = font("anton", fv.size - 6)
    d.text((x + 34, y + 122), v, font=fv, fill=A(col, a), anchor="ls")  # taban çizgisine hizalı: etikete binmez
    fl = font("xb", 32); lab = tr_upper(label)
    while d.textlength(lab, font=fl) > w - 60 and fl.size > 22: fl = font("xb", fl.size - 2)
    d.text((x + 36, y + h - 26), lab, font=fl, fill=A(CREAM, a), anchor="ls")
    sw = (k - 1.05) / 0.5  # kart oturduktan sonra üzerinden geçen ışık
    if 0 < sw < 1:
        sx = x + (w + 200) * ease(sw) - 100
        d.polygon([(sx, y + 4), (sx + 60, y + 4), (sx - 10, y + h - 4), (sx - 70, y + h - 4)], fill=A((255, 255, 255), 0.18 * (1 - sw)))

# ---------------- forma (v3: gölgeli, yumuşak kenarlı, desenli; dönerek gelir) ----------------
from PIL import ImageFilter, ImageChops
JDESEN = {  # forma deseni: stripes (dikey çubuk), halves (parçalı), plain (düz), sleeves (düz gövde + renkli kol)
    "Galatasaray": "halves", "Fenerbahçe": "stripes", "Beşiktaş": "stripes", "Trabzonspor": "sleeves",
    "AEK": "plain", "Türkiye": "plain", "Başakşehir": "plain", "Samsunspor": "plain", "Göztepe": "halves",
    "Rizespor": "stripes", "Konyaspor": "plain", "Kocaelispor": "stripes", "Amedspor": "halves", "Leverkusen": "plain", "Eyüpspor": "plain", "Kasımpaşa": "plain",
    "Kızılyıldız": "stripes", "Antalyaspor": "stripes", "Real Madrid": "sleeves", "Elche": "plain",
    "Bursaspor": "stripes", "Kayserispor": "halves",
}
_JC = {}
def _jersey_shape(S):
    # 1000x1100'lük tasarım alanında yumuşak hatlı forma silüeti (S: süper örnekleme ölçeği)
    pts = [(300, 60), (400, 30), (440, 70), (500, 95), (560, 70), (600, 30), (700, 60), (860, 170), (960, 330),
           (820, 420), (760, 360), (760, 1040), (500, 1070), (240, 1040), (240, 360), (180, 420), (40, 330), (140, 170)]
    return [(x * S, y * S) for x, y in pts]
def jersey_img(team_name, c1, c2, num, W0=520):
    key = (team_name, c1, c2, num, W0)
    if key in _JC: return _JC[key]
    S = 2; FW, FH = 1000 * S, 1100 * S
    shape = _jersey_shape(S)
    mask = Image.new("L", (FW, FH), 0); ImageDraw.Draw(mask).polygon(shape, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2 * S))
    body = Image.new("RGB", (FW, FH), c1); db = ImageDraw.Draw(body)
    pat = JDESEN.get(team_name, "stripes")
    if pat == "stripes":
        for k in range(-3, 4):
            x0 = 500 * S + k * 130 * S - 34 * S
            db.rectangle([x0, 0, x0 + 68 * S, FH], fill=c2)
    elif pat == "halves":
        db.rectangle([0, 0, 500 * S, FH], fill=c2)
    elif pat == "sleeves":
        db.polygon([(p[0], p[1]) for p in [(140*S,170*S),(300*S,60*S),(250*S,380*S),(180*S,420*S),(40*S,330*S)]], fill=c2)
        db.polygon([(p[0], p[1]) for p in [(860*S,170*S),(700*S,60*S),(750*S,380*S),(820*S,420*S),(960*S,330*S)]], fill=c2)
    # yaka ve kol ağızları ikinci renk (düz formada koyu ton)
    trim = c2 if pat != "halves" else mix(c1, (0, 0, 0), 0.25)
    db.line([(400*S, 32*S), (440*S, 72*S), (500*S, 98*S), (560*S, 72*S), (600*S, 32*S)], fill=trim, width=26 * S, joint="curve")
    db.line([(40*S, 330*S), (180*S, 420*S)], fill=trim, width=34 * S)
    db.line([(960*S, 330*S), (820*S, 420*S)], fill=trim, width=34 * S)
    db.line([(240*S, 1030*S), (500*S, 1060*S), (760*S, 1030*S)], fill=mix(trim, (0, 0, 0), 0.2), width=18 * S)
    # silindir gölgelendirme: kenarlar koyu, orta hafif açık
    sh = Image.new("L", (FW, 1), 0)
    for x in range(FW):
        u = (x / FW - 0.5) * 2; sh.putpixel((x, 0), int(255 * (0.62 + 0.38 * (1 - u * u) ** 0.8)))
    sh = sh.resize((FW, FH))
    body = ImageChops.multiply(body, Image.merge("RGB", (sh, sh, sh)))
    # kumaş kırışıkları: yumuşak açık/koyu çapraz bantlar
    fold = Image.new("L", (FW, FH), 128); df = ImageDraw.Draw(fold)
    for (x0, y0, x1, y1, v, w) in [(300, 250, 420, 900, 165, 50), (640, 200, 560, 950, 95, 60), (250, 480, 480, 560, 150, 30),
                                   (700, 600, 520, 700, 100, 30), (420, 120, 560, 200, 150, 30)]:
        df.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=v, width=w * S)
    fold = fold.filter(ImageFilter.GaussianBlur(40 * S))
    body = ImageChops.overlay(body, Image.merge("RGB", (fold, fold, fold)))
    # üstten yumuşak ışık
    gl = Image.new("L", (FW, FH), 0); ImageDraw.Draw(gl).ellipse([200*S, -300*S, 800*S, 500*S], fill=70)
    gl = gl.filter(ImageFilter.GaussianBlur(120 * S))
    body = Image.composite(Image.new("RGB", (FW, FH), (255, 255, 255)), body, gl)
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); im.paste(body, (0, 0), mask)
    # dış hat
    ol = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); ImageDraw.Draw(ol).line(shape + [shape[0]], fill=(0, 0, 0, 110), width=6 * S, joint="curve")
    im = Image.alpha_composite(im, ol)
    if num:
        f = font("anton", 420 * S); tw = ImageDraw.Draw(im).textlength(num, font=f)
        sl = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); ds = ImageDraw.Draw(sl)
        ds.text((500 * S - tw / 2 + 10 * S, 300 * S + 14 * S), num, font=f, fill=(0, 0, 0, 120))
        sl = sl.filter(ImageFilter.GaussianBlur(8 * S)); im = Image.alpha_composite(im, sl)
        dn = ImageDraw.Draw(im)
        dn.text((500 * S - tw / 2, 300 * S), num, font=f, fill=CREAM + (255,), stroke_width=16 * S, stroke_fill=mix(c1, (0, 0, 0), 0.35) + (255,))
    # yere düşen gölge
    out = Image.new("RGBA", (FW, FH + 160 * S), (0, 0, 0, 0))
    shd = Image.new("L", out.size, 0); ImageDraw.Draw(shd).ellipse([220 * S, FH + 20 * S, 780 * S, FH + 110 * S], fill=120)
    shd = shd.filter(ImageFilter.GaussianBlur(30 * S))
    out.paste((0, 0, 0, 255), (0, 0), shd); out.alpha_composite(im)
    w0 = W0; h0 = int(out.height * w0 / out.width)
    out = out.resize((w0, h0), Image.LANCZOS)
    _JC[key] = out; return out

def jersey(d, cx, cy, s, c1, c2, num, a, sway=0.0, team_name=None, turn=1.0):
    """turn: 0..1 yatay ölçek (dönerek gelme efekti), sway: hafif sallanma açısı (radyan)."""
    if a <= 0: return
    base = jersey_img(team_name or "", c1, c2, num)
    w = max(2, int(520 * s * max(0.04, abs(turn)) / 0.62 * 0.62 * 1.0 * 1.15)); h = max(2, int(base.height * 520 * s * 1.15 / base.width))
    im = base.resize((w, h), Image.BILINEAR)
    if abs(sway) > 0.002: im = im.rotate(math.degrees(sway), resample=Image.BICUBIC, expand=True)
    if a < 0.999: im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    target = getattr(d, "_image", None)
    if target is None: return
    target.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height * 0.47)))

def ball(d, x, y, r, a, rot=0):
    d.ellipse([x - r, y - r, x + r, y + r], fill=A(CREAM, a), outline=A(INK, a), width=3)
    pts = [(x + r * 0.45 * math.cos(rot + k * 2 * math.pi / 5), y + r * 0.45 * math.sin(rot + k * 2 * math.pi / 5)) for k in range(5)]
    d.polygon(pts, fill=A(INK, a))

def block_vs(d, b, t):
    y0, y1 = 770, 1290
    L, R = b["left"], b["right"]
    for side, info in (("L", L), ("R", R)):
        c1, c2 = team(info["team"])
        k = ease(t / 0.5)
        off = (1 - k) * (-600 if side == "L" else 600)
        poly = [(0, y0), (590, y0), (490, y1), (0, y1)] if side == "L" else [(600, y0), (W, y0), (W, y1), (500, y1)]
        poly = [(x + off, y) for x, y in poly]
        d.polygon(poly, fill=A(mix(c1, (0, 0, 0), 0.35), 0.95))
        cx = (250 if side == "L" else 830) + off
        tr = ease(t / 0.8) * (0.92 + 0.08 * math.cos(t * 1.6 + (0 if side == "L" else 1.5)))  # dönerek gelir, sonra hafifçe döner
        jersey(d, cx, 1000 - 8 * math.sin(t * 2.2 + (0 if side == "L" else 1.2)), 0.38, c1, c2, info.get("num", ""), k,
               sway=0.05 * math.sin(t * 1.8 + (0 if side == "L" else 2)), team_name=info["team"], turn=tr)
        nm = tr_upper(info.get("label", info["team"])); f = font("anton", 64)
        while d.textlength(nm, font=f) > 440 and f.size > 34: f = font("anton", f.size - 4)
        d.text((cx - d.textlength(nm, font=f) / 2, y0 + 18), nm, font=f, fill=A(CREAM, k), stroke_width=4, stroke_fill=A((0, 0, 0), k))
        if info.get("big") and t > 0.6:
            # skor: büyükten "çakılarak" yerine oturur (saydamlık yok; RGBA üzerine yarı saydam yazı formada delik açıyordu)
            u = ease((t - 0.6 - (0 if side == "L" else 0.15)) / 0.3)
            if u > 0:
                fb = font("anton", int(118 * (1 + 1.4 * (1 - u)))); sc = info["big"]; tw = d.textlength(sc, font=fb)
                d.text((cx, 1232), sc, font=fb, anchor="ms", fill=A(GOLD if side == "L" else CREAM, 1), stroke_width=8, stroke_fill=A((0, 0, 0), 1))
        if info.get("sub") and t > 0.9:
            ks = ease((t - 0.9) / 0.4); fs = font("xb", 30); sb = tr_upper(info["sub"])
            if ks > 0.05: d.text((cx - d.textlength(sb, font=fs) / 2, y1 - 44 + (1 - ks) * 20), sb, font=fs, fill=A(CREAM, 1))
    ks = ease((t - 0.3) / 0.4)
    if ks > 0:  # iki panel arasındaki ışıklı çapraz ek yeri
        d.line([(595, y0), (595 - 100 * ks, y0 + (y1 - y0) * ks)], fill=A(GOLD, 0.9), width=8)
    kv = back((t - 0.4) / 0.5)
    if kv > 0:
        r = 70 * kv; cx, cy = 545, (y0 + y1) / 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=A(INK, 1), outline=A(GOLD, 1), width=6)
        fvs = font("anton", int(64 * kv) + 1); tw = d.textlength("VS", font=fvs)
        d.text((cx - tw / 2, cy - 44 * kv), "VS", font=fvs, fill=A(CREAM, 1))

def block_cards(d, b, t, step):
    items = b["items"]; n = len(items)
    for i, it in enumerate(items):
        val, lab = it[0], it[1]; col = it[2] if len(it) > 2 else GOLD
        st = 0.15 + i * step; a = (t - st) / 0.35; k = (t - st) / 0.7
        r, c = divmod(i, 2)
        if n == 1: x, w = 60, 960
        elif n == 3 and i == 2: x, w = 60, 960
        else: x, w = (60 if c == 0 else 550), 470
        card(d, x, 760 + r * 225, w, 200, val, lab, a, k, col)

def block_bars(d, b, t, step):
    items = b["items"]; mx = b.get("max") or max(float(it[1]) for it in items)
    for i, it in enumerate(items):
        lab, val = it[0], float(it[1]); col = team(it[2])[0] if len(it) > 2 and isinstance(it[2], str) else GOLD
        st = 0.15 + i * step; a = ease((t - st) / 0.3); g = ease((t - st - 0.1) / 0.8)
        y = 785 + i * 125
        if a <= 0: continue
        d.text((60, y), tr_upper(lab), font=font("xb", 36), fill=A(CREAM, a))
        bw = 700 * (val / mx) * g
        d.rounded_rectangle([60, y + 50, 60 + max(bw, 12), y + 105], 10, fill=A(col, a), outline=A((255, 255, 255), 0.3 * a), width=2)
        sv = it[3] if len(it) > 3 else (str(int(round(val * g))) if val == int(val) else f"{val * g:.1f}")
        d.text((80 + bw, y + 38), sv, font=font("anton", 66), fill=A(GOLD, a))

def block_list(d, b, t, step):
    for i, s in enumerate(b["items"]):
        st = 0.15 + i * step; a = ease((t - st) / 0.3)
        if a <= 0: continue
        y = 770 + i * 150; x = 60 - (1 - a) * 120
        act = (t - st) < step + 0.2  # o an anlatılan madde vurgulu
        d.rounded_rectangle([x, y, x + 960, y + 126], 16, fill=A(mix(PANEL, (40, 34, 10), 0.6 if act else 0), 0.92 * a),
                            outline=A(GOLD if act else (255, 255, 255), (0.8 if act else 0.12) * a), width=3)
        d.rounded_rectangle([x + 28, y + 33, x + 88, y + 93], 10, outline=A(GOLD, a), width=5)
        ck = ease((t - st - 0.2) / 0.25)
        if ck > 0: d.line([(x + 40, y + 63), (x + 55, y + 78), (x + 40 + 38 * ck, y + 78 - 36 * ck)], fill=A(GOLD, 1), width=8)
        f = font("xb", 50)
        while d.textlength(s, font=f) > 820 and f.size > 30: f = font("xb", f.size - 2)
        d.text((x + 116, y + 63), s, font=f, fill=A(CREAM, a), anchor="lm")

def block_kit(d, b, t):
    c1, c2 = team(b["team"]); k = back(t / 0.5)
    jersey(d, 540, 1030 - 10 * math.sin(t * 2), 0.9 * max(k, 0.01), c1, c2, b.get("num", ""), min(1, k + 0.01),
           sway=0.05 * math.sin(t * 1.8), team_name=b["team"], turn=ease(t / 0.8) * (0.93 + 0.07 * math.cos(t * 1.4)))
    for i, ch in enumerate(b.get("chips", [])):
        a = ease((t - 0.5 - i * 0.35) / 0.3)
        f = font("xb", 34); s = tr_upper(ch); tw = d.textlength(s, font=f)
        x = 540 - tw / 2 - 26; y = 1285
        if len(b["chips"]) > 1:
            tot = sum(d.textlength(tr_upper(c), font=f) + 72 for c in b["chips"]) - 20
            x = 540 - tot / 2 + sum(d.textlength(tr_upper(c), font=f) + 72 for c in b["chips"][:i])
        d.rounded_rectangle([x, y + (1 - a) * 20, x + tw + 52, y + 58 + (1 - a) * 20], 10, fill=A(GOLD, a))
        d.text((x + 26, y + 8 + (1 - a) * 20), s, font=f, fill=A(INK, a))

def block_timeline(d, b, t, step):
    y = 1040; a0 = ease(t / 0.4); g = ease((t - 0.1) / 1.0)
    d.line([(80, y), (80 + 920 * g, y)], fill=A(CREAM, a0), width=8)
    for m, lab in ((0, "0'"), (45, "45'"), (90, "90'")):
        x = 80 + 920 * m / 90
        d.line([(x, y - 18), (x, y + 18)], fill=A(CREAM, a0), width=6)
        d.text((x - 20, y + 30), lab, font=font("b", 30), fill=A(CREAM, a0 * 0.7))
    # bir sonraki gole doğru çizgi üzerinde yuvarlanan top
    its = b["items"]; nxt = min(len(its) - 1, max(0, int((t - 0.4) // step) + 1)) if step > 0 else 0
    if t > 0.2:
        pi = max(0, nxt - 1); x0 = 80 + 920 * min(its[pi][0], 90) / 90 if t > 0.4 else 80
        x1 = 80 + 920 * min(its[nxt][0], 90) / 90; u = ease(((t - 0.4) % step) / max(0.2, step * 0.8)) if t > 0.4 else ease((t - 0.2) / 0.2)
        if t - 0.4 > step * (len(its) - 1) + 0.45: x0 = x1; u = 1
        bx_ = lerp(x0, x1, u)
        ball(d, bx_, y - 46 - 10 * abs(math.sin(t * 9)), 16, a0, rot=t * 8)
    for i, it in enumerate(b["items"]):
        mn, who = it[0], it[1]; st = 0.4 + i * step; k = back((t - st) / 0.45)
        if k <= 0: continue
        x = 80 + 920 * min(mn, 90) / 90; up = i % 2 == 0
        rk = (t - st) / 0.6
        if 0 < rk < 1:
            rr = 30 + 90 * ease(rk)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=A(GOLD, 0.8 * (1 - rk)), width=int(8 * (1 - rk)) + 2)
        ball(d, x, y, 26 * k + 1, 1, rot=t * 2)
        yy = y - 190 if up else y + 90
        f = font("anton", 54); s = tr_upper(who); tw = d.textlength(s, font=f)
        bx = min(max(x - tw / 2 - 20, 40), W - tw - 80)
        d.line([(x, y + (-30 if up else 30)), (x, yy + (90 if up else 0))], fill=A(GOLD, min(1, k)), width=4)
        d.rounded_rectangle([bx, yy, bx + tw + 40, yy + 90], 10, fill=A(PANEL, min(1, k)), outline=A(GOLD, min(1, k)), width=3)
        d.text((bx + 20, yy + 4), s, font=f, fill=A(CREAM, min(1, k)))
        lab = it[2] if len(it) > 2 else f"{mn}'"
        d.text((bx, yy - 44 if up else yy + 96), lab, font=font("xb", 34), fill=A(GOLD, min(1, k)))

def block_bignum(d, b, t):
    k = back(t / 0.5); v = b["value"]
    m = re.match(r"^(\D*)(\d+)(.*)$", v)
    if m: v = f"{m.group(1)}{int(round(int(m.group(2)) * ease(t / 0.8)))}{m.group(3)}"
    rt = (t - 0.3) / 0.7
    if 0 < rt < 1:
        for j, gap in enumerate((0, 0.18)):
            u = rt - gap
            if 0 < u < 1:
                r = 180 + 460 * ease(u)
                d.ellipse([540 - r, 990 - r, 540 + r, 990 + r], outline=A(GOLD, 0.6 * (1 - u)), width=int(16 * (1 - u)) + 2)
    sh = 12 * math.sin(t * 60) * max(0.0, 1 - (t - 0.3) / 0.3) if t > 0.3 else 0.0
    br = 1 + 0.02 * math.sin(max(0.0, t - 0.8) * 3.0)
    f = font("anton", int(380 * max(k, 0.05) * br)); tw = d.textlength(v, font=f)
    d.text((540 - tw / 2 + sh, 1040 - 260 * k * br), v, font=f, fill=A(GOLD, 1), stroke_width=10, stroke_fill=A(INK, 1))
    a = ease((t - 0.5) / 0.4); s = tr_upper(b.get("label", "")); fl = font("xb", 44); tw = d.textlength(s, font=fl)
    d.text((540 - tw / 2, 1275), s, font=fl, fill=A(CREAM, a))

def block_logo(d, ov, b, t):
    k = back(t / 0.6); s = int(420 * max(k, 0.05))
    im = LOGO.rotate(-18 * t + 25 * (1 - ease(t / 0.8)), resample=Image.BICUBIC).resize((s, s), Image.LANCZOS)
    ov.alpha_composite(im, (int(540 - s / 2), int(1040 - s / 2)))

def draw_blocks(d, ov, s, t):
    n_items = max([len(b.get("items", [])) for b in s.get("blocks", [])] + [1])
    step = max(0.35, min(1.6, (s["d"] - 1.4) / max(1, n_items)))
    if s.get("step"): step = s["step"]
    for b in s.get("blocks", []):
        tb = t - b.get("at", 0)
        if tb < 0: continue
        ty = b["type"]
        if ty == "vs": block_vs(d, b, tb)
        elif ty == "cards": block_cards(d, b, tb, step)
        elif ty == "bars": block_bars(d, b, tb, step)
        elif ty == "list": block_list(d, b, tb, step)
        elif ty == "kit": block_kit(d, b, tb)
        elif ty == "timeline": block_timeline(d, b, tb, step)
        elif ty == "bignum": block_bignum(d, b, tb)
        elif ty == "logo": block_logo(d, ov, b, tb)

# ---------------- metin katmanları ----------------
def header(d, s, t, first):
    a = 1.0 if first else ease(t / 0.3)
    if s.get("kicker"):
        k = tr_upper(s["kicker"]); f = font("xb", 32)
        d.rectangle([60, 312, 90, 318], fill=A(GOLD, a)); d.rectangle([98, 312, 110, 318], fill=A(CREAM, a))
        x = 126
        for ch in k:
            d.text((x, 296), ch, font=f, fill=A(CREAM, a)); x += d.textlength(ch, font=f) + 4
    y = 345
    for j, ln in enumerate(s.get("title", ())):
        ln = tr_upper(ln); f = font("anton", 128)
        while d.textlength(ln, font=f) > 960 and f.size > 60: f = font("anton", f.size - 6)
        aj = 1.0 if first else ease((t - 0.08 * j) / 0.3)
        dx = (1 - aj) * -60
        col = CREAM if j == 0 else GOLD
        d.text((60 + dx + 4, y + 6), ln, font=f, fill=A((0, 0, 0), aj * 0.5))
        d.text((60 + dx, y), ln, font=f, fill=A(col, aj))
        bb = d.textbbox((60 + dx, y), ln, font=f)
        if j == 1: d.rectangle([60 + dx, bb[3] + 8, 60 + dx + (bb[2] - 60 - dx) * aj, bb[3] + 16], fill=A(GOLD, aj))
        y = bb[3] + 22

def captions(d, s, t, first):
    ch = s["chunks"]; k = None
    for j, c in enumerate(ch):
        if t >= c[0][1] - 0.1 or (first and j == 0): k = j
    if k is None: return
    c = ch[k]
    pop = 1.0 if (first and k == 0 and t < c[0][1]) else ease((t - (c[0][1] - 0.1)) / 0.15)
    hl = {w.lower().strip(",.:;?!'’") for w in s.get("hl", [])}
    sp = d.textlength(" ", font=CAP_F)
    tw = sum(d.textlength(w[0], font=CAP_F) for w in c) + sp * (len(c) - 1)
    x, y = (W - tw) / 2, 1385 + (1 - pop) * 24
    for w, a0, b0 in c:
        wl = d.textlength(w, font=CAP_F)
        live = a0 - 0.04 <= t < b0 + 0.04
        lift = 6 * ease((t - a0 + 0.04) / 0.1) if live else 0
        if w.lower().strip(",.:;?!'’") in hl:
            d.rounded_rectangle([x - 10, y - 4 - lift, x + wl + 10, y + 86 - lift], 10, fill=A(GOLD, pop))
            d.text((x, y - lift), w, font=CAP_F, fill=A(INK, pop))
        else:
            col = GOLD if live else (CREAM if t >= b0 else (200, 200, 190))
            d.text((x + 3, y + 4 - lift), w, font=CAP_F, fill=A((0, 0, 0), pop * 0.6))
            d.text((x, y - lift), w, font=CAP_F, fill=A(col, pop), stroke_width=3, stroke_fill=A((0, 0, 0), pop * 0.8))
        x += wl + sp

def cta(d, t):
    a = ease((t - 0.3) / 0.4)
    if a <= 0: return
    f = font("blk", 50); txt = "+ TAKİP ET"; tw = d.textlength(txt, font=f)
    p = 1 + 0.04 * math.sin(t * 6); w2, h2 = (tw / 2 + 50) * p, 48 * p; cy = 1530
    d.rounded_rectangle([W / 2 - w2, cy - h2, W / 2 + w2, cy + h2], int(h2), fill=A(GOLD, a))
    d.text((W / 2 - tw / 2, cy - 30), txt, font=f, fill=A(INK, a))

# ---------------- kare ----------------
def frame(S, TOTAL, i, t, t0):
    s = S[i]; gt = t0 + t; first = i == 0
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    stripes(d, gt)
    # blokların arkasında nefes alan altın ışıma
    ga = 0.55 + 0.25 * math.sin(gt * 2.2)
    ov.alpha_composite(_glow(ga), (540 - GLOW.width // 2, 1030 - GLOW.height // 2))
    cl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dc = ImageDraw.Draw(cl)
    tt = t + (HOOK_HEAD if first else 0)
    draw_blocks(dc, cl, s, tt)
    header(dc, s, t, first)
    last = i == len(S) - 1
    ein = 1.0 if first else ease(t / GIRIS)
    eout = 0.0 if last else ease((t - (s["d"] - CIKIS)) / CIKIS)
    z = 1 + 0.035 * (t / s["d"]) + 0.04 * (1 - ein)  # yavaş yakınlaşma (Ken Burns) + girişte hafif büyükten oturma
    if z > 1.001:
        cw, chh = int(W * z), int(H * z)
        big = cl.resize((cw, chh), Image.BILINEAR)
        ox, oy = int(540 * z - 540), int(1000 * z - 1000)
        cl = big.crop((ox, oy, ox + W, oy + H))
    alpha = ein * (1 - eout)
    if alpha < 0.999: cl.putalpha(cl.getchannel("A").point(lambda v: int(v * alpha)))
    dx = int((1 - ein) * 110 - eout * 110)
    if dx >= 0: ov.alpha_composite(cl.crop((0, 0, W - dx, H)), (dx, 0))
    else: ov.alpha_composite(cl.crop((-dx, 0, W, H)), (0, 0))
    # ilerleme çubuğu + rozet
    d.rounded_rectangle([60, 120, W - 60, 128], 4, fill=(255, 255, 255, 50))
    d.rounded_rectangle([60, 120, 60 + (W - 120) * (gt / TOTAL), 128], 4, fill=A(GOLD, 1))
    ov.alpha_composite(ROZET, (60, 170))
    d.text((134, 180), "TOUCHLINE VAULT", font=font("xb", 30), fill=A(CREAM, 0.95))
    captions(d, s, t, first)
    if s.get("cta"): cta(d, t)
    return Image.alpha_composite(BG, ov).convert("RGB")

def run(SCENES):
    global CAP_F, BG, ROZET, LOGO, GLOW
    CAP_F = font("xb", 70)
    BG = make_bg(); GLOW = make_glow()
    ROZET = Image.open(os.path.join(ROOT, "brand", "rozet-160.png")).convert("RGBA").resize((60, 60), Image.LANCZOS)
    LOGO = Image.open(os.path.join(ROOT, "brand", "rozet-160.png")).convert("RGBA").resize((420, 420), Image.LANCZOS)
    for i, s in enumerate(SCENES):
        dur, ws = timings(s, f"vo/s{i}.wav")
        s["words"], s["chunks"] = ws, chunk(ws)
        s["d"] = round((dur + LEAD + TAIL) * FPS) / FPS
    TOTAL = sum(s["d"] for s in SCENES)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        t0, shots = 0, []
        for i, s in enumerate(SCENES):
            if i == 0: shots.append(frame(SCENES, TOTAL, 0, 0.0, 0))
            shots.append(frame(SCENES, TOTAL, i, s["d"] * 0.75, t0)); t0 += s["d"]
        for k, im in enumerate(shots): im.save(f"p{k}.png")
        sh = Image.new("RGB", (360 * len(shots), 640))
        for k, im in enumerate(shots): sh.paste(im.resize((360, 640)), (360 * k, 0))
        sh.save("sheet.png"); print("preview", len(shots), "kare, toplam", round(TOTAL, 2), "sn"); return
    os.makedirs("parts", exist_ok=True); t0 = 0
    for i, s in enumerate(SCENES):
        tmp, out = f"parts/s{i}.tmp.mp4", f"parts/s{i}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                              "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for k in range(int(round(s["d"] * FPS))): p.stdin.write(frame(SCENES, TOTAL, i, k / FPS, t0).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, out)
        t0 += s["d"]
    with open("parts/list.txt", "w") as fh:
        for i in range(len(SCENES)): fh.write(f"file 's{i}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "parts/list.txt", "-c", "copy", "v2.mp4"], check=True)
    inputs, filt = [], []
    for i, sc in enumerate(SCENES):
        inputs += ["-i", f"vo/s{i}.wav"]
        filt.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,adelay={int(LEAD*1000)},apad,atrim=0:{sc['d']}[v{i}]")
    filt.append("".join(f"[v{i}]" for i in range(len(SCENES))) + f"concat=n={len(SCENES)}:v=0:a=1[voice]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[voice]", "voice.wav"], check=True)
    # ambiyans: düşük tribün uğultusu (filtrelenmiş gürültü) + yumuşak bas nabız; başta/sonda fade yok (döngü)
    amb = (f"aevalsrc=0.05*(random(0)*2-1)+0.025*sin(2*PI*55*t)*(0.5+0.5*sin(2*PI*2*t)):s=44100:d={TOTAL}")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "v2.mp4", "-i", "voice.wav", "-f", "lavfi", "-i", amb,
                    "-filter_complex", "[2:a]lowpass=f=700,volume=0.6[bed];[1:a]volume=1.6[vo];[vo][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "video.mp4"], check=True)
    print("ok", round(TOTAL, 2))
