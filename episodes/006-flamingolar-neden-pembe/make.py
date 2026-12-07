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
    dict(d=4.5, tag="", big="Pembe doğmazlar!", body="Flamingo yavruları\ngri tüylerle dünyaya gelir.", q="Peki bu renk nereden?", art="chick"),
    dict(d=5.0, tag="BESİN", big="Alg + karides", body="Pembe renk, yedikleri\nalg ve tuzlu su karideslerindeki\nkarotenoid pigmentlerinden gelir.", art="food"),
    dict(d=5.0, tag="SİNDİRİM", big="Karaciğerden tüye", body="Pigmentler parçalanır,\nkaraciğerde yağlarla emilir,\ntüylere ve deriye yerleşir.", art="liver"),
    dict(d=5.0, tag="DENEY", big="Besin yoksa?", body="Yeni çıkan tüyler\ngiderek soluklaşır.", art="fade"),
    dict(d=4.5, tag="SONUÇ", big="Ne yerse o renk", body="Flamingonun rengi\ntabağından gelir.", q="Mercekle Bak'ı takip et", art="end"),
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

PINK, PINK2, GREYF, ALGA, SHRIMP, LIVER = (250, 120, 160), (230, 90, 140), (175, 172, 180), (90, 190, 110), (255, 120, 70), (150, 70, 60)

def label(d, x, y, txt, f, col, a):
    tw = d.textlength(txt, font=f); d.text((x - tw / 2, y), txt, font=f, fill=col + (int(255 * a),))

def flamingo(d, cx, cy, s, t, col=PINK, a=1.0, dark=None):
    A = int(255 * a); dark = dark or mix(col, INK, 0.25)
    # legs (one tucked)
    d.line([(cx - 10 * s, cy + 60 * s), (cx - 10 * s, cy + 330 * s)], fill=dark + (A,), width=max(3, int(10 * s)))
    d.line([(cx + 15 * s, cy + 60 * s), (cx + 15 * s, cy + 170 * s), (cx - 10 * s, cy + 220 * s)], fill=dark + (A,), width=max(3, int(10 * s)))
    d.line([(cx - 10 * s, cy + 330 * s), (cx + 30 * s, cy + 335 * s)], fill=dark + (A,), width=max(3, int(10 * s)))
    # body
    d.ellipse([cx - 150 * s, cy - 70 * s, cx + 110 * s, cy + 80 * s], fill=col + (A,))
    d.polygon([(cx - 140 * s, cy - 20 * s), (cx - 230 * s, cy - 50 * s), (cx - 150 * s, cy + 30 * s)], fill=col + (A,))
    d.ellipse([cx - 90 * s, cy - 50 * s, cx + 60 * s, cy + 30 * s], fill=dark + (A,))
    # S-neck
    sway = 8 * math.sin(t * 2)
    pts = []
    for u in range(21):
        uu = u / 20
        x = cx + 80 * s + 60 * s * math.sin(uu * math.pi * 1.6) + sway * uu
        y = cy - 20 * s - uu * 300 * s
        pts.append((x, y))
    d.line(pts, fill=col + (A,), width=max(4, int(26 * s)), joint="curve")
    hx, hy = pts[-1]
    d.ellipse([hx - 34 * s, hy - 30 * s, hx + 34 * s, hy + 30 * s], fill=col + (A,))
    d.polygon([(hx + 20 * s, hy - 14 * s), (hx + 95 * s, hy + 10 * s), (hx + 60 * s, hy + 50 * s), (hx + 15 * s, hy + 18 * s)], fill=(240, 235, 225, A))
    d.polygon([(hx + 70 * s, hy + 4 * s), (hx + 95 * s, hy + 10 * s), (hx + 60 * s, hy + 50 * s)], fill=INK + (A,))
    d.ellipse([hx - 4 * s, hy - 14 * s, hx + 12 * s, hy + 2 * s], fill=INK + (A,))

def chick(d, cx, cy, s, t, a=1.0):
    A = int(255 * a); bob = 8 * math.sin(t * 5)
    d.ellipse([cx - 110 * s, cy - 80 * s + bob, cx + 110 * s, cy + 100 * s + bob], fill=GREYF + (A,))
    d.ellipse([cx - 10 * s, cy - 190 * s + bob, cx + 120 * s, cy - 60 * s + bob], fill=GREYF + (A,))
    d.polygon([(cx + 110 * s, cy - 130 * s + bob), (cx + 165 * s, cy - 115 * s + bob), (cx + 110 * s, cy - 100 * s + bob)], fill=(60, 60, 70, A))
    d.ellipse([cx + 60 * s, cy - 150 * s + bob, cx + 80 * s, cy - 130 * s + bob], fill=INK + (A,))
    for k in range(6):
        ang = k * 1.05 + t
        d.ellipse([cx + 90 * s * math.cos(ang) - 14, cy + 20 * s + 60 * s * math.sin(ang) + bob - 14, cx + 90 * s * math.cos(ang) + 14, cy + 20 * s + 60 * s * math.sin(ang) + bob + 14], fill=(200, 198, 205, int(A * 0.7)))

def shrimp(d, x, y, s, a, rot=0):
    A = int(255 * a)
    for i in range(6):
        ang = rot + i * 0.45
        r = 40 * s
        px_, py_ = x + r * math.cos(ang), y + r * math.sin(ang)
        rr = (16 - i * 2) * s
        d.ellipse([px_ - rr, py_ - rr, px_ + rr, py_ + rr], fill=SHRIMP + (A,))

