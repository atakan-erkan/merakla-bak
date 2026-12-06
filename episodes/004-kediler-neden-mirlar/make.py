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
    dict(d=4.5, tag="", big="Mır mır, ama neden?", body="Kediler veterinerde, hatta\nyaralıyken bile mırlar.", q="Peki bu ses ne anlama geliyor?", art="cat"),
    dict(d=5.0, tag="GIRTLAK", big="Ses gırtlaktan gelir", body="Ses tellerindeki küçük yastıkçıklar\nminik bir kediye çok pes bir\nses çıkarma imkânı veriyor olabilir.", art="larynx"),
    dict(d=5.0, tag="TİTREŞİM", big="Saniyede 25-150 kez", body="Mırlama hem nefes alırken\nhem de verirken sürer.", art="hz"),
    dict(d=5.0, tag="YAVRULAR", big="Gözler kapalı, mır mır", body="Yavrular doğduktan birkaç gün\nsonra mırlamaya başlar,\nanneleri de mırlayarak cevap verir.", art="kittens"),
    dict(d=4.5, tag="SONUÇ", big="İki anlamlı bir ses", body="Mırlama hem \"iyiyim\" hem de\n\"sakinleşiyorum\" demek olabilir.", q="Mercekle Bak'ı takip et", art="mood"),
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

FUR, FUR2, PINK = (255, 170, 60), (210, 120, 40), (255, 150, 170)

def cat(d, cx, cy, s, t, a=1.0, col=FUR, eyes="open", purr=0.0):
    A = int(255 * a)
    j = purr * 4 * math.sin(t * 60)
    cx += j
    # body
    d.ellipse([cx - 150 * s, cy + 40 * s, cx + 150 * s, cy + 300 * s], fill=col + (A,))
    # tail
    pts = [(cx + 140 * s + 60 * s * math.sin(u / 6 * math.pi), cy + 260 * s - u * 30 * s + 15 * s * math.sin(t * 2 + u)) for u in range(7)]
    d.line(pts, fill=col + (A,), width=max(4, int(34 * s)), joint="curve")
    # head
    d.polygon([(cx - 110 * s, cy - 40 * s), (cx - 95 * s, cy - 170 * s), (cx - 20 * s, cy - 90 * s)], fill=col + (A,))
    d.polygon([(cx + 110 * s, cy - 40 * s), (cx + 95 * s, cy - 170 * s), (cx + 20 * s, cy - 90 * s)], fill=col + (A,))
    d.polygon([(cx - 92 * s, cy - 60 * s), (cx - 86 * s, cy - 135 * s), (cx - 45 * s, cy - 92 * s)], fill=PINK + (A,))
    d.polygon([(cx + 92 * s, cy - 60 * s), (cx + 86 * s, cy - 135 * s), (cx + 45 * s, cy - 92 * s)], fill=PINK + (A,))
    d.ellipse([cx - 120 * s, cy - 110 * s, cx + 120 * s, cy + 90 * s], fill=col + (A,))
    for sx in (-1, 1):
        ex = cx + sx * 48 * s; ey = cy - 20 * s
        if eyes == "open":
            d.ellipse([ex - 18 * s, ey - 24 * s, ex + 18 * s, ey + 24 * s], fill=INK + (A,))
            d.ellipse([ex - 6 * s, ey - 16 * s, ex + 4 * s, ey - 4 * s], fill=WHITE + (A,))
        else:
            d.arc([ex - 22 * s, ey - 18 * s, ex + 22 * s, ey + 14 * s], 20, 160, fill=INK + (A,), width=max(3, int(7 * s)))
        for k in (-1, 0, 1):
            d.line([(cx + sx * 70 * s, cy + 25 * s + k * 14 * s), (cx + sx * 170 * s, cy + 15 * s + k * 26 * s)], fill=(255, 235, 210, int(A * 0.8)), width=max(2, int(4 * s)))
    d.polygon([(cx - 14 * s, cy + 12 * s), (cx + 14 * s, cy + 12 * s), (cx, cy + 28 * s)], fill=PINK + (A,))
    if purr > 0:
        for k in range(3):
            ph = (t * 1.5 + k / 3) % 1
            r = (170 + 160 * ph) * s
            d.arc([cx - r, cy + 60 * s - r, cx + r, cy + 60 * s + r], 200, 340, fill=AMBER + (int(A * (1 - ph) * purr),), width=max(3, int(8 * s)))

def cross(d, cx, cy, r, a):
    c = (240, 80, 80, int(255 * a))
    d.rounded_rectangle([cx - r, cy - r / 3, cx + r, cy + r / 3], 10, fill=c)
    d.rounded_rectangle([cx - r / 3, cy - r, cx + r / 3, cy + r], 10, fill=c)

def label(d, x, y, txt, f, col, a):
    tw = d.textlength(txt, font=f); d.text((x - tw / 2, y), txt, font=f, fill=col + (int(255 * a),))

