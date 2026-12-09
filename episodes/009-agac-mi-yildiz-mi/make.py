# Mercekle Bak – video şablonu (v2: sesle eşzamanlı altyazı, ilk karede görsel, döngülü kapanış)
# Kullanım: bu dosyayı episodes/<NNN-konu>/make.py olarak kopyala, sadece
#   1) SCENES listesini ve
#   2) "BÖLÜME ÖZEL ÇİZİMLER" bölümünü (renkler, yardımcılar, art())
# değiştir. Motor kısmına dokunma.
#   python3 make.py preview  → p0.png (ilk kare, t=0) ... + sheet.png (hepsi yan yana)
#   python3 make.py          → video.mp4
import os, re, sys, math, random, subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
AMBER = (255, 179, 0)
WHITE, GREY, INK = (245, 245, 245), (200, 198, 210), (21, 19, 28)

# ============ SAHNELER ============
# say : vo/s<i>.wav içinde okunan metnin AYNISI (altyazı buradan üretilir; ekranda yazılı haliyle
#       görünür, o yüzden "yüzde on yedi" yerine ekranda "%17" istersen show= ile ver)
# show: (isteğe bağlı) ekranda gösterilecek yazım; kelime sayısı say ile aynı olmalı
#       (gerekirse say içinde kelimeleri tire ile birleştir: "es-oksit" ↔ "S-oksit")
# tag : küçük amber etiket ("" = yok). Sahne 0'da etiket koyma, ilk karede sadece kanca + görsel olsun.
# hook: (sadece sahne 0) ilk kareden itibaren üstte duran büyük soru, en fazla 2 kısa satır.
#       Kaydırma kararı ilk karede verilir: hook + görsel + ilk altyazı t=0'da ekranda olur.
# art : art() içindeki çizim adı.   cta: True → ekranda "Takip et" düğmesi (son sahne)
SCENES = [
    dict(tag="", art="vs", hook="Ağaç mı daha çok,\nyıldız mı?",
         say="Dünya'daki ağaçlar mı daha çok, Samanyolu'ndaki yıldızlar mı?"),
    dict(tag="YILDIZLAR", art="galaxy",
         say="Samanyolu'nda yüz milyar ile dörtyüz milyar arasında yıldız olduğu tahmin ediliyor.",
         show="Samanyolu'nda 100 milyar ile 400 milyar arasında yıldız olduğu tahmin ediliyor."),
    dict(tag="AĞAÇ SAYIMI", art="count",
         say="Bilim insanları, dörtyüz binden fazla orman alanındaki sayımları uydu görüntüleriyle birleştirdi.",
         show="Bilim insanları, 400 binden fazla orman alanındaki sayımları uydu görüntüleriyle birleştirdi."),
    dict(tag="CEVAP", art="bars",
         say="Sonuç: yaklaşık üç trilyon ağaç. Yani ağaçlar, yıldızlardan en az yedi kat fazla.",
         show="Sonuç: yaklaşık 3 trilyon ağaç. Yani ağaçlar, yıldızlardan en az 7 kat fazla."),
    dict(tag="AMA", art="end", cta=True,
         say="Ama insan uygarlığı başladığından beri ağaçların neredeyse yarısı yok oldu. Her gün yeni bir soru için Mercekle Bak'ı takip et. Peki sence,"),
]

# ============ MOTOR (dokunma) ============
LEAD, TAIL, HOOK_HEAD = 0.25, 0.4, 1.2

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
def weight(w):
    return max(1, sum(c in VOW for c in w)) + (0.8 if w[-1] in ",.:;?!" else 0)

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
        d = (t1 - t0) * weight(words[i]) / tot
        out[i] = (t, t + d); t += d

def timings(s, wav):
    dur = probe(wav)
    words = s["say"].split()
    shown = s.get("show", s["say"]).split()
    if len(shown) != len(words):
        raise SystemExit(f"show ile say kelime sayısı farklı: {s['say']!r}")
    segs = speech_segments(wav, dur)
    ph = split_phrases(words)
    tm = [None] * len(words)
    if len(segs) == len(ph):
        for p, (a, b) in zip(ph, segs): spread(p, words, a, b, tm)
    else:
        spread(list(range(len(words))), words, segs[0][0], segs[-1][1], tm)
    return dur, [(shown[i], tm[i][0] + LEAD, tm[i][1] + LEAD) for i in range(len(words))]

CAP_F = font("ExtraBold", 96)
_m = ImageDraw.Draw(Image.new("RGB", (8, 8)))
def chunk(words, maxw=900, maxn=3):
    out, cur = [], []
    for w in words:
        trial = " ".join(x[0] for x in cur + [w])
        if cur and (len(cur) >= maxn or _m.textlength(trial, font=CAP_F) > maxw):
            out.append(cur); cur = []
        cur.append(w)
        if w[0][-1] in ",.:;?!": out.append(cur); cur = []
    if cur: out.append(cur)
    return out

