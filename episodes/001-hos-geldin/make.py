import subprocess, os, math, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/"
_fc = {}
def font(w, s):
    k = (w, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(F + f"Inter-{w}.otf", s)
    return _fc[k]
AMBER, WHITE, GREY, INK = (255, 179, 0), (245, 245, 245), (200, 198, 210), (21, 19, 28)
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0, min(1, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t

os.chdir(os.path.dirname(os.path.abspath(__file__)))
LEAD = 0.25
SCENES = [
    dict(big="Mercekle Bak'a", sub="hoş geldin", art="logo", hold=0.6),
    dict(big="Her gün", sub="yakından bakıyoruz", art="zoom", hold=0.4),
    dict(big="Merak ettiğin her şey", sub="bir dakikadan kısa", art="topics", hold=0.4),
    dict(big="Her gün 2 yeni video", sub="", art="two", hold=0.4),
    dict(big="Mercekle Bak'ı", sub="takip et", art="follow", hold=1.4),
]
for i, s in enumerate(SCENES):
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"vo/s{i}.wav"]))
    s["d"] = round((d + LEAD + s["hold"]) * FPS) / FPS
TOTAL = sum(s["d"] for s in SCENES)

bg = Image.new("RGB", (W, H)); px = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    px.line([(0, y), (W, y)], fill=(int(lerp(18, 30, t)), int(lerp(16, 22, t)), int(lerp(28, 20, t))))
bg = bg.convert("RGBA")
# dot grid that drifts
dots = Image.new("RGBA", (W, H + 80), (0, 0, 0, 0)); dd = ImageDraw.Draw(dots)
for y in range(0, H + 80, 80):
    for x in range(40, W, 80):
        dd.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 179, 0, 40))

def lens(d, cx, cy, r, th=None, a=255):
    th = th or max(6, r * 0.17)
    ang = math.radians(45); L = r * 0.95; hw = r * 0.17
    sx, sy = cx + (r + th * 0.3) * math.cos(ang), cy + (r + th * 0.3) * math.sin(ang)
    ex, ey = sx + L * math.cos(ang), sy + L * math.sin(ang)
    nx, ny = -math.sin(ang) * hw, math.cos(ang) * hw
    d.polygon([(sx + nx, sy + ny), (ex + nx, ey + ny), (ex - nx, ey - ny), (sx - nx, sy - ny)], fill=AMBER + (a,))
    d.ellipse([ex - hw, ey - hw, ex + hw, ey + hw], fill=AMBER + (a,))
    d.ellipse([cx - r - th / 2, cy - r - th / 2, cx + r + th / 2, cy + r + th / 2], outline=AMBER + (a,), width=int(th))

def centered(d, y, text, f, fill, a):
    w = d.textlength(text, font=f); d.text(((W - w) / 2, y), text, font=f, fill=fill + (int(255 * a),))

# word field for the zoom scene
WORDS = ["uzay", "bal", "beden", "tarih", "doğa", "hayvanlar", "dil", "teknoloji", "okyanus", "beyin", "yemek",
         "piramit", "kuantum", "uyku", "renkler", "müzik", "volkan", "kediler", "zaman", "ışık", "para", "harita"]
field = Image.new("RGBA", (W, 900), (0, 0, 0, 0)); fd = ImageDraw.Draw(field)
fieldb = Image.new("RGBA", (W, 900), (0, 0, 0, 0)); fb_ = ImageDraw.Draw(fieldb)
import random; random.seed(7)
k = 0
for row in range(12):
    x = 30 + (row % 2) * 60; y = 20 + row * 72
    while x < W - 120:
        w = WORDS[k % len(WORDS)]; k += 3
        fd.text((x, y), w, font=font("Medium", 30), fill=(170, 165, 185, 140))
        fb_.text((x, y), w, font=font("Bold", 30), fill=(255, 255, 255, 255))
        x += font("Medium", 30).getlength(w) + random.randint(50, 110)

