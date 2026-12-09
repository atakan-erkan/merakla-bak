# Touchline Vault – yatay uzun video motoru (1920x1080, 30 fps)
# motor.py'nin renklerini, fontlarını, ses zamanlamasını ve bloklarını kullanır; sadece yerleşimi yatay yapar:
# üstte ilerleme çubuğu + rozet + bölüm etiketi, solda üst etiket + başlık, sağda bloklar, altta altyazı.
# Bloklar dikey motorun 1080 genişlikli blok alanında (y 760-1400) çizilir ve sağ panele aktarılır.
# Bölüm dosyası SCENES verisini yazar; her sahnede ek olarak "ch" (bölüm adı) alanı olabilir:
# "ch" olan sahne yeni bir YouTube bölümü başlatır. Çıktı: video.mp4 + chapters.txt (zaman damgaları).
import os, sys, math, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw
import motor as M
from motor import font, ease, A, mix, tr_upper, GOLD, CREAM, INK, PANEL

W, H, FPS = 1920, 1080, 30
CRF = int(os.environ.get("CRF", "23"))
BX, BY = 800, 172             # blok panelinin sol üst köşesi
CROP = (0, 760, 1080, 1400)   # dikey motorun blok alanı
LX, LW = 90, 670              # sol sütun
CAP_Y = 878

def make_bg():
    bg = Image.new("RGB", (W, H)); d = ImageDraw.Draw(bg)
    for x in range(W):
        t = x / W; d.line([(x, 0), (x, H)], fill=mix((12, 44, 26), (4, 16, 10), t))
    vig = Image.new("L", (W, H), 0); dv = ImageDraw.Draw(vig)
    for k in range(40):
        r = k / 40; dv.ellipse([-W * 0.3 + W * r * 0.35, -H * 0.6 + H * r * 0.5, W * 1.3 - W * r * 0.35, H * 1.6 - H * r * 0.5], fill=int(255 * r))
    dark = Image.new("RGB", (W, H), (2, 8, 5))
    bg = Image.composite(bg, dark, vig).convert("RGBA")
    # sağ panelin hafif koyu zemini (ayrı katmanda çizilip karıştırılır; RGBA'ya doğrudan çizmek alfayı bozar)
    pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pl)
    dp.rounded_rectangle([BX - 20, BY - 20, BX + 1100, BY + 660], 26, fill=(0, 0, 0, 55), outline=(255, 255, 255, 30), width=2)
    return Image.alpha_composite(bg, pl)

def stripes(d, gt):
    off = (gt * 18) % 200
    for k in range(-1, 12):
        x = k * 200 - off
        d.polygon([(x, 0), (x + 100, 0), (x + 100 - 120, H), (x - 120, H)], fill=(255, 255, 255, 7))
    cx, cy = 1340 + 20 * math.sin(gt * 0.3), 490
    d.ellipse([cx - 300, cy - 300, cx + 300, cy + 300], outline=(255, 255, 255, 12), width=4)
    d.line([(cx, 0), (cx, H)], fill=(255, 255, 255, 10), width=4)

_m = ImageDraw.Draw(Image.new("RGB", (8, 8)))
CAP_F = None
def chunk(words, maxw=1500, maxn=6):
    out, cur = [], []
    for w in words:
        trial = " ".join(x[0] for x in cur + [w])
        if cur and (len(cur) >= maxn or _m.textlength(trial, font=CAP_F) > maxw): out.append(cur); cur = []
        cur.append(w)
        if w[0][-1] in ",.:;?!": out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def header(d, s, t, first):
    a = 1.0 if first else ease(t / 0.3)
    y = 250
    if s.get("kicker"):
        k = tr_upper(s["kicker"]); f = font("xb", 30)
        while d.textlength(k, font=f) + 4 * len(k) > LW - 40 and f.size > 20: f = font("xb", f.size - 2)
        d.rectangle([LX, y + 16, LX + 30, y + 22], fill=A(GOLD, a)); d.rectangle([LX + 38, y + 16, LX + 50, y + 22], fill=A(CREAM, a))
        x = LX + 66
        for ch in k:
            d.text((x, y), ch, font=f, fill=A(CREAM, a)); x += d.textlength(ch, font=f) + 4
    y += 56
    for j, ln in enumerate(s.get("title", ())):
        ln = tr_upper(ln); f = font("anton", 118)
        while d.textlength(ln, font=f) > LW and f.size > 50: f = font("anton", f.size - 4)
        aj = 1.0 if first else ease((t - 0.08 * j) / 0.3)
        dx = (1 - aj) * -60
        col = CREAM if j == 0 else GOLD
        d.text((LX + dx + 4, y + 6), ln, font=f, fill=A((0, 0, 0), aj * 0.5))
        d.text((LX + dx, y), ln, font=f, fill=A(col, aj))
        bb = d.textbbox((LX + dx, y), ln, font=f)
        if j == 1: d.rectangle([LX + dx, bb[3] + 10, LX + dx + (bb[2] - LX - dx) * aj, bb[3] + 18], fill=A(GOLD, aj))
        y = bb[3] + 24

