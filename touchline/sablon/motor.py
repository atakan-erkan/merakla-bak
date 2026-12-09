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
# v2 (9 Ara 2026, izleyici yorumları): sahneler arası boşluk kısaldı (eski 0.25/0.4 -> akıcı değildi)
LEAD, TAIL, HOOK_HEAD = 0.06, 0.14, 1.4
TRANS = 0.32  # sahne geçişi (altın süpürme + kamera itişi) süresi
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

import random as _rnd
_R = _rnd.Random(7)
PARTS = [(_R.uniform(0, W), _R.uniform(0, H), _R.uniform(2, 6), _R.uniform(12, 40), _R.uniform(0, 6.28)) for _ in range(46)]
def stripes(d, gt):
    off = (gt * 18) % 180
    for k in range(-1, 8):
        x = k * 180 - off
        d.rectangle([x, 0, x + 90, H], fill=(255, 255, 255, 9))
    cx, cy = W / 2, 1000 + 30 * math.sin(gt * 0.3)
    d.ellipse([cx - 330, cy - 330, cx + 330, cy + 330], outline=(255, 255, 255, 16), width=4)
    d.line([(0, cy), (W, cy)], fill=(255, 255, 255, 14), width=4)
    # stadyum ışığı: yavaşça gezinen geniş çapraz ışık bandı
    lx = (gt * 140) % (W + 1400) - 700
    d.polygon([(lx, 0), (lx + 260, 0), (lx - 340, H), (lx - 600, H)], fill=(255, 240, 200, 7))
    # yukarı süzülen altın tozlar
    for x0, y0, r, sp, ph in PARTS:
        y = (y0 - gt * sp) % H; x = x0 + 14 * math.sin(gt * 0.7 + ph)
        a = 0.10 + 0.10 * math.sin(gt * 1.3 + ph)
        d.ellipse([x - r, y - r, x + r, y + r], fill=A(GOLD, a))

def transition(d, t):
    # sahne başında soldan sağa çapraz altın süpürme; arkasında kısa beyaz parlama
    if t >= TRANS: return
    u = ease(t / TRANS); x = -500 + (W + 900) * u
    d.polygon([(x, 0), (x + 220, 0), (x - 280, H), (x - 500, H)], fill=A(GOLD, 0.9 * (1 - u * 0.6)))
    d.polygon([(x - 260, 0), (x - 230, 0), (x - 730, H), (x - 760, H)], fill=A(CREAM, 0.6 * (1 - u)))
    if t < 0.12: d.rectangle([0, 0, W, H], fill=(255, 255, 255, int(70 * (1 - t / 0.12))))

# ---------------- bloklar ----------------
def card(d, x, y, w, h, value, label, a, k, col=GOLD):
    if a <= 0: return
    y = y + (1 - ease(a)) * 40
    d.rounded_rectangle([x, y, x + w, y + h], 14, fill=A(PANEL, 0.88 * a), outline=A((255, 255, 255), 0.12 * a), width=2)
    d.rectangle([x, y + 10, x + 9, y + h - 10], fill=A(col, a))
    v = value
    m = re.match(r"^(\D*)(\d+)(.*)$", value)
    if m and k < 1: v = f"{m.group(1)}{int(round(int(m.group(2)) * ease(k)))}{m.group(3)}"
    fv = font("anton", 96)
    while d.textlength(v, font=fv) > w - 50 and fv.size > 40: fv = font("anton", fv.size - 6)
    d.text((x + 32, y + 12), v, font=fv, fill=A(col, a))
    d.text((x + 34, y + h - 54), tr_upper(label), font=font("xb", 30), fill=A(CREAM, a))

