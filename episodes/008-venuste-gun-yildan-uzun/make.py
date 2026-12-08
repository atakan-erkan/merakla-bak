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
    dict(tag="", art="intro", hook="Bir gün, bir yıldan\nuzun olabilir mi?",
         say="Venüs'te bir gün, aslında bir yıldan daha uzun sürer."),
    dict(tag="BİR GÜN", art="spin",
         say="Venüs, kendi etrafındaki tek bir turunu iki-yüz-kırk-üç Dünya gününde tamamlar.",
         show="Venüs, kendi etrafındaki tek bir turunu 243 Dünya gününde tamamlar."),
    dict(tag="BİR YIL", art="orbit",
         say="Güneş'in etrafındaki turu ise yalnızca iki-yüz-yirmi-beş gün sürer.",
         show="Güneş'in etrafındaki turu ise yalnızca 225 gün sürer."),
    dict(tag="TERS DÖNÜŞ", art="west",
         say="Üstelik ters yöne döner. Orada Güneş batıdan doğar, doğudan batar."),
    dict(tag="SONUÇ", art="end", cta=True,
         say="Yani Venüs'te yıl, gün bitmeden biter. Her gün yeni bir soru için Mercekle Bak'ı takip et. Şimdi tekrar düşün:"),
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
VEN, VEN2, VEN3, SUN, EARTH, ORBIT, GREEN, RED = (236, 190, 110), (214, 150, 80), (250, 222, 160), (255, 200, 40), (80, 150, 255), (150, 150, 190), (80, 200, 120), (230, 100, 90)

def label(d, x, y, txt, f, col, a):
    a = max(0.0, min(1.0, a))
    tw = d.textlength(txt, font=f); d.text((x - tw / 2, y), txt, font=f, fill=col + (int(255 * a),), stroke_width=4, stroke_fill=INK + (int(255 * a),))

def sun(d, cx, cy, r, t, a=1.0):
    A = int(255 * a)
    for k in range(12):
        ang = k * math.pi / 6 + t * 0.5
        r1, r2 = r + 14, r + 40 + 8 * math.sin(t * 4 + k)
        d.line([(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)), (cx + r2 * math.cos(ang), cy + r2 * math.sin(ang))], fill=SUN + (int(220 * a),), width=9)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SUN + (A,))

def venus(d, cx, cy, r, rot, a=1.0):
    # rot: dönüş fazı (radyan). Bulut bantları ve lekeler yüzeyde kayar → dönüş hissi
    A = int(255 * a)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=VEN + (A,))
    for k in range(5):
        yy = cy - r * 0.7 + k * r * 0.35
        hw = math.sqrt(max(0, r * r - (yy - cy) ** 2)) * 0.92
        off = math.sin(rot + k * 1.3) * hw * 0.25
        d.line([(cx - hw + abs(off), yy), (cx + hw - abs(off), yy)], fill=(VEN2 if k % 2 else VEN3) + (int(150 * a),), width=max(3, int(r * 0.12)))
    for m in range(6):
        ph = rot + m * math.pi / 3
        if math.cos(ph) <= 0: continue
        lat = (m % 3 - 1) * 0.45
        x = cx + r * math.sin(ph) * math.cos(lat); y = cy + r * math.sin(lat)
        rr = r * 0.13 * (0.4 + 0.6 * math.cos(ph))
        d.ellipse([x - rr, y - rr * 0.7, x + rr, y + rr * 0.7], fill=VEN2 + (int(200 * a),))
    d.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=(255, 235, 190, int(120 * a)), width=4)

def curved_arrow(d, cx, cy, rx, ry, a0, a1, col, a, w=8):
    if a <= 0.02: return
    A = int(255 * a)
    pts = [(cx + rx * math.cos(math.radians(g)), cy + ry * math.sin(math.radians(g))) for g in [a0 + (a1 - a0) * k / 30 for k in range(31)]]
    d.line(pts, fill=col + (A,), width=w, joint="curve")
    (x1, y1), (x0, y0) = pts[-1], pts[-3]
    ang = math.atan2(y1 - y0, x1 - x0); L = 26
    d.polygon([(x1, y1), (x1 - L * math.cos(ang - 0.5), y1 - L * math.sin(ang - 0.5)), (x1 - L * math.cos(ang + 0.5), y1 - L * math.sin(ang + 0.5))], fill=col + (A,))

def counter(d, x, y, v, unit, col, a, size=110):
    label(d, x, y, f"{int(v)} {unit}", font("ExtraBold", size), col, a)