def algae(d, x, y, s, a, t):
    A = int(255 * a)
    for i in range(4):
        ox = 20 * s * math.cos(i * 1.6 + t * 2); oy = 20 * s * math.sin(i * 1.6 + t * 2)
        d.ellipse([x + ox - 14 * s, y + oy - 14 * s, x + ox + 14 * s, y + oy + 14 * s], fill=ALGA + (A,))

def feather(d, x, y, s, col, a):
    A = int(255 * a)
    d.ellipse([x - 40 * s, y - 120 * s, x + 40 * s, y + 120 * s], fill=col + (A,))
    d.line([(x, y - 120 * s), (x, y + 160 * s)], fill=mix(col, WHITE, 0.5) + (A,), width=max(2, int(6 * s)))

def art(d, s, t):
    a = ease(t / 0.6)
    kind = s["art"]
    if kind == "chick":
        k1 = ease((t - 0.2) / 0.5)
        chick(d, 330, 1430, 1.2 * k1 + 0.01, t, k1)
        label(d, 330, 1600, "yavru", font("Bold", 46), GREY, k1)
        k2 = ease((t - 1.6) / 0.6)
        flamingo(d, 730, 1330, 0.75, t, PINK, k2)
        label(d, 760, 1600, "yetişkin", font("Bold", 46), PINK, k2)
        k3 = ease((t - 2.4) / 0.4)
        if k3 > 0: label(d, 540, 1680, "?", font("ExtraBold", 140), AMBER, k3)
    elif kind == "food":
        flamingo(d, 330, 1250, 0.7, t, mix(GREYF, PINK, ease((t - 1.5) / 2.5)), a)
        items = []
        for i in range(10):
            ph = (t * 0.35 + i / 10) % 1
            x = lerp(1000, 470, ph); y = 1250 + 260 * math.sin(i * 1.7) * (1 - ph) - 110 * ph
            al = a * min(1, (1 - ph) * 4)
            if i % 2: shrimp(d, x, y, 0.9, al, rot=t * 3 + i)
            else: algae(d, x, y, 1.0, al, t + i)
        k = ease((t - 1.0) / 0.5)
        label(d, 640, 1560, "alg", font("Bold", 46), ALGA, k)
        label(d, 880, 1560, "karides", font("Bold", 46), SHRIMP, k)
        k2 = ease((t - 2.0) / 0.5)
        d.rounded_rectangle([250, 1660, 830, 1760], 50, fill=(255, 120, 70, int(60 * k2)), outline=SHRIMP + (int(255 * k2),), width=4)
        label(d, 540, 1678, "karotenoid", font("ExtraBold", 60), AMBER, k2)
    elif kind == "liver":
        nodes = [(200, 1320, "ağız"), (540, 1320, "karaciğer"), (880, 1320, "tüy")]
        for i, (x, y, lab) in enumerate(nodes):
            k = ease((t - 0.2 - i * 0.7) / 0.5)
            if i == 0:
                d.polygon([(x - 90, y - 40), (x + 70, y), (x - 90, y + 40)], fill=(240, 235, 225, int(255 * k)))
            elif i == 1:
                r = 110 * k * (1 + 0.04 * math.sin(t * 4))
                if r > 2: d.ellipse([x - r * 1.2, y - r * 0.8, x + r * 1.2, y + r * 0.8], fill=LIVER + (int(255 * k),))
            else:
                fill_ = ease((t - 2.2) / 2.0)
                feather(d, x, y, 1.0, mix(GREYF, PINK, fill_), k)
            label(d, x, y + 170, lab, font("Bold", 44), GREY, k)
        for i in range(2):
            k = ease((t - 0.6 - i * 0.7) / 0.5)
            arrow(d, nodes[i][0] + 100, 1320, nodes[i + 1][0] - 130, 1320, AMBER, k)
        for m in range(8):
            ph = (t * 0.5 + m / 8) % 1
            x = lerp(200, 880, ph); y = 1240 - 60 * math.sin(ph * math.pi)
            c = mix(SHRIMP, PINK, ph)
            if t > 0.8: d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=c + (220,))
        k = ease((t - 1.8) / 0.5)
        label(d, 540, 1650, "yağlarla emilir", font("ExtraBold", 58), AMBER, k)
    elif kind == "fade":
        lvl = 1 - ease((t - 1.0) / 3.0)
        col = mix(GREYF, PINK, lvl)
        flamingo(d, 480, 1230, 0.75, t, col, a)
        # pigment meter
        mx, my0, my1 = 900, 1000, 1620
        d.rounded_rectangle([mx - 40, my0, mx + 40, my1], 40, outline=(255, 255, 255, int(120 * a)), width=5)
        h = (my1 - my0 - 20) * lvl
        if h > 10: d.rounded_rectangle([mx - 30, my1 - 10 - h, mx + 30, my1 - 10], 30, fill=PINK + (int(255 * a),))
        label(d, mx, my1 + 20, "pigment", font("Bold", 40), GREY, a)
        # crossed food
        k = ease((t - 0.4) / 0.4)
        shrimp(d, 180, 1700, 1.0, k, rot=t)
        algae(d, 300, 1700, 1.2, k, t)
        d.line([(120, 1640), (360, 1760)], fill=(240, 70, 60, int(255 * k)), width=12)
        d.line([(120, 1760), (360, 1640)], fill=(240, 70, 60, int(255 * k)), width=12)
    elif kind == "end":
        flamingo(d, 520, 1220, 0.75, t, PINK, a)
        for i in range(6):
            ang = t * 0.8 + i * math.pi / 3
            x = 540 + 380 * math.cos(ang); y = 1350 + 260 * math.sin(ang)
            if i % 2: shrimp(d, x, y, 0.8, a, rot=t * 2 + i)
            else: algae(d, x, y, 0.9, a, t + i)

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