for i, s in enumerate(SCENES):
    dur, ws = timings(s, f"vo/s{i}.wav")
    s["words"], s["chunks"] = ws, chunk(ws)
    s["d"] = round((dur + LEAD + TAIL) * FPS) / FPS
TOTAL = sum(s["d"] for s in SCENES)

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def lerp(a, b, t): return a + (b - a) * t
def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

bg = Image.new("RGB", (W, H)); _px = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    _px.line([(0, y), (W, y)], fill=(int(lerp(18, 16, t)), int(lerp(16, 26, t)), int(lerp(28, 52, t))))
bg = bg.convert("RGBA")
random.seed(4)
STARS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(1.5, 4), random.uniform(0, 6.3)) for _ in range(90)]
def stars(d, gt):
    for x, y, r, ph in STARS:
        yy = (y + gt * 12 * r) % H
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(200, 215, 255, int(60 + 60 * math.sin(gt * 2 + ph))))

def captions(d, s, t, first):
    ch = s["chunks"]; k = None
    for j, c in enumerate(ch):
        if t >= c[0][1] - 0.12 or (first and j == 0): k = j
    if k is None: return
    c = ch[k]
    pop = 1.0 if (first and k == 0 and t < c[0][1]) else ease((t - (c[0][1] - 0.12)) / 0.15)
    sp = d.textlength(" ", font=CAP_F)
    tw = sum(d.textlength(w[0], font=CAP_F) for w in c) + sp * (len(c) - 1)
    x, y = (W - tw) / 2, 640 + (1 - pop) * 40
    cur = max([j for j, (_, a, _) in enumerate(c) if a <= t] or [-1])
    for j, (w, a, b) in enumerate(c):
        col = AMBER if j == cur else WHITE
        d.text((x, y), w, font=CAP_F, fill=col + (int(255 * pop),), stroke_width=8, stroke_fill=INK + (int(255 * pop),))
        x += d.textlength(w, font=CAP_F) + sp

def cta(d, t):
    a = ease((t - 0.3) / 0.4)
    if a <= 0: return
    f = font("ExtraBold", 54); txt = "+ Takip et"; tw = d.textlength(txt, font=f)
    pulse = 1 + 0.04 * math.sin(t * 6)
    w2, h2 = (tw / 2 + 50) * pulse, 52 * pulse
    d.rounded_rectangle([W / 2 - w2, 860 - h2, W / 2 + w2, 860 + h2], int(h2), fill=AMBER + (int(255 * a),))
    d.text((W / 2 - tw / 2, 860 - 34), txt, font=f, fill=INK + (int(255 * a),))

# ============ BÖLÜME ÖZEL ÇİZİMLER (her bölümde değiştir) ============
# Çizim alanı: y 960-1780 (üstte etiket ~300 ve altyazı ~640-760 var). art(d, s, t) her karede çağrılır;
# her 2-3 sn'de ekranda yeni bir şey olsun. Sahne 0'da t zaten 1.2 sn ileriden başlar: ilk kare boş kalmaz.
LEAF, LEAF2, TRUNK, STAR, BLUE = (80, 200, 120), (50, 160, 95), (130, 90, 60), (255, 225, 120), (110, 180, 255)

def label(d, x, y, txt, f, col, a):
    a = max(0.0, min(1.0, a))
    tw = d.textlength(txt, font=f); d.text((x - tw / 2, y), txt, font=f, fill=col + (int(255 * a),))

def tree(d, x, y, s, a=1.0):
    a = max(0.0, min(1.0, a))
    if a < 0.02: return
    A = int(255 * a)
    d.rectangle([x - 18 * s, y - 40 * s, x + 18 * s, y + 90 * s], fill=TRUNK + (A,))
    for k, (dy, r) in enumerate([(-60, 95), (-150, 75), (-225, 52)]):
        d.ellipse([x - r * s, y + (dy - r * 0.8) * s, x + r * s, y + (dy + r * 0.8) * s], fill=(LEAF if k % 2 else LEAF2) + (A,))

def star(d, x, y, r, a=1.0, rot=0.0, col=STAR):
    a = max(0.0, min(1.0, a))
    if a < 0.02: return
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        ang = rot - math.pi / 2 + k * math.pi / 5
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    d.polygon(pts, fill=col + (int(255 * a),))

