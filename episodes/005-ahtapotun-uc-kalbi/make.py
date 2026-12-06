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
    dict(d=4.5, tag="", big="3 kalp, 1 ahtapot", body="Ahtapotun bir değil,\ntam üç kalbi var.", q="Ama neden?", art="octo"),
    dict(d=5.0, tag="SOLUNGAÇ KALPLERİ", big="2 küçük kalp", body="Her biri bir solungaca bağlı,\nkana oksijen yükletir.", art="gills"),
    dict(d=5.0, tag="SİSTEMİK KALP", big="En büyük kalp", body="Solungaçtan çıkan kanın basıncı\ndüşüktür. Bu kalp onu\nbütün vücuda pompalar.", art="pump"),
    dict(d=5.0, tag="MAVİ KAN", big="Kanı mavi!", body="Oksijeni demir yerine bakır\niçeren hemosiyanin taşır.", art="blood"),
    dict(d=4.5, tag="SONUÇ", big="Yüzmek yorar", body="Yüzerken büyük kalp durur;\nbelki de bu yüzden\nsürünmeyi sever.", q="Mercekle Bak'ı takip et", art="swim"),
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

OCT, OCT2, BLOOD_B, BLOOD_R = (230, 110, 150), (190, 80, 120), (60, 140, 255), (230, 60, 60)

def heart(d, cx, cy, r, col, a=1.0):
    if r < 2: return
    A = int(255 * a)
    d.ellipse([cx - r, cy - r * 0.9, cx, cy + r * 0.1], fill=col + (A,))
    d.ellipse([cx, cy - r * 0.9, cx + r, cy + r * 0.1], fill=col + (A,))
    d.polygon([(cx - r * 0.98, cy - r * 0.25), (cx + r * 0.98, cy - r * 0.25), (cx, cy + r * 1.05)], fill=col + (A,))

def beat(t, rate=1.6, amp=0.14):
    ph = (t * rate) % 1
    return 1 + amp * math.exp(-((ph - 0.1) / 0.06) ** 2) + amp * 0.6 * math.exp(-((ph - 0.3) / 0.06) ** 2)

def octopus(d, cx, cy, s, t, a=1.0, col=OCT, swim=0.0):
    A = int(255 * a)
    for k in range(8):
        base = cx + (k - 3.5) * 34 * s
        spread = (k - 3.5) * 22 * s
        pts = []
        for u in range(13):
            uu = u / 12
            wob = 30 * s * math.sin(t * 3 + k * 0.9 + uu * 5) * uu
            x = base + spread * uu * 3 * (1 - swim * 0.7) + wob
            y = cy + 90 * s + uu * 330 * s * (1 + swim * 0.3)
            pts.append((x, y))
        for i in range(len(pts) - 1):
            w = max(3, int((30 - 24 * i / 12) * s))
            d.line([pts[i], pts[i + 1]], fill=col + (A,), width=w)
    d.ellipse([cx - 160 * s, cy - 230 * s, cx + 160 * s, cy + 130 * s], fill=col + (A,))
    d.ellipse([cx - 110 * s, cy - 200 * s, cx - 40 * s, cy - 120 * s], fill=mix(col, WHITE, 0.3) + (A,))
    for sx in (-1, 1):
        ex, ey = cx + sx * 62 * s, cy + 40 * s
        d.ellipse([ex - 30 * s, ey - 30 * s, ex + 30 * s, ey + 30 * s], fill=WHITE + (A,))
        d.ellipse([ex - 14 * s, ey - 10 * s, ex + 14 * s, ey + 18 * s], fill=INK + (A,))

def label(d, x, y, txt, f, col, a):
    tw = d.textlength(txt, font=f); d.text((x - tw / 2, y), txt, font=f, fill=col + (int(255 * a),))

