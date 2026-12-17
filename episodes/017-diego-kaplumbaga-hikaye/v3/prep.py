# v3 hazırlık: tek parça seslendirme → uzun duraklamaları kısalt → kelime/sahne zamanları → müzik + efekt
import json, re, subprocess, os
import numpy as np
from scipy.io import wavfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))

LEAD = 0.0           # video başında sesten önce boşluk yok (döngüde duraksama olmasın)
MAXGAP = 0.16        # bundan uzun sessizlik bu kadara indirilir
TAIL = 0.0           # son kelimeden sonra bekleme yok: video hemen başa döner

SCENES = [
    dict(art="island", tag="", hook="Bu tür\nkurtulabilecek mi?",
         say="Sadece onbeş kaplumbağa kalmıştı, çünkü Galapagos'taki Espanyola Adası'nın dev kaplumbağaları avlanmış ve otlarını keçilere kaptırmıştı.",
         show="Sadece 15 kaplumbağa kalmıştı, çünkü Galapagos'taki Española Adası'nın dev kaplumbağaları avlanmış ve otlarını keçilere kaptırmıştı."),
    dict(art="few", tag="GALAPAGOS",
         say="Bu kaplumbağaların onikisi dişi, yalnızca üçü erkekti ve tür yok olmanın tam kıyısındaydı.",
         show="Bu kaplumbağaların 12'si dişi, yalnızca 3'ü erkekti ve tür yok olmanın tam kıyısındaydı."),
    dict(art="center", tag="TEK UMUT",
         say="Bilim insanları onbeşini de bir merkezde topladı ve yavrularını adaya salmaya başladı. Bu kadar az kaplumbağa koca bir türü kurtarabilecek mi?",
         show="Bilim insanları 15'ini de bir merkezde topladı ve yavrularını adaya salmaya başladı. Bu kadar az kaplumbağa koca bir türü kurtarabilecek mi?"),
    dict(art="twist", tag="AMA...",
         say="Kurtarıcının adadan çıkması beklenirdi, ama en ünlü baba, otuz yıl kadar Kaliforniya'daki bir hayvanat bahçesinde yaşamış Diego oldu.",
         show="Kurtarıcının adadan çıkması beklenirdi, ama en ünlü baba, 30 yıl kadar Kaliforniya'daki bir hayvanat bahçesinde yaşamış Diego oldu."),
    dict(art="end", tag="SONUÇ", cta=True,
         say="Diego yavruların yaklaşık yüzde kırkının babası oldu ve bugün adada ikibinden fazla kaplumbağa yaşıyor. Peki ya kalan yavrular? Çoğunun babası, yalnızca E beş diye bilinen sessiz bir erkek. Takip et, beğen ve yorumlara yaz: sen hangisini tutardın?",
         show="Diego yavruların yaklaşık yüzde 40'ının babası oldu ve bugün adada 2.000'den fazla kaplumbağa yaşıyor. Peki ya kalan yavrular? Çoğunun babası, yalnızca E 5 diye bilinen sessiz bir erkek. Takip et, beğen ve yorumlara yaz: sen hangisini tutardın?"),
]

tr = json.load(open("transcript.json"))["words"]
words = []
for si, s in enumerate(SCENES):
    shown = s.get("show", s["say"]).split()
    assert len(shown) == len(s["say"].split())
    for w in shown: words.append(dict(w=w, s=si))
assert len(words) == len(tr), (len(words), len(tr))
for w, x in zip(words, tr):
    w["t0"], w["t1"] = x["start_ms"] / 1000, x["end_ms"] / 1000

# --- sessizlikleri bul ve kısalt (zaman haritası) ---
sr, a = wavfile.read("vo_raw.wav")
a = a.astype(np.float32)
if a.ndim > 1: a = a.mean(1)
win = int(sr * 0.01)
env = np.sqrt(np.convolve(a ** 2, np.ones(win) / win, mode="same"))
thr = 10 ** (-38 / 20) * 32768
quiet = env < thr
cuts = []   # (start, end) silinecek aralıklar (sn)
i = 0; n = len(quiet)
while i < n:
    if quiet[i]:
        j = i
        while j < n and quiet[j]: j += 1
        s0, s1 = i / sr, j / sr
        if s0 > 0.05 and s1 < n / sr - 0.05 and s1 - s0 > MAXGAP:
            keep = MAXGAP / 2
            cuts.append((s0 + keep, s1 - keep))
        i = j
    else:
        i += 1
# sondaki ve baştaki sessizliği kırp
nz = np.where(~quiet)[0]
head, tail = max(0, nz[0] / sr - 0.03), min(n / sr, nz[-1] / sr + 0.04)

def tmap(t):
    t = max(head, min(tail, t))
    out = t - head
    for c0, c1 in cuts:
        if t >= c1: out -= (c1 - c0)
        elif t > c0: out -= (t - c0)
    return out + LEAD

segs, cur = [], head
for c0, c1 in cuts:
    segs.append(a[int(cur * sr):int(c0 * sr)]); cur = c1