def art(im, d, s, t, gt):
    k = s["art"]
    if k == "logo":
        a = back(t / 0.8)
        r = 190 * a
        if r > 4:
            lens(d, 500, 1270, r)
            g = r * 0.62
            sweep = 200 + 120 * ease((t - 0.8) / 0.8)
            d.arc([500 - g, 1270 - g, 500 + g, 1270 + g], sweep, sweep + 50, fill=(255, 255, 255, 230), width=max(2, int(r * 0.08)))
    elif k == "zoom":
        top = 950
        im.alpha_composite(field, (0, top))
        cx = 540 + 330 * math.sin(t * 1.2); cy = top + 420 + 220 * math.sin(t * 0.9 + 1)
        r = 170
        src = fieldb.crop((int(cx - r / 2), int(cy - top - r / 2), int(cx + r / 2), int(cy - top + r / 2))).resize((2 * r, 2 * r), Image.LANCZOS)
        mask = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(mask).ellipse([0, 0, 2 * r, 2 * r], fill=255)
        disc = Image.new("RGBA", (2 * r, 2 * r), (30, 26, 40, 245))
        disc.alpha_composite(src.point(lambda v: v), (0, 0))
        im.paste(disc, (int(cx - r), int(cy - r)), mask)
        dl = ImageDraw.Draw(im)
        lens(dl, cx, cy, r)
    elif k == "topics":
        chips = ["Bilim", "Tarih", "Doğa", "Uzay", "Gündelik hayat", "…ve fazlası"]
        y = 1010; x = 0; rows = [[]]; widths = []
        f = font("Bold", 54)
        for c in chips:
            w = d.textlength(c, font=f) + 80
            if sum(widths[-len(rows[-1]):] if rows[-1] else [0]) + w + 30 * len(rows[-1]) > 900: rows.append([])
            rows[-1].append((c, w)); widths.append(w)
        n = 0
        for row in rows:
            tw = sum(w for _, w in row) + 30 * (len(row) - 1); x = (W - tw) / 2
            for c, w in row:
                a = back((t - 0.5 - n * 0.55) / 0.45); n += 1
                if a > 0.01:
                    hh = 100 * a; cy = y + 50
                    last = c.startswith("…")
                    fill = (255, 255, 255, 30) if last else AMBER + (255,)
                    d.rounded_rectangle([x + w / 2 - w / 2 * a, cy - hh / 2, x + w / 2 + w / 2 * a, cy + hh / 2], 50, fill=fill)
                    if a > 0.6:
                        tc = WHITE if last else INK
                        d.text((x + 40, cy - 33), c, font=f, fill=tc + (255,))
                x += w + 30
            y += 130
        # timer ring
        cx, cy, R = 540, 1560, 95
        p = ease((t - 0.8) / (s["d"] - 1.2))
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(255, 255, 255, 50), width=14)
        if p > 0: d.arc([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * p, fill=AMBER + (255,), width=14)
        lab = "< 60 sn"; fs = font("ExtraBold", 40); tw = d.textlength(lab, font=fs)
        d.text((cx - tw / 2, cy - 26), lab, font=fs, fill=WHITE + (255,))
    elif k == "two":
        for i in range(2):
            a = back((t - 0.3 - i * 0.4) / 0.5)
            x0 = 190 + i * 380; y0 = 1000 + (1 - a) * 300
            if a > 0.01:
                d.rounded_rectangle([x0, y0, x0 + 320, y0 + 500], 36, fill=(255, 255, 255, int(28 * min(1, a))), outline=AMBER + (int(255 * min(1, a)),), width=6)
                d.polygon([(x0 + 130, y0 + 200), (x0 + 130, y0 + 300), (x0 + 215, y0 + 250)], fill=AMBER + (int(255 * min(1, a)),))
                fn = font("ExtraBold", 64); lab = str(i + 1)
                d.text((x0 + 30, y0 + 20), lab, font=fn, fill=WHITE + (int(255 * min(1, a)),))
        a = ease((t - 2.0) / 0.5)
        f = font("Bold", 46); lab = "Sıradaki: Bal neden hiç bozulmaz?"
        tw = d.textlength(lab, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 30, 1560, (W + tw) / 2 + 30, 1650], 45, fill=AMBER + (int(255 * a),))
        d.text(((W - tw) / 2, 1578), lab, font=f, fill=INK + (int(255 * a),))
    elif k == "follow":
        a = back(t / 0.6)
        lens(d, 500, 1180, 150 * max(a, 0.05))
        b = ease((t - 0.6) / 0.4)
        pulse = 1 + 0.04 * math.sin(max(0, t - 1.0) * 6)
        bw, bh = 460 * pulse, 130 * pulse; cy = 1560
        d.rounded_rectangle([540 - bw / 2, cy - bh / 2, 540 + bw / 2, cy + bh / 2], 65, fill=AMBER + (int(255 * b),))
        f = font("ExtraBold", 60); lab = "Takip et"; tw = d.textlength(lab, font=f)
        d.text((540 - tw / 2, cy - 38), lab, font=f, fill=INK + (int(255 * b),))