def art(d, s, t):
    a = ease(t / 0.6)
    kind = s["art"]
    if kind == "vs":
        bob = 15 * math.sin(t * 3)
        tree(d, 230, 1330 + bob, 1.3, a)
        star(d, 850, 1250 - bob, 130, a, rot=t * 0.8)
        for m in range(6):
            ph = (t * 0.5 + m / 6) % 1
            star(d, 640 + 320 * ph * math.cos(m * 1.7), 1250 - 260 * ph * math.sin(m * 1.1 + 1), 18, a * (1 - ph), rot=t)
        fv = font("ExtraBold", 84)
        k = ease((t - 0.3) / 0.4)
        sc = 1 + 0.08 * math.sin(t * 8)
        r = 75 * sc
        d.ellipse([540 - r, 1250 - r, 540 + r, 1250 + r], fill=AMBER + (int(255 * k),))
        label(d, 540, 1250 - 52, "VS", fv, INK, k)
        f = font("ExtraBold", 64)
        label(d, 230, 1560, "AĞAÇLAR", f, LEAF, ease((t - 0.5) / 0.4))
        label(d, 850, 1560, "YILDIZLAR", f, STAR, ease((t - 0.7) / 0.4))
        q = ease((t - 2.0) / 0.4)
        label(d, 540, 1650, "?", font("ExtraBold", 120), AMBER, q * (0.7 + 0.3 * math.sin(t * 6)))
    elif kind == "galaxy":
        cx, cy = 540, 1300
        n = int(420 * ease(t / 1.6))
        random.seed(11)
        for m in range(420):
            arm = m % 2; u = random.random(); rr = 30 + 330 * u
            ang = arm * math.pi + u * 5.0 + t * 0.5 + random.uniform(-0.35, 0.35)
            if m >= n: continue
            x = cx + rr * math.cos(ang); y = cy + rr * math.sin(ang) * 0.55
            sz = random.uniform(2, 6)
            col = mix(STAR, WHITE, random.random())
            d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=col + (int(230 * a),))
        d.ellipse([cx - 55, cy - 35, cx + 55, cy + 35], fill=(255, 240, 200, int(220 * a)))
        k = ease((t - 1.0) / 0.5)
        v = round(lerp(100, 400, ease((t - 1.6) / 1.4)))
        d.rounded_rectangle([200, 1620, 880, 1740], 40, fill=(30, 30, 55, int(230 * k)), outline=STAR + (int(255 * k),), width=4)
        label(d, 540, 1640, f"100 - {v} milyar", font("ExtraBold", 66), STAR, k)
    elif kind == "count":
        cx, cy, R = 540, 1330, 300
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(40, 90, 160, int(255 * a)))
        land = [(-150, -90, 110, 80), (60, -150, 150, 90), (90, 60, 120, 110), (-140, 90, 90, 100), (-40, -10, 70, 60)]
        for (dx, dy, rx, ry) in land:
            d.ellipse([cx + dx - rx, cy + dy - ry, cx + dx + rx, cy + dy + ry], fill=LEAF2 + (int(255 * a),))
        random.seed(5)
        n = int(60 * ease((t - 0.5) / 2.5))
        pts = []
        while len(pts) < 60:
            dx, dy, rx, ry = random.choice(land)
            u, w = random.uniform(-1, 1), random.uniform(-1, 1)
            if u * u + w * w < 0.8: pts.append((cx + dx + u * rx, cy + dy + w * ry))
        for (x, y) in pts[:n]:
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=AMBER + (255,))
        ang = t * 1.3
        sx, sy = cx + 400 * math.cos(ang), cy + 160 * math.sin(ang) - 60
        k = ease((t - 0.3) / 0.5)
        d.arc([cx - 400, cy - 220, cx + 400, cy + 100], 0, 360, fill=(255, 255, 255, int(70 * k)), width=3)
        d.rectangle([sx - 22, sy - 16, sx + 22, sy + 16], fill=(210, 215, 225, int(255 * k)))
        d.rectangle([sx - 70, sy - 10, sx - 28, sy + 10], fill=BLUE + (int(255 * k),))
        d.rectangle([sx + 28, sy - 10, sx + 70, sy + 10], fill=BLUE + (int(255 * k),))
        if math.sin(ang) > 0:
            d.polygon([(sx, sy + 16), (sx - 60, sy + 140), (sx + 60, sy + 140)], fill=(255, 179, 0, int(60 * k)))
        f = font("Bold", 50)
        label(d, 540, 1680, "400.000+ orman alanı", f, AMBER, ease((t - 1.2) / 0.5))
    elif kind == "bars":
        base = 1720
        k1 = ease((t - 0.2) / 1.2); k2 = ease((t - 0.6) / 0.6)
        hT, hS = 640 * k1, 640 * (0.4 / 3.04) * k2
        d.rounded_rectangle([170, base - hT, 470, base], 20, fill=LEAF + (int(255 * a),))
        d.rounded_rectangle([610, base - max(hS, 10), 910, base], 20, fill=STAR + (int(255 * a),))
        for m in range(int(6 * k1)):
            tree(d, 320, base - 60 - m * 100, 0.32, a)
        star(d, 760, base - hS - 40, 30, k2, rot=t)
        f = font("ExtraBold", 58); f2 = font("Bold", 44)
        label(d, 320, base - hT - 80, "~3 trilyon", f, LEAF, k1)
        label(d, 760, base - hS - 190, "en fazla", f2, STAR, k2)
        label(d, 760, base - hS - 140, "400 milyar", f2, STAR, k2)
        z = ease((t - 2.6) / 0.4)
        if z > 0:
            sc = 1 + 0.06 * math.sin(t * 7); r = 95 * sc
            d.ellipse([760 - r, 1080 - r, 760 + r, 1080 + r], fill=AMBER + (int(255 * z),))
            label(d, 760, 1080 - 60, "7x", font("ExtraBold", 100), INK, z)
    elif kind == "end":
        random.seed(8)
        for r in range(3):
            for c in range(6):
                x, y = 125 + c * 166, 1260 + r * 190
                gone = (r * 6 + c) % 2 == 1
                fade = 1 - ease((t - 0.8 - 0.06 * (r * 6 + c)) / 0.5) if gone else 1
                tree(d, x, y, 0.55, a * max(0.0, fade))
                if gone and fade < 0.9:
                    d.rectangle([x - 16, y + 20, x + 16, y + 50], fill=TRUNK + (int(255 * a),))
        k = ease((t - 2.2) / 0.4)
        d.rounded_rectangle([290, 970, 790, 1050], 40, fill=(230, 100, 90, int(230 * k)))
        label(d, 540, 978, "yaklaşık %46", font("ExtraBold", 56), WHITE, k)