def art(d, s, t):
    a = ease(t / 0.6)
    kind = s["art"]
    if kind == "octo":
        octopus(d, 540, 1300, 1.15, t, a)
        spots = [(400, 1210, 34), (680, 1210, 34), (540, 1150, 54)]
        n = 0
        for i, (x, y, r) in enumerate(spots):
            k = ease((t - 0.6 - i * 0.6) / 0.4)
            if k > 0: n = i + 1
            heart(d, x, y, r * k * beat(t + i * 0.2), (BLOOD_R if i == 2 else AMBER), k)
        f = font("ExtraBold", 160)
        if n: label(d, 880, 960, str(n), f, AMBER, 1)
        if n: label(d, 880, 1140, "kalp", font("Bold", 44), GREY, 1)
    elif kind == "gills":
        for sx in (-1, 1):
            gx = 540 + sx * 250
            # gill: feathery shape
            for j in range(7):
                yy = 1150 + j * 50
                ww = 110 - abs(j - 3) * 18
                d.ellipse([gx - ww, yy - 18, gx + ww, yy + 18], fill=(255, 140, 160, int(150 * a)))
            label(d, gx, 1530, "solungaç", font("Bold", 40), GREY, a)
            k = ease((t - 0.6) / 0.5)
            hx = 540 + sx * 70
            heart(d, hx, 1300, 46 * k * beat(t + (sx > 0) * 0.15, 1.8), AMBER, k)
            # blood flow: heart -> gill, color shifts to bright blue (oxygenated)
            for m in range(5):
                ph = (t * 0.6 + m / 5) % 1
                x = lerp(hx, gx, ph); y = 1300 + 120 * math.sin(ph * math.pi) * (-1 if m % 2 else 1)
                c = mix((70, 70, 130), BLOOD_B, ph)
                d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=c + (int(230 * k),))
        g = ease((t - 2.0) / 0.5)
        o2 = font("ExtraBold", 64)
        for i, x in enumerate((180, 900)):
            yy = 1640 - 20 * math.sin(t * 3 + i)
            label(d, x, yy, "O₂", o2, SKY, g)
        label(d, 540, 1700, "+ oksijen", font("Bold", 48), AMBER, g)
    elif kind == "pump":
        k = ease((t - 0.3) / 0.5)
        heart(d, 540, 1300, 120 * k * beat(t, 1.4, 0.12), BLOOD_R, k)
        # gauge: pressure low -> high
        g = ease((t - 0.9) / 1.6)
        gx, gy, gr = 540, 1720, 110
        d.arc([gx - gr, gy - gr, gx + gr, gy + gr], 180, 360, fill=(255, 255, 255, int(120 * a)), width=14)
        d.arc([gx - gr, gy - gr, gx + gr, gy + gr], 180, 180 + 180 * g, fill=AMBER + (int(255 * a),), width=14)
        ang = math.pi + math.pi * g
        d.line([(gx, gy), (gx + (gr - 25) * math.cos(ang), gy + (gr - 25) * math.sin(ang))], fill=WHITE + (int(255 * a),), width=8)
        label(d, gx - 210, gy - 40, "düşük", font("Bold", 38), GREY, a)
        label(d, gx + 210, gy - 40, "yüksek", font("Bold", 38), AMBER, g)
        label(d, gx, gy + 20, "basınç", font("Bold", 38), GREY, a)
        # arrows outward to body
        p = ease((t - 1.6) / 0.6)
        for i in range(6):
            ang = -math.pi / 2 + (i - 2.5) * 0.55 + math.pi * (i >= 3) * 0
            ph = (t * 0.9 + i / 6) % 1
            r0, r1 = 160, 160 + 200 * ph
            x0, y0 = 540 + r0 * math.cos(ang + (i >= 3) * math.pi), 1260 + r0 * math.sin(ang + (i >= 3) * math.pi) * 0.7
            x1, y1 = 540 + r1 * math.cos(ang + (i >= 3) * math.pi), 1260 + r1 * math.sin(ang + (i >= 3) * math.pi) * 0.7
            if r1 - r0 > 30: arrow(d, x0, y0, x1, y1, BLOOD_B, p * (1 - ph * 0.6))
    elif kind == "blood":
        for i, (cx, col, el, who) in enumerate(((320, BLOOD_R, "Fe", "insan"), (760, BLOOD_B, "Cu", "ahtapot"))):
            k = ease((t - 0.3 - i * 0.9) / 0.6)
            r = 130 * k * (1 + 0.04 * math.sin(t * 3 + i))
            cy = 1380
            if r > 2:
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (int(255 * k),))
                d.polygon([(cx - r * 0.75, cy - r * 0.66), (cx + r * 0.75, cy - r * 0.66), (cx, cy - r * 2.0)], fill=col + (int(255 * k),))
                d.ellipse([cx - r * 0.35, cy - r * 1.35, cx - r * 0.12, cy - r * 1.0], fill=mix(col, WHITE, 0.45) + (int(255 * k),))
            label(d, cx, cy - 50, el, font("ExtraBold", 110), WHITE, k)
            label(d, cx, cy + 170, who, font("Bold", 46), GREY, k)
            label(d, cx, cy + 230, "demir" if el == "Fe" else "bakır", font("Bold", 46), col, k)
        g = ease((t - 2.4) / 0.5)
        if g > 0:
            label(d, 540, 1730, "hemosiyanin", font("ExtraBold", 64), AMBER, g)
    elif kind == "swim":
        sw = ease((t - 0.3) / 0.6)
        ox = 540 + 40 * math.sin(t * 1.2)
        oy = 1110 - 30 * sw * math.sin(t * 2)
        octopus(d, ox, oy, 0.6, t, a, swim=sw)
        # ECG monitor
        mx0, mx1, my = 120, 960, 1760
        d.rounded_rectangle([mx0 - 20, my - 110, mx1 + 20, my + 90], 24, outline=(255, 255, 255, int(90 * a)), width=4)
        pts = []
        stop = t > 1.2
        for x in range(mx0, mx1, 4):
            u = ((x - mx0) / 220 - t * 1.4) % 1
            spike = 0 if (stop and x > mx0 + (mx1 - mx0) * min(1, (t - 1.2) / 1.2) * 0 + 0) else 1
            y = my - spike * 80 * math.exp(-((u - 0.5) / 0.04) ** 2)
            pts.append((x, y))
        d.line(pts, fill=(BLOOD_R if not stop else GREY) + (int(255 * a),), width=6)
        k = ease((t - 1.3) / 0.4)
        label(d, 540, my - 175, "yüzerken kalp durur", font("Bold", 44), AMBER, k)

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