segs.append(a[int(cur * sr):int(tail * sr)])
# kesim yerlerinde tıkırtı olmasın: 5 ms fade
fl = int(sr * 0.005)
for k, sg in enumerate(segs):
    if len(sg) > 2 * fl:
        sg[:fl] *= np.linspace(0, 1, fl); sg[-fl:] *= np.linspace(1, 0, fl)
vo = np.concatenate([np.zeros(int(LEAD * sr), np.float32)] + segs)
wavfile.write("vo.wav", sr, vo.astype(np.int16))

for w in words:
    w["t0"], w["t1"] = round(tmap(w["t0"]), 3), round(tmap(w["t1"]), 3)
TOTAL = round((len(vo) / sr + TAIL) * 30) / 30

scenes = []
for si, s in enumerate(SCENES):
    ws = [w for w in words if w["s"] == si]
    scenes.append(dict(art=s["art"], tag=s["tag"], hook=s.get("hook", ""), cta=s.get("cta", False),
                       start=0.0 if si == 0 else round(ws[0]["t0"] - 0.12, 3)))
for si in range(len(scenes)):
    scenes[si]["end"] = scenes[si + 1]["start"] if si + 1 < len(scenes) else TOTAL
json.dump(dict(total=TOTAL, scenes=scenes, words=words), open("data.json", "w"), ensure_ascii=False, indent=1)
print("toplam", TOTAL, "sn; kesilen sessizlik", round(sum(c1 - c0 for c0, c1 in cuts), 2), "sn;", len(cuts), "kesim")
print([ (s["art"], s["start"]) for s in scenes ])

# --- müzik yatağı: yumuşak akor pedi (Am - F - C - G), döngüye uygun ---
SR = 44100; N = int(TOTAL * SR); t = np.arange(N) / SR
chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
bar = 2.4
pad = np.zeros(N)
for k in range(int(TOTAL / bar) + 1):
    c = chords[k % 4]; s0 = int(k * bar * SR); s1 = min(N, int((k + 1) * bar * SR + 0.4 * SR))
    if s0 >= N: break
    tt = np.arange(s1 - s0) / SR
    envl = np.minimum(1, tt / 0.35) * np.minimum(1, (s1 - s0) / SR - tt) .clip(0, 1)
    for f in c:
        for det in (-0.6, 0.6):
            pad[s0:s1] += envl * np.sin(2 * np.pi * (f + det) * tt) * 0.5
            pad[s0:s1] += envl * np.sin(2 * np.pi * (f * 2 + det) * tt) * 0.12
    # hafif tempo: her vuruşta yumuşak bas
    for b in range(4):
        bs = s0 + int(b * bar / 4 * SR)
        if bs >= N: break
        L = min(N - bs, int(0.25 * SR)); tb = np.arange(L) / SR
        pad[bs:bs + L] += 0.9 * np.sin(2 * np.pi * (c[0] / 2) * tb) * np.exp(-tb * 14)
pad = pad / np.abs(pad).max() * 0.11

# --- efektler: sahne geçişinde whoosh, sayaç bitince/rozet çıkınca pop ---
rng = np.random.default_rng(3)
def whoosh(at, L=0.45, gain=0.22):
    s0 = int(at * SR); L = int(L * SR)
    if s0 < 0 or s0 + L > N: return
    nse = rng.standard_normal(L)
    # basit kayan alçak geçiren: üstel ortalama, kesim frekansı yükselip iner
    out = np.zeros(L); y = 0.0
    for i in range(L):
        p = i / L; al = 0.02 + 0.25 * np.sin(np.pi * p)
        y += al * (nse[i] - y); out[i] = y
    out *= np.sin(np.pi * np.linspace(0, 1, L)) ** 2
    pad[s0:s0 + L] += out / (np.abs(out).max() + 1e-9) * gain
def pop(at, f=880, gain=0.16):
    s0 = int(at * SR); L = int(0.12 * SR)
    if s0 < 0 or s0 + L > N: return
    tt = np.arange(L) / SR
    pad[s0:s0 + L] += gain * np.sin(2 * np.pi * (f + 600 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 30)

for sc in scenes[1:]: whoosh(sc["start"] - 0.2)
def wt(txt, after_scene=0):
    for w in words:
        if w["s"] >= after_scene and w["w"].startswith(txt): return w
pop(wt("15", 0)["t1"], 990)
pop(wt("avlanmış", 0)["t0"], 660)
pop(wt("keçilere", 0)["t0"], 660)
pop(wt("12'si", 1)["t1"], 990)
pop(wt("3'ü", 1)["t1"], 1200)
pop(wt("kıyısındaydı.", 1)["t0"], 520)
pop(wt("merkezde", 2)["t0"], 880)
pop(wt("yavrularını", 2)["t0"], 990)
pop(wt("kurtarabilecek", 2)["t0"], 880)
pop(wt("ama", 3)["t0"], 1200)
pop(wt("Kaliforniya'daki", 3)["t0"], 990)
pop(wt("Diego", 3)["t0"], 1200)
pop(wt("40'ının", 4)["t1"], 990)
pop(wt("2.000'den", 4)["t1"], 1200)
pop(wt("5", 4)["t0"], 1200)
pop(wt("Takip", 4)["t0"] + 0.1, 1100)
wavfile.write("bed.wav", SR, (pad * 32767).astype(np.int16))