def frame(s, t, t0):
    gt = t0 + t
    im = bg.copy()
    off = int(gt * 20) % 80
    im.alpha_composite(dots.crop((0, off, W, off + H)))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if s["art"] == "zoom":
        art(im, ImageDraw.Draw(im), s, t, gt)
    else:
        art(ov, d, s, t, gt)
    d.rounded_rectangle([60, 140, W - 60, 152], 6, fill=(255, 255, 255, 60))
    d.rounded_rectangle([60, 140, 60 + (W - 120) * (gt / TOTAL), 152], 6, fill=WHITE + (255,))
    a = ease((t - 0.05) / 0.45)
    fb = font("ExtraBold", 108 if len(s["big"]) < 12 else 84)
    centered(d, 420 + (1 - a) * 60, s["big"], fb, WHITE, a)
    if s["sub"]:
        a2 = ease((t - 0.35) / 0.5)
        centered(d, 560 + (1 - a2) * 40, s["sub"], font("ExtraBold", 92 if len(s["sub"]) < 12 else 70), AMBER, a2)
    return Image.alpha_composite(im, ov).convert("RGB")

if len(sys.argv) > 1 and sys.argv[1] == "preview":
    t0 = 0
    for i, s in enumerate(SCENES):
        frame(s, s["d"] * 0.75, t0).save(f"p{i}.png"); t0 += s["d"]
    sheet = Image.new("RGB", (1800, 640))
    for i in range(5): sheet.paste(Image.open(f"p{i}.png").resize((360, 640)), (i * 360, 0))
    sheet.save("sheet.png"); sys.exit()

os.makedirs("parts", exist_ok=True)
t0 = 0
for i, s in enumerate(SCENES):
    tmp, out = f"parts/s{i}.tmp.mp4", f"parts/s{i}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp],
                         stdin=subprocess.PIPE)
    for k in range(int(round(s["d"] * FPS))):
        p.stdin.write(frame(s, k / FPS, t0).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    t0 += s["d"]
with open("parts/list.txt", "w") as fh:
    for i in range(len(SCENES)): fh.write(f"file 's{i}.mp4'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "parts/list.txt", "-c", "copy", "v.mp4"], check=True)
inputs, filt = [], []
for i, sc in enumerate(SCENES):
    inputs += ["-i", f"vo/s{i}.wav"]
    filt.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,adelay={int(LEAD*1000)},apad,atrim=0:{sc['d']}[v{i}]")
filt.append("".join(f"[v{i}]" for i in range(len(SCENES))) + f"concat=n={len(SCENES)}:v=0:a=1[voice]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[voice]", "voice.wav"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "v.mp4", "-i", "voice.wav", "-f", "lavfi", "-i",
                f"aevalsrc=0.03*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*0.25*t))+0.02*sin(2*PI*330*t):s=44100:d={TOTAL}",
                "-filter_complex", f"[2:a]volume=0.5,afade=t=in:d=1,afade=t=out:st={TOTAL-1.5}:d=1.5[bed];[1:a]volume=1.6[vo];[vo][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "video.mp4"], check=True)
print("ok", TOTAL)