def jersey(d, cx, cy, s, c1, c2, num, a, sway=0.0):
    if a <= 0: return
    pts = [(-150, -200), (-60, -230), (-30, -205), (30, -205), (60, -230), (150, -200), (250, -90), (190, -20),
           (150, -60), (150, 230), (-150, 230), (-150, -60), (-190, -20), (-250, -90)]
    ca, sa = math.cos(sway), math.sin(sway)
    P = [(cx + s * (x * ca - y * sa), cy + s * (x * sa + y * ca)) for x, y in pts]
    d.polygon(P, fill=A(c1, a))
    for k in range(-2, 3):  # dikey şeritler
        x0, x1 = k * 60 - 15, k * 60 + 15
        q = [(cx + s * (xx * ca - yy * sa), cy + s * (xx * sa + yy * ca)) for xx, yy in [(x0, -200), (x1, -200), (x1, 230), (x0, 230)]]
        d.polygon(q, fill=A(c2, a * 0.85))
    d.line(P + [P[0]], fill=A((0, 0, 0), a * 0.5), width=max(3, int(6 * s)))
    f = font("anton", int(230 * s)); tw = d.textlength(num, font=f)
    d.text((cx - tw / 2, cy - 140 * s), num, font=f, fill=A(CREAM, a), stroke_width=int(10 * s), stroke_fill=A(c1, a))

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
        jersey(d, cx, 1010, 0.58, c1, c2, info.get("num", ""), k, sway=0.04 * math.sin(t * 2 + (0 if side == "L" else 2)))
        nm = tr_upper(info.get("label", info["team"])); f = font("anton", 64)
        while d.textlength(nm, font=f) > 440 and f.size > 34: f = font("anton", f.size - 4)
        d.text((cx - d.textlength(nm, font=f) / 2, y0 + 18), nm, font=f, fill=A(CREAM, k), stroke_width=4, stroke_fill=A((0, 0, 0), k))
        if info.get("big"):
            kb = ease((t - 0.6) / 0.4); fb = font("anton", 120); s = info["big"]
            d.text((cx - d.textlength(s, font=fb) / 2, y1 - 210), s, font=fb, fill=A(GOLD if side == "L" else CREAM, kb), stroke_width=8, stroke_fill=A((0, 0, 0), kb))
        if info.get("sub"):
            ks = ease((t - 0.9) / 0.4); fs = font("xb", 30); s = tr_upper(info["sub"])
            d.text((cx - d.textlength(s, font=fs) / 2, y1 - 40), s, font=fs, fill=A(CREAM, ks))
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
        card(d, x, 775 + r * 200, w, 175, val, lab, a, k, col)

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
        y = 785 + i * 112; x = 60 - (1 - a) * 80
        d.rounded_rectangle([x, y, x + 960, y + 92], 12, fill=A(PANEL, 0.9 * a), outline=A((255, 255, 255), 0.12 * a), width=2)
        d.rounded_rectangle([x + 22, y + 22, x + 70, y + 70], 8, outline=A(GOLD, a), width=4)
        ck = ease((t - st - 0.2) / 0.25)
        if ck > 0: d.line([(x + 32, y + 46), (x + 44, y + 58), (x + 32 + 30 * ck, y + 58 - 28 * ck)], fill=A(GOLD, 1), width=6)
        d.text((x + 92, y + 22), s, font=font("xb", 40), fill=A(CREAM, a))