# ============ KARE + RENDER (dokunma) ============
def frame(i, t, t0):
    s = SCENES[i]; gt = t0 + t
    im = bg.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    stars(d, gt)
    art(d, s, t + (HOOK_HEAD if i == 0 else 0))
    d.rounded_rectangle([60, 140, W - 60, 152], 6, fill=(255, 255, 255, 60))
    d.rounded_rectangle([60, 140, 60 + (W - 120) * (gt / TOTAL), 152], 6, fill=WHITE + (255,))
    if s.get("tag"):
        a = ease(t / 0.3); f = font("Bold", 46); w = d.textlength(s["tag"], font=f)
        d.rounded_rectangle([(W - w) / 2 - 30, 300 - 14, (W + w) / 2 + 30, 300 + 60], 30, fill=AMBER + (int(255 * a),))
        d.text(((W - w) / 2, 300 - 2), s["tag"], font=f, fill=INK + (int(255 * a),))
    if s.get("hook"):
        fh = font("ExtraBold", 84); y = 250
        for ln in s["hook"].split("\n"):
            w = d.textlength(ln, font=fh)
            d.text(((W - w) / 2, y), ln, font=fh, fill=AMBER + (255,), stroke_width=6, stroke_fill=INK + (255,))
            y += 104
    captions(d, s, t, i == 0)
    if s.get("cta"): cta(d, t)
    return Image.alpha_composite(im, ov).convert("RGB")

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "preview":
    t0, shots = 0, []
    for i, s in enumerate(SCENES):
        if i == 0: shots.append(frame(0, 0.0, 0))          # ilk kare: kaydırma kararı burada verilir
        shots.append(frame(i, s["d"] * 0.6, t0)); t0 += s["d"]
    for k, im in enumerate(shots): im.save(f"p{k}.png")
    sh = Image.new("RGB", (360 * len(shots), 640))
    for k, im in enumerate(shots): sh.paste(im.resize((360, 640)), (360 * k, 0))
    sh.save("sheet.png"); print("preview", len(shots), "kare, toplam", round(TOTAL, 2), "sn")
    sys.exit()

os.makedirs("parts", exist_ok=True)
t0 = 0
for i, s in enumerate(SCENES):
    tmp, out = f"parts/s{i}.tmp.mp4", f"parts/s{i}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                          "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(int(round(s["d"] * FPS))):
        p.stdin.write(frame(i, k / FPS, t0).tobytes())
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
# müzik yatağı sabit seviyede: başta/sonda fade yok → video başa döndüğünde döngü kesintisiz hissedilir
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "v2.mp4", "-i", "voice.wav", "-f", "lavfi", "-i",
                f"aevalsrc=0.03*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*0.25*t))+0.02*sin(2*PI*330*t):s=44100:d={TOTAL}",
                "-filter_complex", "[2:a]volume=0.5[bed];[1:a]volume=1.6[vo];[vo][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "video.mp4"], check=True)
print("ok", round(TOTAL, 2))
