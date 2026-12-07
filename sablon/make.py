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
    dict(tag="", art="chop", hook="Soğan seni\nneden ağlatır?",
         say="Soğan, sen onu kesene kadar seni ağlatan gazı içermez."),
    dict(tag="HÜCRE", art="cells",
         say="Bıçak hücreleri parçalayınca, içlerindeki enzimler kükürtlü maddelerle karşılaşır."),
    dict(tag="GAZ", art="gas",
         say="Bu tepkime havaya karışan uçucu bir gaz üretir: propantiyal es-oksit.",
         show="Bu tepkime havaya karışan uçucu bir gaz üretir: propantial S-oksit."),
    dict(tag="GÖZ", art="eye",
         say="Gaz gözündeki suyla tepkimeye girip sinirleri uyarır. Gözyaşı bezlerin de hemen devreye girer."),
    dict(tag="İPUCU", art="end", cta=True,
         say="Çok keskin bir bıçak daha az hücre ezer, yani daha az gözyaşı. Her gün yeni bir bilgi için Mercekle Bak'ı takip et."),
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
ONION, ONION2, SKIN, ENZ, SULF, GAS, TEAR, STEEL = (235, 215, 235), (205, 160, 200), (170, 90, 130), (255, 179, 0), (200, 230, 80), (190, 240, 160), (110, 180, 255), (200, 205, 215)

def label(d, x, y, txt, f, col, a):
    tw = d.textlength(txt, font=f); d.text((x - tw / 2, y), txt, font=f, fill=col + (int(255 * a),))

def onion(d, cx, cy, s, a=1.0, cut=False):
    A = int(255 * a)
    if cut:
        for k in range(6):
            r = 200 * s * (1 - k * 0.15)
            d.ellipse([cx - r, cy - r * 0.95, cx + r, cy + r * 0.95], fill=(ONION if k % 2 else ONION2) + (A,))
        return
    d.ellipse([cx - 200 * s, cy - 180 * s, cx + 200 * s, cy + 200 * s], fill=SKIN + (A,))
    d.polygon([(cx - 40 * s, cy - 160 * s), (cx, cy - 300 * s), (cx + 40 * s, cy - 160 * s)], fill=SKIN + (A,))
    for k in range(3):
        d.arc([cx - (150 - k * 45) * s, cy - 170 * s, cx + (150 - k * 45) * s, cy + 190 * s], 200, 340, fill=mix(SKIN, WHITE, 0.35) + (A,), width=max(2, int(6 * s)))
    for k in range(5):
        d.line([(cx - 40 * s + k * 20 * s, cy + 195 * s), (cx - 50 * s + k * 25 * s, cy + 240 * s)], fill=(230, 220, 200, A), width=max(2, int(5 * s)))

def knife(d, x, y, s, a, sharp=True):
    A = int(255 * a)
    d.polygon([(x, y), (x + 360 * s, y), (x + 360 * s, y + 70 * s), (x + (60 if sharp else 20) * s, y + 70 * s)], fill=STEEL + (A,))
    if not sharp: d.line([(x + 20 * s, y + 70 * s), (x + 360 * s, y + 70 * s)], fill=(120, 120, 130, A), width=max(3, int(10 * s)))
    d.rounded_rectangle([x + 360 * s, y - 5 * s, x + 560 * s, y + 60 * s], int(20 * s), fill=(60, 40, 30, A))

def drop(d, x, y, s, a, col=TEAR):
    A = int(255 * a)
    d.ellipse([x - 22 * s, y - 10 * s, x + 22 * s, y + 34 * s], fill=col + (A,))
    d.polygon([(x - 20 * s, y + 6 * s), (x, y - 40 * s), (x + 20 * s, y + 6 * s)], fill=col + (A,))

def puff(d, x, y, r, a):
    a = max(0.0, min(1.0, a))
    if a < 0.03: return
    r = r * (0.3 + 0.7 * a)
    d.ellipse([x - r, y - r, x + r, y + r], fill=mix((22, 22, 42), GAS, 0.55) + (255,))