def captions(d, s, t, first):
    ch = s["chunks"]; k = None
    for j, c in enumerate(ch):
        if t >= c[0][1] - 0.1 or (first and j == 0): k = j
    if k is None: return
    c = ch[k]
    pop = 1.0 if (first and k == 0 and t < c[0][1]) else ease((t - (c[0][1] - 0.1)) / 0.15)
    hl = {w.lower().strip(",.:;?!'’") for w in s.get("hl", [])}
    sp = d.textlength(" ", font=CAP_F)
    tw = sum(d.textlength(w[0], font=CAP_F) for w in c) + sp * (len(c) - 1)
    x, y = (W - tw) / 2, CAP_Y + (1 - pop) * 20
    for w, a0, b0 in c:
        wl = d.textlength(w, font=CAP_F)
        if w.lower().strip(",.:;?!'’") in hl:
            d.rounded_rectangle([x - 10, y - 4, x + wl + 10, y + 80], 10, fill=A(GOLD, pop))
            d.text((x, y), w, font=CAP_F, fill=A(INK, pop))
        else:
            d.text((x + 3, y + 4), w, font=CAP_F, fill=A((0, 0, 0), pop * 0.6))
            d.text((x, y), w, font=CAP_F, fill=A(CREAM, pop), stroke_width=3, stroke_fill=A((0, 0, 0), pop * 0.8))
        x += wl + sp

def cta(d, t):
    a = ease((t - 0.3) / 0.4)
    if a <= 0: return
    f = font("blk", 46); txt = "+ ABONE OL"; tw = d.textlength(txt, font=f)
    p = 1 + 0.04 * math.sin(t * 6); w2, h2 = (tw / 2 + 46) * p, 44 * p; cx, cy = LX + 200, 720
    d.rounded_rectangle([cx - w2, cy - h2, cx + w2, cy + h2], int(h2), fill=A(GOLD, a))
    d.text((cx - tw / 2, cy - 28), txt, font=f, fill=A(INK, a))

S = []; TOTAL = 0; BG = None; ROZET = None
def frame(i, t, t0):
    s = S[i]; gt = t0 + t; first = i == 0
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    stripes(d, gt)
    # bloklar: dikey tuvalde çiz, kırp, sağ panele yapıştır
    if s.get("blocks"):
        if "_dy" not in s:  # sahne sonundaki blok yüksekliğine göre paneli dikeyde ortala (sahne boyunca sabit)
            bl = Image.new("RGBA", (1080, CROP[3]), (0, 0, 0, 0)); db = ImageDraw.Draw(bl)
            M.draw_blocks(db, bl, s, s["d"] + 5)
            bb = bl.crop(CROP).getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
            ph = CROP[3] - CROP[1]
            s["_dy"] = int(max(-bb[1], min(ph - bb[3], (ph - (bb[3] - bb[1])) / 2 - bb[1]))) if bb else 0
        bl = Image.new("RGBA", (1080, CROP[3]), (0, 0, 0, 0)); db = ImageDraw.Draw(bl)
        M.draw_blocks(db, bl, s, t + (M.HOOK_HEAD if first else 0))
        ov.alpha_composite(bl.crop(CROP), (BX, BY + s["_dy"]))
    header(d, s, t, first)
    d.rounded_rectangle([60, 40, W - 60, 47], 4, fill=(255, 255, 255, 50))
    d.rounded_rectangle([60, 40, 60 + (W - 120) * (gt / TOTAL), 47], 4, fill=A(GOLD, 1))
    ov.alpha_composite(ROZET, (60, 78))
    d.text((134, 90), "TOUCHLINE VAULT", font=font("xb", 30), fill=A(CREAM, 0.95))
    chn = s.get("_chn")
    if chn:
        lab = tr_upper(f"{chn[0]}/{chn[1]} · {chn[2]}"); f = font("xb", 26); tw = d.textlength(lab, font=f)
        d.rounded_rectangle([W - 60 - tw - 40, 80, W - 60, 130], 25, fill=A(PANEL, 0.9), outline=A(GOLD, 0.8), width=2)
        d.text((W - 60 - tw - 20, 90), lab, font=f, fill=A(GOLD, 1))
    captions(d, s, t, first)
    if s.get("cta"): cta(d, t)
    return Image.alpha_composite(BG, ov).convert("RGB")

