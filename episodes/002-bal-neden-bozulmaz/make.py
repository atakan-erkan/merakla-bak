import os
import subprocess, os, math, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
AMBER, HONEY, HONEY_D = (255, 179, 0), (240, 150, 10), (196, 110, 0)
WHITE, GREY, INK = (245, 245, 245), (200, 198, 210), (21, 19, 28)

SCENES = [
    dict(d=4.5, tag="", big="Binlerce yıllık bal", body="Mısır mezarlarında bulundu…\nve hâlâ bozulmamıştı.", q="Peki bal neden hiç bozulmaz?", art="jar"),
    dict(d=5.0, tag="SEBEP 1", big="Neredeyse susuz", body="Balın sadece yaklaşık %17'si su.\nBakteriler bu kadar kuru\nbir ortamda çoğalamaz.", art="water"),
    dict(d=5.0, tag="SEBEP 2", big="Fazla ekşi", body="Balın pH'ı ortalama 3,9.\nÇoğu mikrop bu asitliğe\ndayanamaz.", art="ph"),
    dict(d=5.0, tag="SEBEP 3", big="Gizli dezenfektan", body="Arıların eklediği bir enzim,\nbalda az miktarda\nhidrojen peroksit üretir.", art="bee"),
    dict(d=4.5, tag="TEK ŞART", big="Kapağı kapalı tut", body="Bal nem çekerse\nmayalanıp bozulabilir.", q="Mercekle Bak'ı takip et", art="lid"),
]
import subprocess as _sp
LEAD = 0.25
for _i, _s in enumerate(SCENES):
    _d = float(_sp.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"vo/s{_i}.wav"]))
    _s["d"] = round((_d + LEAD + 0.4) * 30) / 30
TOTAL = sum(s["d"] for s in SCENES)

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def lerp(a, b, t): return a + (b - a) * t

# ---------- static layers ----------
bg = Image.new("RGB", (W, H)); px = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    px.line([(0, y), (W, y)], fill=(int(lerp(18, 44, t)), int(lerp(16, 28, t)), int(lerp(28, 8, t))))
bg = bg.convert("RGBA")

# honeycomb, larger than frame so it can drift
R = 70
comb = Image.new("RGBA", (W + 4 * R, H + 4 * R), (0, 0, 0, 0)); cd = ImageDraw.Draw(comb)
dx, dy = R * math.sqrt(3), R * 1.5
row = 0; y = 0
while y < comb.height + R:
    x = (dx / 2 if row % 2 else 0)
    while x < comb.width + R:
        pts = [(x + R * math.cos(math.radians(60 * k + 30)), y + R * math.sin(math.radians(60 * k + 30))) for k in range(6)]
        cd.polygon(pts, outline=AMBER + (26,), width=3)
        x += dx
    y += dy; row += 1

# ---------- drawing helpers ----------
def centered(d, y, text, f, fill, alpha, spacing=18):
    for ln in text.split("\n"):
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2, y), ln, font=f, fill=fill + (int(255 * alpha),))
        y += f.size + spacing
    return y

def honey_ceiling(d, t):
    pts = [(0, 0)]
    for x in range(0, W + 20, 20):
        pts.append((x, 46 + 10 * math.sin(x / 90 + t * 1.3)))
    pts.append((W, 0)); d.polygon(pts, fill=HONEY + (255,))
    for i, x0 in enumerate([130, 380, 700, 930]):
        per = 2.6 + i * 0.45; ph = (t / per + i * 0.37) % 1
        base = 46 + 10 * math.sin(x0 / 90 + t * 1.3)
        L = 40 + 110 * ease(ph / 0.8)
        if ph < 0.8:
            d.rounded_rectangle([x0 - 9, base - 6, x0 + 9, base + L], 9, fill=HONEY + (255,))
            r = 13 + 4 * ph
            d.ellipse([x0 - r, base + L - r, x0 + r, base + L + r], fill=HONEY + (255,))
        else:
            k = (ph - 0.8) / 0.2
            yy = base + 150 + k * k * 1400
            d.rounded_rectangle([x0 - 9, base - 6, x0 + 9, base + 30], 9, fill=HONEY + (255,))
            d.ellipse([x0 - 15, yy - 20, x0 + 15, yy + 18], fill=HONEY + (230,))

