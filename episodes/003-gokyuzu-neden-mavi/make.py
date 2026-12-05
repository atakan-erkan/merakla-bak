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
    dict(d=4.5, tag="", big="Beyaz ışık, mavi gök", body="Güneş ışığı aslında\nbütün renkleri taşır.", q="Peki gökyüzü neden mavi?", art="sun"),
    dict(d=5.0, tag="SAÇILMA", big="Havaya çarpan ışık", body="Azot ve oksijen molekülleri\nışığı her yöne saçar.", art="mol"),
    dict(d=5.0, tag="KISA DALGA", big="Mavi daha çok saçılır", body="Kısa dalgalı mavi, kırmızıdan\nçok daha fazla saçılır ve\ngökyüzünün her yerinden gelir.", art="waves"),
    dict(d=5.0, tag="PEKİ YA MOR?", big="Neden mor değil?", body="Mor daha da çok saçılır ama\ngüneş ışığında daha az mor var,\ngözümüz de maviye daha duyarlı.", art="violet"),
    dict(d=4.5, tag="GÜN BATIMI", big="Mavi yolda kalır", body="Uzun yolda mavi saçılıp gider,\ngeriye kırmızı ve turuncu kalır.", q="Mercekle Bak'ı takip et", art="sunset"),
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
random.seed(3)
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