def art(d, s, t):
    a = ease(t / 0.6)
    kind = s["art"]
    if kind == "chop":
        onion(d, 540, 1380, 1.0, a)
        k = ease((t - 0.8) / 0.8)
        knife(d, 600 - 400 * k, 1000 + 330 * k, 1.0, ease((t - 0.4) / 0.4))
        k2 = ease((t - 1.8) / 0.4)
        for i in range(3):
            puff(d, 360 + i * 180, 1150 - 60 * math.sin(t * 2 + i) - 80 * (t - 1.8), 50, k2 * 0.8)
        if k2 > 0: label(d, 540, 1680, "?", font("ExtraBold", 140), AMBER, ease((t - 2.4) / 0.4))
    elif kind == "cells":
        cut = ease((t - 0.6) / 1.0)
        for r in range(4):
            for c in range(5):
                x0, y0 = 120 + c * 170, 1050 + r * 150
                broken = abs(c - 2) <= 0 and cut > 0
                col = mix(ONION, ONION2, (r + c) % 2 * 0.6)
                off = 20 * cut if c >= 3 else (-20 * cut if c <= 2 else 0)
                d.rounded_rectangle([x0 + off, y0, x0 + 150 + off, y0 + 130], 22, fill=col + (int(200 * a),), outline=(255, 255, 255, int(120 * a)), width=3)
        d.line([(540 - 10, 1000), (540 - 10 + 0, 1000 + 680 * cut)], fill=STEEL + (int(255 * cut),), width=10)
        k = ease((t - 1.4) / 0.6)
        for m in range(14):
            ph = (t * 0.4 + m / 14) % 1
            side = -1 if m % 2 else 1
            x = 530 + side * (260 - 230 * ph * k) + 30 * math.sin(t * 5 + m)
            y = 1080 + (m * 97) % 560
            col = ENZ if m % 2 else SULF
            d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=col + (int(255 * k),))
        k3 = ease((t - 2.4) / 0.5)
        label(d, 300, 1690, "enzim", font("Bold", 46), ENZ, k3)
        label(d, 780, 1690, "kükürtlü madde", font("Bold", 46), SULF, k3)
    elif kind == "gas":
        onion(d, 540, 1560, 0.9, a, cut=True)
        for m in range(18):
            ph = (t * 0.35 + m / 18) % 1
            x = 540 + 260 * math.sin(m * 2.3) * (0.4 + ph) + 30 * math.sin(t * 3 + m)
            y = 1450 - 520 * ph
            al = a * min(1, ph * 5) * min(1, (1 - ph) * 3) * ease((t - 0.4) / 0.6)
            puff(d, x, y, 30 + 40 * ph, al)
        k = ease((t - 1.6) / 0.5)
        d.rounded_rectangle([230, 960, 850, 1060], 50, fill=(190, 240, 160, int(50 * k)), outline=GAS + (int(255 * k),), width=4)
        label(d, 540, 975, "havaya karışır", font("ExtraBold", 58), AMBER, k)
    elif kind == "eye":
        cx, cy = 540, 1250
        blink = 1 - 0.85 * max(0, math.sin(max(0, t - 2.0) * 3)) ** 8
        A = int(255 * a)
        d.ellipse([cx - 300, cy - 150 * blink, cx + 300, cy + 150 * blink], fill=(240, 240, 245, A))
        if blink > 0.4:
            d.ellipse([cx - 95, cy - 95 * blink, cx + 95, cy + 95 * blink], fill=(90, 140, 90, A))
            d.ellipse([cx - 40, cy - 40 * blink, cx + 40, cy + 40 * blink], fill=INK + (A,))
        red = ease((t - 1.2) / 1.0)
        for k in range(4):
            yy = cy - 60 + k * 40
            d.line([(cx - 290 + 10 * k, yy), (cx - 200, yy + 10), (cx - 150, yy - 5)], fill=(230, 80, 80, int(200 * red)), width=4)
            d.line([(cx + 290 - 10 * k, yy), (cx + 200, yy + 10), (cx + 150, yy - 5)], fill=(230, 80, 80, int(200 * red)), width=4)
        for m in range(8):
            ph = (t * 0.5 + m / 8) % 1
            x = cx - 450 + 300 * ph + 40 * math.sin(m); y = 1600 - 330 * ph + 30 * math.sin(m * 3)
            puff(d, x, y, 26, a * ease((t - 0.3) / 0.5) * (1 - ph))
        z = ease((t - 1.0) / 0.4)
        if z > 0:
            pts = [(cx + 330, cy - 260), (cx + 380, cy - 200), (cx + 340, cy - 170), (cx + 400, cy - 100)]
            d.line(pts, fill=AMBER + (int(255 * z * (0.6 + 0.4 * math.sin(t * 12))),), width=12)
        k = ease((t - 1.8) / 0.4)
        for m in range(4):
            ph = (t * 0.8 + m / 4) % 1
            drop(d, cx - 220 + m * 30, cy + 150 + 380 * ph, 1.0, k * (1 - ph))
            drop(d, cx + 220 - m * 30, cy + 150 + 380 * ((ph + 0.5) % 1), 1.0, k * (1 - (ph + 0.5) % 1))
    elif kind == "end":
        for j, (x, sharp, n, lab, col) in enumerate([(280, False, 8, "kör", (230, 100, 90)), (800, True, 2, "keskin", (80, 200, 120))]):
            k = ease((t - 0.2 - j * 0.6) / 0.5)
            onion(d, x, 1480, 0.55, k, cut=True)
            knife(d, x - 180, 1150 + 20 * math.sin(t * 6 + j), 0.6, k, sharp)
            for m in range(n):
                ph = (t * 0.7 + m / n) % 1
                drop(d, x - 120 + (m * 37) % 240, 1300 - 250 * (1 - ph) - 40, 0.8, k * 0.9 * min(1, ph * 4))
            label(d, x, 1660, lab, font("Bold", 50), col, k)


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