def bee(d, x, y, t, s=1.0, ang=0.0):
    flap = abs(math.sin(t * 38))
    wing_h = 26 * s * (0.35 + 0.65 * flap)
    d.ellipse([x - 30 * s, y - 22 * s - wing_h, x - 2 * s, y - 18 * s], fill=(235, 245, 255, 170))
    d.ellipse([x - 6 * s, y - 24 * s - wing_h * 0.9, x + 24 * s, y - 18 * s], fill=(235, 245, 255, 150))
    d.ellipse([x - 38 * s, y - 22 * s, x + 38 * s, y + 22 * s], fill=(255, 200, 30, 255))
    for k in (-14, 4):
        d.rectangle([x + k * s, y - 20 * s, x + (k + 9) * s, y + 20 * s], fill=(30, 22, 10, 255))
    d.ellipse([x + 26 * s, y - 15 * s, x + 50 * s, y + 15 * s], fill=(30, 22, 10, 255))
    d.ellipse([x + 38 * s, y - 7 * s, x + 44 * s, y - 1 * s], fill=(255, 255, 255, 255))
    d.polygon([(x - 38 * s, y - 5 * s), (x - 52 * s, y), (x - 38 * s, y + 5 * s)], fill=(30, 22, 10, 255))

def bee_path(t, cx, cy, rx, ry, sp, ph=0):
    a = t * sp + ph
    return cx + rx * math.cos(a), cy + ry * math.sin(2 * a) / 2 + 10 * math.sin(t * 9)

def jar(d, cx, top, t, level=0.78, lid_y=None, label="BAL", wobble=True):
    w, h = 360, 400; l, r, b = cx - w / 2, cx + w / 2, top + h
    # honey
    lv = b - 30 - (h - 60) * level
    pts = [(l + 16, b - 30)]
    for x in range(int(l + 16), int(r - 16) + 1, 12):
        pts.append((x, lv + (6 * math.sin(x / 40 + t * 3) if wobble else 0)))
    pts += [(r - 16, b - 30)]
    d.rounded_rectangle([l + 16, lv, r - 16, b - 14], 36, fill=HONEY + (255,))
    d.polygon(pts + [(r - 16, b - 14), (l + 16, b - 14)], fill=HONEY + (255,))
    d.rounded_rectangle([l + 36, lv + 30, l + 60, b - 50], 12, fill=(255, 215, 120, 120))
    # glass
    d.rounded_rectangle([l, top, r, b], 48, outline=(255, 255, 255, 140), width=8)
    d.rounded_rectangle([l + 20, top - 34, r - 20, top + 6], 14, outline=(255, 255, 255, 140), width=8)
    # label
    d.rounded_rectangle([cx - 110, top + 150, cx + 110, top + 250], 20, fill=(250, 240, 220, 235))
    f = font("ExtraBold", 60); tw = d.textlength(label, font=f)
    d.text((cx - tw / 2, top + 162), label, font=f, fill=HONEY_D + (255,))
    # lid
    ly = top - 70 if lid_y is None else lid_y
    d.rounded_rectangle([l + 4, ly, r - 4, ly + 64], 18, fill=(120, 72, 24, 255))
    for k in range(9):
        xx = l + 40 + k * 35
        d.line([(xx, ly + 10), (xx, ly + 54)], fill=(90, 52, 16, 255), width=4)

def pyramids(d, a):
    c = (196, 140, 60, int(120 * a))
    d.polygon([(90, 1560), (300, 1250), (510, 1560)], fill=c)
    d.polygon([(620, 1560), (850, 1210), (1080, 1560)], fill=c)
    d.rectangle([0, 1555, W, 1600], fill=(160, 110, 45, int(120 * a)))