def art(d, s, t):
    a = ease(t / 0.6)
    kind = s["art"]
    if kind == "sun":
        sun(d, 230, 1180, 90 * a, t)
        k = ease((t - 0.4) / 0.7)
        px_, py_ = 560, 1380
        d.line([(300, 1230), (lerp(300, px_, k), lerp(1230, py_, k))], fill=WHITE + (255,), width=18)
        if k > 0.98:
            d.polygon([(px_ - 70, py_ + 80), (px_, py_ - 80), (px_ + 70, py_ + 80)], outline=(255, 255, 255, 200), fill=(255, 255, 255, 40), width=5)
            k2 = ease((t - 1.1) / 0.9)
            for i, c in enumerate(RAINBOW):
                ty = 1240 + i * 55
                d.line([(px_ + 30, py_), (lerp(px_ + 30, 1020, k2), lerp(py_, ty, k2))], fill=c + (255,), width=12)
        if t > 2.6:
            g = ease((t - 2.6) / 0.8)
            fq = font("ExtraBold", 140); tw = d.textlength("?", font=fq)
            d.text((880 - tw / 2, 1560 - 30 * math.sin(t * 3) * g), "?", font=fq, fill=AMBER + (int(255 * g),))
    elif kind == "mol":
        mols = [(200, 1150, "N₂"), (520, 1110, "O₂"), (860, 1170, "N₂"), (330, 1420, "O₂"), (540, 1380, "N₂"),
                (780, 1440, "N₂"), (180, 1650, "N₂"), (560, 1660, "O₂"), (900, 1640, "N₂")]
        for i, (x, y, lab) in enumerate(mols):
            molecule(d, x, y, lab, t, 1.0, ease((t - i * 0.06) / 0.4))
        per = 2.0
        ph = (t % per) / per
        hx = lerp(-40, 540, min(ph / 0.5, 1))
        if ph < 0.5:
            pts = [(x, 1380 + 18 * math.sin(x / 18)) for x in range(int(max(-40, hx - 260)), int(hx), 6)]
            if len(pts) > 1: d.line(pts, fill=WHITE + (255,), width=8)
            d.ellipse([hx - 16, 1364, hx + 16, 1396], fill=WHITE + (255,))
        else:
            k = (ph - 0.5) / 0.5
            for j in range(10):
                ang = j * math.pi / 5 + 0.3
                L0, L1 = 70 + 260 * k * 0.4, 70 + 260 * k
                col = BLUE if j % 3 else SKY
                arrow(d, 540 + L0 * math.cos(ang), 1380 + L0 * math.sin(ang), 540 + L1 * math.cos(ang), 1380 + L1 * math.sin(ang), col, 1 - k * 0.6)
    elif kind == "waves":
        fs = font("Bold", 38)
        wave(d, 1110, 40, 90, BLUE, t, a=a)
        d.text((80, 1170), "mavi · kısa dalga", font=fs, fill=SKY + (int(255 * a),))
        a2 = ease((t - 0.5) / 0.6)
        wave(d, 1300, 40, 360, RED, t, a=a2)
        d.text((80, 1360), "kırmızı · uzun dalga", font=fs, fill=(255, 140, 130, int(255 * a2)))
        k = ease((t - 1.6) / 1.4)
        base = 1780
        d.line([(160, base), (920, base)], fill=(255, 255, 255, 120), width=4)
        bar(d, 380, base, 150, 290 * k, BLUE, 1)
        bar(d, 700, base, 150, 50 * k, RED, 1)
        fl = font("Bold", 40)
        for x, lab in ((380, "mavi"), (700, "kırmızı")):
            tw = d.textlength(lab, font=fl); d.text((x - tw / 2, base + 14), lab, font=fl, fill=GREY + (int(255 * k),))
        tw = d.textlength("saçılma", font=fl)
        d.text((540 - tw / 2, 1440), "saçılma", font=fl, fill=AMBER + (int(255 * k),))
    elif kind == "violet":
        base = 1700
        panels = [("SAÇILMA", 1.0, 0.8), ("GÜNEŞTE", 0.45, 1.0), ("GÖZÜMÜZ", 0.35, 1.0)]
        fl = font("Bold", 36)
        for i, (lab, hv, hb) in enumerate(panels):
            cx = 200 + i * 340
            k = ease((t - 0.3 - i * 1.2) / 0.8)
            d.rounded_rectangle([cx - 150, 1180, cx + 150, base + 70], 28, outline=(255, 255, 255, int(90 * k)), width=4)
            tw = d.textlength(lab, font=fl); d.text((cx - tw / 2, 1205), lab, font=fl, fill=AMBER + (int(255 * k),))
            bar(d, cx - 60, base, 90, 360 * hv * k, VIOLET, 1)
            bar(d, cx + 60, base, 90, 360 * hb * k, BLUE, 1)
            fm = font("Medium", 32)
            for x, l2 in ((cx - 60, "mor"), (cx + 60, "mavi")):
                tw = d.textlength(l2, font=fm); d.text((x - tw / 2, base + 14), l2, font=fm, fill=GREY + (int(255 * k),))
    elif kind == "sunset":
        k = ease((t - 0.2) / 2.6)
        top, hz = 1060, 1640
        for y in range(top, hz, 6):
            u = (y - top) / (hz - top)
            day = mix((40, 110, 230), (140, 200, 255), u)
            dusk = mix((60, 40, 110), (255, 120, 40), u)
            d.rectangle([60, y, W - 60, y + 6], fill=mix(day, dusk, k) + (int(255 * a),))
        sy = lerp(1160, 1590, k)
        sun(d, 300, sy, 70, t, col=mix((255, 210, 50), (255, 90, 40), k), a=a)
        d.rectangle([60, hz, W - 60, 1760], fill=(30, 26, 40, 255))
        # observer
        ox, oy = 820, hz
        d.ellipse([ox - 18, oy - 110, ox + 18, oy - 74], fill=WHITE + (255,))
        d.line([(ox, oy - 74), (ox, oy - 30)], fill=WHITE + (255,), width=10)
        d.line([(ox, oy - 30), (ox - 18, oy)], fill=WHITE + (255,), width=8)
        d.line([(ox, oy - 30), (ox + 18, oy)], fill=WHITE + (255,), width=8)
        # light path; blue peels off along it
        n = 12
        for i in range(n):
            u = i / n
            x = lerp(370, ox - 30, u); y = lerp(sy, oy - 90, u)
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=mix((255, 230, 150), (255, 110, 50), k) + (220,))
            ph = (t * 0.9 + i * 0.23) % 1
            if k > 0.3:
                d.ellipse([x - 8, y - 8 - ph * 140, x + 8, y + 8 - ph * 140], fill=BLUE + (int(220 * (1 - ph) * min(1, (k - 0.3) * 3)),))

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
