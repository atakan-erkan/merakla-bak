import os
import subprocess, os, math, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
AMBER = (255, 179, 0)
BLUE, SKY, RED, ORANGE, VIOLET = (70, 150, 255), (110, 180, 255), (240, 70, 60), (255, 140, 40), (150, 90, 230)
WHITE, GREY, INK = (245, 245, 245), (200, 198, 210), (21, 19, 28)
RAINBOW = [(150, 90, 230), (70, 110, 240), (70, 170, 255), (80, 200, 120), (250, 220, 60), (255, 150, 40), (240, 70, 60)]

SCENES = [
    dict(d=4.5, tag="", big="Kesene kadar yok!", body="Seni ağlatan gaz,\nsoğanı kesene kadar\nortada yok.", q="Peki nereden çıkıyor?", art="chop"),
    dict(d=5.0, tag="HÜCRE", big="Hücreler yırtılır", body="Bıçak hücreleri parçalayınca\nenzimler kükürtlü\nmaddelerle buluşur.", art="cells"),
    dict(d=5.0, tag="GAZ", big="Uçucu bir gaz", body="Tepkime havaya karışan\npropantial-S-oksit üretir.", art="gas"),
    dict(d=5.0, tag="GÖZ", big="Sinirler uyarılır", body="Gaz gözdeki suyla tepkimeye\ngirer, gözyaşı bezleri\ndevreye girer.", art="eye"),
    dict(d=5.0, tag="İPUCU", big="Keskin bıçak", body="Daha az ezilen hücre,\ndaha az gözyaşı.", q="Mercekle Bak'ı takip et", art="end"),
]
import subprocess as _sp
LEAD = 0.25
for _i, _s in enumerate(SCENES):
    _d = float(_sp.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"vo/s{_i}.wav"]))
    _s["d"] = round((_d + LEAD + 0.4) * 30) / 30
TOTAL = sum(s["d"] for s in SCENES)

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def lerp(a, b, t): return a + (b - a) * t
def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

# ---------- static layers ----------
bg = Image.new("RGB", (W, H)); px = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    px.line([(0, y), (W, y)], fill=(int(lerp(18, 16, t)), int(lerp(16, 26, t)), int(lerp(28, 52, t))))
bg = bg.convert("RGBA")
import random
random.seed(4)
STARS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(1.5, 4), random.uniform(0, 6.3)) for _ in range(90)]

def stars(d, gt):
    for x, y, r, ph in STARS:
        yy = (y + gt * 12 * r) % H
        a = int(60 + 60 * math.sin(gt * 2 + ph))
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(200, 215, 255, a))

# ---------- drawing helpers ----------
def centered(d, y, text, f, fill, alpha, spacing=18):
    for ln in text.split("\n"):
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2, y), ln, font=f, fill=fill + (int(255 * alpha),))
        y += f.size + spacing
    return y

def sun(d, cx, cy, r, t, col=(255, 200, 40), a=1.0):
    for k in range(12):
        ang = k * math.pi / 6 + t * 0.6
        r1, r2 = r + 18, r + 50 + 10 * math.sin(t * 4 + k)
        d.line([(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)), (cx + r2 * math.cos(ang), cy + r2 * math.sin(ang))], fill=col + (int(220 * a),), width=10)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (int(255 * a),))

def arrow(d, x0, y0, x1, y1, col, a, w=8):
    d.line([(x0, y0), (x1, y1)], fill=col + (int(255 * a),), width=w)
    ang = math.atan2(y1 - y0, x1 - x0); L = 22
    d.polygon([(x1, y1), (x1 - L * math.cos(ang - 0.5), y1 - L * math.sin(ang - 0.5)), (x1 - L * math.cos(ang + 0.5), y1 - L * math.sin(ang + 0.5))], fill=col + (int(255 * a),))