def art(d, s, t):
    a = ease(t / 0.6)
    kind = s["art"]
    if kind == "cat":
        cat(d, 540, 1300, 1.25, t, a, purr=ease((t - 0.8) / 0.6))
        k = ease((t - 1.6) / 0.6)
        d.rounded_rectangle([90, 1050, 290, 1250], 30, fill=(255, 255, 255, int(230 * k)))
        cross(d, 190, 1150, 70, k)
        label(d, 190, 1265, "veteriner", font("Bold", 38), GREY, k)
        if t > 2.6:
            g = ease((t - 2.6) / 0.6)
            fq = font("ExtraBold", 150)
            d.text((830, 1020 - 25 * math.sin(t * 3) * g), "?", font=fq, fill=AMBER + (int(255 * g),))
    elif kind == "larynx":
        # throat tube
        x0, x1, top, bot = 330, 750, 1080, 1760
        d.rounded_rectangle([x0, top, x1, bot], 80, outline=(255, 255, 255, int(120 * a)), width=8)
        label(d, 540, top - 70, "gırtlak", font("Bold", 42), GREY, a)
        # air flow
        for k in range(6):
            ph = (t * 0.7 + k / 6) % 1
            y = lerp(bot - 40, top + 40, ph)
            d.ellipse([530 - 10, y - 10, 550 + 10, y + 10], fill=SKY + (int(180 * a * (1 - abs(ph - 0.5) * 2)),))
        # vocal folds
        k = ease((t - 0.6) / 0.6)
        gap = 22 + 16 * math.sin(t * 40) * k
        fy = 1420
        d.rounded_rectangle([x0 + 10, fy - 36, 540 - gap, fy + 36], 36, fill=(230, 110, 120, int(255 * k)))
        d.rounded_rectangle([540 + gap, fy - 36, x1 - 10, fy + 36], 36, fill=(230, 110, 120, int(255 * k)))
        # pads
        p = ease((t - 1.8) / 0.6)
        pr = 26 * p * (1 + 0.15 * math.sin(t * 9))
        for cx in (540 - gap - 60, 540 + gap + 60):
            d.ellipse([cx - pr, fy - pr, cx + pr, fy + pr], fill=AMBER + (int(255 * p),))
        if p > 0:
            arrow(d, 860, 1300, 680, 1405, AMBER, p)
            label(d, 900, 1220, "yastıkçık", font("Bold", 40), AMBER, p)
            label(d, 180, 1400, "ses", font("Bold", 40), GREY, k)
            label(d, 180, 1450, "telleri", font("Bold", 40), GREY, k)
    elif kind == "hz":
        k = ease((t - 0.2) / 2.4)
        hz = int(round(lerp(25, 150, k)))
        f = font("ExtraBold", 180)
        label(d, 540, 1040, f"{hz}", f, AMBER, a)
        label(d, 540, 1240, "titreşim / saniye", font("Bold", 44), GREY, a)
        wl = lerp(300, 60, k)
        pts = [(x, 1400 + 60 * math.sin(2 * math.pi * (x - t * 400) / wl)) for x in range(90, 990, 5)]
        d.line(pts, fill=AMBER + (int(255 * a),), width=8, joint="curve")
        # breathing: lungs inflate/deflate
        b = 0.5 + 0.5 * math.sin(t * 2.2)
        g = ease((t - 1.2) / 0.6)
        for sx in (-1, 1):
            cx = 540 + sx * 110; rw, rh = 80 + 25 * b, 120 + 30 * b
            d.ellipse([cx - rw, 1640 - rh, cx + rw, 1640 + rh * 0.6], fill=(255, 140, 150, int(200 * g)))
        inhale = math.cos(t * 2.2) > 0
        fl = font("Bold", 40)
        label(d, 200, 1580, "nefes al", fl, AMBER if inhale else GREY, g * (1 if inhale else 0.4))
        label(d, 880, 1580, "nefes ver", fl, AMBER if not inhale else GREY, g * (1 if not inhale else 0.4))
    elif kind == "kittens":
        cat(d, 300, 1250, 0.95, t, a, purr=0.0)
        for i in range(3):
            k = ease((t - 0.5 - i * 0.3) / 0.5)
            cat(d, 640 + i * 150, 1600 - (i % 2) * 40, 0.38, t + i, k, col=(235, 200, 150), eyes="closed")
        # sound arcs: kittens -> mother, then mother -> kittens
        ph = (t % 2.0) / 2.0
        if t > 1.2:
            src, dst = ((790, 1560), (420, 1300)) if ph < 0.5 else ((420, 1300), (790, 1560))
            u = (ph % 0.5) / 0.5
            x = lerp(src[0], dst[0], u); y = lerp(src[1], dst[1], u)
            for r in (24, 44, 64):
                d.arc([x - r, y - r, x + r, y + r], 0, 360, fill=AMBER + (int(220 * (1 - u)),), width=6)
            fl = font("Bold", 40)
            label(d, 760, 1150, "mır" if ph < 0.5 else "", fl, AMBER, 1)
            label(d, 300, 1000, "mır mır" if ph >= 0.5 else "", fl, AMBER, 1)
    elif kind == "mood":
        cat(d, 540, 1370, 1.0, t, a, purr=1.0, eyes="closed")
        fl = font("Bold", 46)
        for i, (txt, x, y) in enumerate((("iyiyim", 250, 1060), ("sakinleşiyorum", 740, 1700))):
            k = ease((t - 0.6 - i * 1.0) / 0.6)
            w = d.textlength(txt, font=fl)
            d.rounded_rectangle([x - w / 2 - 30, y - 12, x + w / 2 + 30, y + 66], 34, fill=AMBER + (int(255 * k),))
            d.text((x - w / 2, y), txt, font=fl, fill=INK + (int(255 * k),))
        h = ease((t - 2.4) / 0.6) * (1 + 0.08 * math.sin(t * 6))
        hx, hy, r = 820, 1080, 50 * h
        if r > 1:
            d.ellipse([hx - r, hy - r, hx, hy], fill=(240, 80, 100, 255)); d.ellipse([hx, hy - r, hx + r, hy], fill=(240, 80, 100, 255))
            d.polygon([(hx - r, hy - r / 2), (hx + r, hy - r / 2), (hx, hy + r)], fill=(240, 80, 100, 255))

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