def _init(scenes, total):
    global S, TOTAL, BG, ROZET, CAP_F
    S, TOTAL = scenes, total
    M.CAP_F = font("xb", 70)
    M.LOGO = Image.open(os.path.join(M.ROOT, "brand", "rozet-160.png")).convert("RGBA").resize((420, 420), Image.LANCZOS)
    CAP_F = font("xb", 62)
    BG = make_bg()
    ROZET = Image.open(os.path.join(M.ROOT, "brand", "rozet-160.png")).convert("RGBA").resize((60, 60), Image.LANCZOS)

def _render(args):
    i, t0 = args
    s = S[i]; out = f"parts/s{i}.mp4"
    if os.path.exists(out): return i
    tmp = f"parts/s{i}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", str(CRF), "-preset", "veryfast",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(int(round(s["d"] * FPS))): p.stdin.write(frame(i, k / FPS, t0).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    return i

def fmt(sec):
    sec = int(sec); return f"{sec // 60:02d}:{sec % 60:02d}"

def run(SCENES):
    chs = [s["ch"] for s in SCENES if s.get("ch")]; n = 0
    for s in SCENES:
        if s.get("ch"): n += 1
        if n: s["_chn"] = (n, len(chs), chs[n - 1])
    for i, s in enumerate(SCENES):
        dur, ws = M.timings(s, f"vo/s{i}.wav")
        s["words"] = ws
        s["d"] = round((dur + M.LEAD + M.TAIL) * FPS) / FPS
    total = sum(s["d"] for s in SCENES)
    _init(SCENES, total)
    for s in SCENES: s["chunks"] = chunk(s["words"])
    starts, t0 = [], 0
    for s in SCENES: starts.append(t0); t0 += s["d"]
    with open("chapters.txt", "w") as fh:
        for s, st in zip(SCENES, starts):
            if s.get("ch"): fh.write(f"{fmt(st)} {s['ch']}\n")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        shots = [frame(0, 0.0, 0)] + [frame(i, s["d"] * 0.75, starts[i]) for i, s in enumerate(SCENES)]
        cols = 4; rows = math.ceil(len(shots) / cols)
        sh = Image.new("RGB", (480 * cols, 270 * rows))
        for k, im in enumerate(shots):
            im.save(f"p{k}.png"); sh.paste(im.resize((480, 270)), (480 * (k % cols), 270 * (k // cols)))
        sh.save("sheet.png"); print("preview", len(shots), "kare, toplam", round(total, 2), "sn"); return
    os.makedirs("parts", exist_ok=True)
    jobs = sorted(range(len(SCENES)), key=lambda i: -SCENES[i]["d"])
    with Pool(int(os.environ.get("JOBS", os.cpu_count() or 2)), initializer=_init, initargs=(SCENES, total)) as pool:
        for i in pool.imap_unordered(_render, [(i, starts[i]) for i in jobs]): print("sahne", i, "tamam", flush=True)
    with open("parts/list.txt", "w") as fh:
        for i in range(len(SCENES)): fh.write(f"file 's{i}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "parts/list.txt", "-c", "copy", "v2.mp4"], check=True)
    inputs, filt = [], []
    for i, sc in enumerate(SCENES):
        inputs += ["-i", f"vo/s{i}.wav"]
        filt.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,adelay={int(M.LEAD*1000)},apad,atrim=0:{sc['d']}[v{i}]")
    filt.append("".join(f"[v{i}]" for i in range(len(SCENES))) + f"concat=n={len(SCENES)}:v=0:a=1[voice]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[voice]", "voice.wav"], check=True)
    amb = f"aevalsrc=0.05*(random(0)*2-1)+0.025*sin(2*PI*55*t)*(0.5+0.5*sin(2*PI*2*t)):s=44100:d={total}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "v2.mp4", "-i", "voice.wav", "-f", "lavfi", "-i", amb,
                    "-filter_complex", "[2:a]lowpass=f=700,volume=0.45[bed];[1:a]volume=1.6[vo];[vo][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "video.mp4"], check=True)
    print("ok", round(total, 2), "sn")