def art(d, s, t):
    a = ease(t / 0.6)
    kind = s["art"]
    if kind == "intro":
        sun(d, 190, 1330, 90, t, a)
        d.ellipse([190 - 600, 1330 - 230, 190 + 600, 1330 + 230], outline=ORBIT + (int(110 * a),), width=3)
        g = 0.35 * t
        vx, vy = 190 + 600 * math.cos(g - 0.6), 1330 + 230 * math.sin(g - 0.6)
        venus(d, vx, vy, 150, t * 0.4, a)
        k = ease((t - 2.2) / 0.4)
        if k > 0:
            f = font("ExtraBold", 96)
            label(d, 300, 1640, "GÜN", f, AMBER, k)
            label(d, 540, 1640, ">", f, WHITE, k * (0.7 + 0.3 * math.sin(t * 8)))
            label(d, 780, 1640, "YIL", f, SUN, k)
    elif kind == "spin":
        venus(d, 540, 1320, 240, t * 0.9, a)
        curved_arrow(d, 540, 1320, 310, 110, 200, 340, AMBER, ease((t - 0.6) / 0.5))
        k = ease((t - 0.3) / 3.2)
        counter(d, 540, 1630, 243 * k, "gün", AMBER, ease((t - 0.2) / 0.4))
        label(d, 540, 975, "kendi etrafında 1 tur", font("Bold", 50), GREY, ease((t - 1.0) / 0.5))
    elif kind == "orbit":
        cx, cy, rx, ry = 540, 1330, 390, 190
        sun(d, cx, cy, 80, t, a)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=ORBIT + (int(110 * a),), width=3)
        k = ease((t - 0.2) / 3.0)
        g = -math.pi / 2 + 2 * math.pi * k
        if k > 0.01:
            pts = [(cx + rx * math.cos(-math.pi / 2 + 2 * math.pi * k * j / 60), cy + ry * math.sin(-math.pi / 2 + 2 * math.pi * k * j / 60)) for j in range(61)]
            d.line(pts, fill=AMBER + (int(230 * a),), width=8, joint="curve")
        venus(d, cx + rx * math.cos(g), cy + ry * math.sin(g), 70, t * 0.3, a)
        counter(d, 540, 1610, 225 * k, "gün", SUN, ease((t - 0.1) / 0.4))
        label(d, 540, 975, "Güneş etrafında 1 tur", font("Bold", 50), GREY, ease((t - 0.8) / 0.5))
    elif kind == "west":
        hy = 1560
        k = max(0.0, min(1.0, (t - 1.2) / 3.6))
        # batıdan (sol) doğar, gökyüzünde ilerler, doğuda (sağ) batar
        sx, sy = 540 - 400 * math.cos(math.pi * k), hy + 40 - 560 * math.sin(math.pi * k)
        sun(d, sx, sy, 70, t, a)
        d.rectangle([60, hy, W - 60, hy + 8], fill=(160, 120, 80, int(255 * a)))
        d.polygon([(60, hy + 8), (W - 60, hy + 8), (W - 60, 1760), (60, 1760)], fill=(70, 50, 40, int(255 * a)))
        f = font("ExtraBold", 64)
        label(d, 200, 1610, "BATI", f, AMBER, ease((t - 0.3) / 0.4))
        label(d, 880, 1610, "DOĞU", f, GREY, ease((t - 0.5) / 0.4))
        label(d, 540, 1680, "ters dönüş", font("Bold", 48), AMBER, ease((t - 0.6) / 0.4))
    elif kind == "end":
        f = font("ExtraBold", 64)
        for j, (lab, val, col) in enumerate([("GÜN", 243, AMBER), ("YIL", 225, SUN)]):
            k = ease((t - 0.2 - j * 0.5) / 1.0)
            y = 1150 + j * 260
            label(d, 170, y + 10, lab, f, col, k)
            wbar = 620 * val / 243 * k
            if wbar > 4: d.rounded_rectangle([290, y, 290 + wbar, y + 100], 24, fill=col + (int(255 * min(1, k * 2)),))
            label(d, 600, y + 120, f"{val} gün", font("Bold", 48), WHITE, k)
        k3 = ease((t - 1.8) / 0.4)
        venus(d, 900, 1620, 90, t * 0.5, k3)
        label(d, 420, 1640, "GÜN > YIL", font("ExtraBold", 80), GREEN, k3 * (0.75 + 0.25 * math.sin(t * 6)))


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