def art(d, s, t):
    a = ease(t / 0.6)
    kind = s["art"]
    if kind == "jar":
        pyramids(d, a)
        jar(d, 540, 1120 + (1 - a) * 200, t, label="BAL")
        for i in range(3):
            bx, by = bee_path(t, 540, 1080, 380, 160, 1.6, i * 2.1)
            bee(d, bx, by, t + i, 0.9)
    elif kind == "water":
        jar(d, 340, 1150, t, level=0.83)
        # stacked bar: 17% water
        x0, y0, bw, bh = 640, 1100, 170, 460
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 24, outline=(255, 255, 255, 120), width=6)
        k = ease((t - 0.4) / 1.4)
        wh = bh * 0.17 * k
        if k > 0.01:
            d.rounded_rectangle([x0 + 10, y0 + 10, x0 + bw - 10, y0 + 10 + max(wh, 2)], 16, fill=(90, 180, 255, 255))
        if (bh - 20) * k > wh + 6:
            d.rounded_rectangle([x0 + 10, y0 + 14 + wh, x0 + bw - 10, y0 + 10 + (bh - 20) * k], 16, fill=HONEY + (255,))
        f = font("ExtraBold", 54); v = f"%{int(round(17 * k))}"
        d.text((x0 + bw + 26, y0 + 10), v, font=f, fill=(120, 195, 255, int(255 * k)))
        d.text((x0 + bw + 26, y0 + 70), "su", font=font("Medium", 40), fill=GREY + (int(255 * k),))
        d.text((x0 + bw + 26, y0 + 300), "şeker", font=font("Medium", 40), fill=GREY + (int(255 * k),))
        bx, by = bee_path(t, 540, 1050, 300, 120, 1.9)
        bee(d, bx, by, t, 0.8)
    elif kind == "ph":
        x0, x1, y0 = 110, 970, 1240
        segs = [(230, 50, 50), (240, 110, 40), (245, 170, 40), (240, 220, 60), (150, 210, 80), (70, 180, 120),
                (60, 160, 200), (80, 110, 220), (130, 80, 210), (110, 60, 160)]
        sw = (x1 - x0) / len(segs)
        for i, c in enumerate(segs):
            ka = ease((t - i * 0.05) / 0.4)
            d.rectangle([x0 + i * sw, y0, x0 + (i + 1) * sw + 1, y0 + 90], fill=c + (int(255 * ka),))
        d.rounded_rectangle([x0 - 4, y0 - 4, x1 + 4, y0 + 94], 20, outline=(255, 255, 255, 130), width=5)
        fs = font("Medium", 38)
        for v in (0, 7, 14):
            xx = x0 + (x1 - x0) * v / 14
            tw = d.textlength(str(v), font=fs); d.text((xx - tw / 2, y0 + 110), str(v), font=fs, fill=GREY + (255,))
        d.text((x0, y0 + 160), "asidik", font=fs, fill=(240, 120, 90, 255))
        tw = d.textlength("bazik", font=fs); d.text((x1 - tw, y0 + 160), "bazik", font=fs, fill=(150, 130, 240, 255))
        k = ease((t - 0.8) / 1.6)
        mx = lerp(x0 + (x1 - x0) * 7 / 14, x0 + (x1 - x0) * 3.9 / 14, k)
        d.polygon([(mx - 30, y0 - 70), (mx + 30, y0 - 70), (mx, y0 - 14)], fill=WHITE + (255,))
        lab = "BAL  3,9" if k > 0.95 else "BAL"
        fb = font("ExtraBold", 50); tw = d.textlength(lab, font=fb)
        d.rounded_rectangle([mx - tw / 2 - 22, y0 - 160, mx + tw / 2 + 22, y0 - 82], 22, fill=AMBER + (255,))
        d.text((mx - tw / 2, y0 - 152), lab, font=fb, fill=INK + (255,))
        # germs shrinking away
        for i in range(5):
            gx = 200 + i * 170; gy = 1520 + 20 * math.sin(t * 2 + i)
            r = 30 * (1 - ease((t - 2.2 - i * 0.12) / 0.6))
            if r > 1:
                d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=(120, 200, 120, 200))
                for k2 in range(8):
                    aa = k2 * math.pi / 4
                    d.line([(gx + r * math.cos(aa), gy + r * math.sin(aa)), (gx + (r + 14) * math.cos(aa), gy + (r + 14) * math.sin(aa))], fill=(120, 200, 120, 200), width=5)
    elif kind == "bee":
        jar(d, 540, 1170, t, level=0.8)
        for i in range(10):  # rising bubbles from the honey
            ph = (t * 0.6 + i * 0.137) % 1
            bx = 400 + (i * 97) % 280; by = 1500 - ph * 420
            r = 6 + 8 * ph
            d.ellipse([bx - r, by - r, bx + r, by + r], outline=(255, 255, 255, int(200 * (1 - ph))), width=3)
        bx, by = bee_path(t, 540, 1060, 400, 180, 1.5)
        bee(d, bx, by, t, 1.4)
        bx2, by2 = bee_path(t, 540, 1120, 330, 120, -1.9, 1.3)
        bee(d, bx2, by2, t + 0.5, 0.9)
        k = ease((t - 1.0) / 0.6)
        fb = font("ExtraBold", 56); lab = "H₂O₂"; tw = d.textlength(lab, font=fb)
        d.rounded_rectangle([780 - tw / 2 - 22, 1040, 780 + tw / 2 + 22, 1118], 22, fill=(255, 255, 255, int(235 * k)))
        d.text((780 - tw / 2, 1047), lab, font=fb, fill=INK + (int(255 * k),))
    elif kind == "lid":
        top = 1170
        k = ease((t - 0.3) / 1.2)
        lid = lerp(820, top - 70, k)
        jar(d, 540, top, t, lid_y=lid)
        if k > 0.98:
            c = ease((t - 1.6) / 0.4)
            r = 60 * c
            d.ellipse([820 - r, 1130 - r, 820 + r, 1130 + r], fill=(90, 200, 110, int(255 * c)))
            if c > 0.5:
                d.line([(795, 1132), (814, 1152), (848, 1110)], fill=WHITE + (255,), width=12, joint="curve")
        bx, by = bee_path(t, 540, 1080, 380, 140, 1.7, 0.6)
        bee(d, bx, by, t, 0.9)

def frame(s, t, t0):
    gt = t0 + t
    im = bg.copy()
    off = int(gt * 14) % int(dy * 2)
    im.alpha_composite(comb.crop((R, R + off, R + W, R + off + H)))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    art(d, s, t)
    honey_ceiling(d, gt)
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