def block_kit(d, b, t):
    c1, c2 = team(b["team"]); k = back(t / 0.5)
    jersey(d, 540, 1030, 0.9 * max(k, 0.01), c1, c2, b.get("num", ""), min(1, k + 0.01), sway=0.05 * math.sin(t * 1.8))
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
    for i, it in enumerate(b["items"]):
        mn, who = it[0], it[1]; st = 0.4 + i * step; k = back((t - st) / 0.45)
        if k <= 0: continue
        x = 80 + 920 * min(mn, 90) / 90; up = i % 2 == 0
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
    # iniş anında genişleyen halka + sarsıntı, sonra hafif nefes alma
    rt = (t - 0.35) / 0.6
    if 0 < rt < 1:
        r = 200 + 420 * ease(rt)
        d.ellipse([540 - r, 1000 - r, 540 + r, 1000 + r], outline=A(GOLD, 0.55 * (1 - rt)), width=int(14 * (1 - rt)) + 2)
    sh = 10 * math.sin(t * 70) * max(0, 1 - (t - 0.35) / 0.25) if t > 0.35 else 0
    br = 1 + 0.025 * math.sin(max(0, t - 0.8) * 3.2)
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
        live = a0 - 0.05 <= t < b0 + 0.05  # karaoke: o an söylenen kelime
        lift = 8 * ease((t - a0 + 0.05) / 0.1) if live else 0
        if w.lower().strip(",.:;?!'’") in hl:
            g = 8 if live else 0
            d.rounded_rectangle([x - 10 - g / 2, y - 4 - lift - g / 2, x + wl + 10 + g / 2, y + 86 - lift + g / 2], 10, fill=A(GOLD, pop))
            d.text((x, y - lift), w, font=CAP_F, fill=A(INK, pop))
        else:
            spoken = t >= b0
            col = GOLD if live else (CREAM if spoken else (205, 205, 195))
            d.text((x + 3, y + 4 - lift), w, font=CAP_F, fill=A((0, 0, 0), pop * 0.6))
            d.text((x, y - lift), w, font=CAP_F, fill=A(col, pop), stroke_width=4 if live else 3, stroke_fill=A((0, 0, 0), pop * 0.85))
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
    tt = t + (HOOK_HEAD if first else 0)
    draw_blocks(d, ov, s, tt)
    header(d, s, t, first)
    # ilerleme çubuğu + rozet
    d.rounded_rectangle([60, 120, W - 60, 128], 4, fill=(255, 255, 255, 50))
    d.rounded_rectangle([60, 120, 60 + (W - 120) * (gt / TOTAL), 128], 4, fill=A(GOLD, 1))
    ov.alpha_composite(ROZET, (60, 170))
    d.text((134, 180), "TOUCHLINE VAULT", font=font("xb", 30), fill=A(CREAM, 0.95))
    captions(d, s, t, first)
    if s.get("cta"): cta(d, t)
    if not first: transition(d, t)
    im = Image.alpha_composite(BG, ov).convert("RGB")
    # kamera itişi: sahne başında hafif yakından başlayıp yerine oturur; ilk sahnede yavaş yaklaşma
    z = 1 + 0.06 * (1 - ease(t / (TRANS + 0.2))) if not first else 1 + 0.035 * min(1, t / 3)
    if z > 1.001:
        cw, chh = int(W / z), int(H / z)
        im = im.crop(((W - cw) // 2, (H - chh) // 2, (W - cw) // 2 + cw, (H - chh) // 2 + chh)).resize((W, H), Image.BILINEAR)
    return im

def run(SCENES):
    global CAP_F, BG, ROZET, LOGO
    CAP_F = font("xb", 70)
    BG = make_bg()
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
    bed, sfx = music_bed(SCENES, TOTAL)
    # v3: müzik konuşmanın MUZIK_DB altında kalacak şekilde ölçülerek ayarlanır, konuşurken ayrıca kısılır
    lv, lm = lufs("voice.wav"), lufs(bed)
    g = 10 ** ((lv - MUZIK_DB - lm) / 20); print(f"konuşma {lv:.1f} LUFS, müzik {lm:.1f} -> kazanç {20*math.log10(g):.1f} dB")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "v2.mp4", "-i", "voice.wav", "-i", bed, "-i", sfx,
                    "-filter_complex",
                    "[1:a]aresample=44100,aformat=channel_layouts=stereo,highpass=f=80,acompressor=threshold=0.1:ratio=3:attack=5:release=120,asplit=2[vo][sc];"
                    f"[2:a]volume={g:.5f}[m];[m][sc]sidechaincompress=threshold=0.015:ratio=8:attack=20:release=400[duck];"
                    f"[3:a]volume={g * 2.5:.5f}[fx];[vo][duck][fx]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "video.mp4"], check=True)
    print("ok", round(TOTAL, 2))

MUZIK_DIR = os.path.join(ROOT, "muzik")
MUZIK_DB = 22  # müzik, konuşmadan bu kadar dB (LU) kısık; konuşma anında sidechain ile daha da iner
def lufs(p):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])
def music_bed(SCENES, TOTAL):
    """Müzik altlığı + geçiş efektleri -> bed.wav.
    touchline/muzik/ içinde lisanslı parça (.mp3/.wav/.m4a) varsa bölüm numarasına göre sırayla biri seçilir;
    yoksa sablon/muzik.py telifsiz bir parça üretir. Sahne geçişlerine 'whoosh', ilk kareye 'impact' eklenir."""
    import numpy as np, wave, hashlib
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import muzik as M
    ep = os.path.basename(os.getcwd()); seed = int(hashlib.md5(ep.encode()).hexdigest(), 16) % 1000
    tracks = sorted(f for f in os.listdir(MUZIK_DIR) if f.lower().endswith((".mp3", ".wav", ".m4a"))) if os.path.isdir(MUZIK_DIR) else []
    N = int(TOTAL * M.SR)
    if tracks:
        src = os.path.join(MUZIK_DIR, tracks[seed % len(tracks)]); print("müzik:", tracks[seed % len(tracks)])
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-t", str(TOTAL), "-ac", "1", "-ar", str(M.SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        mus = np.frombuffer(raw, np.float32).astype(np.float64)
        if len(mus) < N: mus = np.tile(mus, N // max(1, len(mus)) + 1)
        mus = mus[:N] / (np.max(np.abs(mus[:N])) + 1e-9) * 0.8
        fo = int(1.2 * M.SR); mus[-fo:] *= np.linspace(1, 0, fo)
    else:
        print("müzik: üretilen (seed", seed, ")"); mus = M.make_calm(TOTAL, seed)[:N]
    sfx = np.zeros(N + M.SR * 2)
    imp = M.impact(seed); sfx[: len(imp)] += imp * 0.35
    t0 = 0.0
    for i, s in enumerate(SCENES[:-1]):
        t0 += s["d"]; w = M.whoosh(0.45, seed + i)
        j = max(0, int((t0 - 0.3) * M.SR)); sfx[j: j + len(w)] += w * 0.45
    M.write_wav("bed.wav", mus); M.write_wav("sfx.wav", sfx[:N])
    return "bed.wav", "sfx.wav"