def molecule(d, x, y, lab, t, s=1.0, a=1.0):
    j = 6 * math.sin(t * 7 + x)
    r = 30 * s
    c = (150, 200, 255) if lab == "N₂" else (255, 140, 140)
    d.ellipse([x - r * 1.6 + j, y - r, x + r * 0.4 + j, y + r], fill=c + (int(220 * a),))
    d.ellipse([x - r * 0.4 - j, y - r, x + r * 1.6 - j, y + r], fill=c + (int(220 * a),))
    f = font("Bold", int(34 * s)); tw = d.textlength(lab, font=f)
    d.text((x - tw / 2, y + r + 8), lab, font=f, fill=GREY + (int(255 * a),))

def wave(d, y, amp, wl, col, t, x0=80, x1=1000, speed=300, a=1.0):
    pts = [(x, y + amp * math.sin(2 * math.pi * (x - t * speed) / wl)) for x in range(x0, x1, 6)]
    d.line(pts, fill=col + (int(255 * a),), width=10, joint="curve")

def bar(d, x, base, w, h, col, a):
    if h > 2: d.rounded_rectangle([x - w / 2, base - h, x + w / 2, base], 14, fill=col + (int(255 * a),))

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

def frame(s, t, t0):
    gt = t0 + t
    im = bg.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    stars(d, gt)
    art(d, s, t)
    d.rounded_rectangle([60, 140, W - 60, 152], 6, fill=(255, 255, 255, 60))
    d.rounded_rectangle([60, 140, 60 + (W - 120) * (gt / TOTAL), 152], 6, fill=WHITE + (255,))
    y = 300
    if s["tag"]:
        a = ease(t / 0.35); f = font("Bold", 46); w = d.textlength(s["tag"], font=f)
        d.rounded_rectangle([(W - w) / 2 - 30, y - 14, (W + w) / 2 + 30, y + 60], 30, fill=AMBER + (int(255 * a),))
        d.text(((W - w) / 2, y - 2), s["tag"], font=f, fill=INK + (int(255 * a),))
        y += 110
    else:
        y += 40
    a = ease((t - 0.1) / 0.5)
    fb = font("ExtraBold", 100 if len(s["big"]) < 16 else 86)
    y = centered(d, y + (1 - a) * 60, s["big"], fb, WHITE, a) + 40
    a = ease((t - 0.6) / 0.6)
    y = centered(d, y, s["body"], font("Medium", 52), GREY, a, 18) + 40
    if s.get("q"):
        a = ease((t - 1.6) / 0.5)
        centered(d, y + (1 - a) * 30, s["q"], font("Bold", 56), AMBER, a)
    return Image.alpha_composite(im, ov).convert("RGB")

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "preview":
    t0 = 0
    for i, s in enumerate(SCENES):
        frame(s, s["d"] * 0.7, t0).save(f"p{i}.png"); t0 += s["d"]
    sys.exit()

os.makedirs("parts", exist_ok=True)
t0 = 0
for i, s in enumerate(SCENES):
    tmp, out = f"parts/s{i}.tmp.mp4", f"parts/s{i}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                          "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(int(round(s["d"] * FPS))):
        p.stdin.write(frame(s, k / FPS, t0).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    t0 += s["d"]
with open("parts/list.txt", "w") as fh:
    for i in range(len(SCENES)): fh.write(f"file 's{i}.mp4'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "parts/list.txt", "-c", "copy", "v2.mp4"], check=True)
# narration: each clip delayed by LEAD and padded to its scene length, then joined
inputs, filt = [], []
for i, sc in enumerate(SCENES):
    inputs += ["-i", f"vo/s{i}.wav"]
    filt.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,adelay={int(LEAD*1000)},apad,atrim=0:{sc['d']}[v{i}]")
filt.append("".join(f"[v{i}]" for i in range(len(SCENES))) + f"concat=n={len(SCENES)}:v=0:a=1[voice]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[voice]", "voice.wav"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "v2.mp4", "-i", "voice.wav", "-f", "lavfi", "-i",
                f"aevalsrc=0.03*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*0.25*t))+0.02*sin(2*PI*330*t):s=44100:d={TOTAL}",
                "-filter_complex", f"[2:a]volume=0.5,afade=t=in:d=1,afade=t=out:st={TOTAL-1.5}:d=1.5[bed];[1:a]volume=1.6[vo];[vo][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "video.mp4"], check=True)
print("ok", TOTAL)
