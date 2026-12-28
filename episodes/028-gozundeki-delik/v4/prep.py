# v4 hazırlık: seslendirme → duraklama kısaltma → kelime zamanları (data.json) → müzik + efekt (bed.wav)
# Ses değişince (ör. ElevenLabs): vo_raw.wav + transcript.json değiştir, yeniden çalıştır; animasyon kelimelere bağlıdır.
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
MAXGAP = 0.16
SHOW = [
 "Gözünde bir delik var ve bunu hiç fark etmedin.",
 "Anlatılana göre İngiltere Kralı İkinci Charles bu deliği biliyor, tek gözünü kapatıp karşısındakilerin kafasını yok ediyordu.",
 "Şimdi sıra sende, sol gözünü kapat ve sağ gözünle soldaki artıya bak.",
 "Gözünü artıdan ayırmadan telefonu yavaşça yüzüne yaklaştır, bir anda adamın kafası kaybolacak.",
 "Çünkü görme sinirinin gözden çıktığı yerde ışığı algılayan hücre yok.",
 "Beynin o boşluğu çevredeki renklerle boyuyor, öbür gözün de eksiği tamamlıyor.",
 "Bir de tersini dene, sağ gözünü kapatıp adamın kafasına bak, bu kez artı kaybolacak.",
 "Sende hangisi kayboldu? Yorumlara yaz.",
]
INSERT = {(2, "bak."): .35, (3, "kaybolacak."): 2.8, (6, "kaybolacak."): 1.4}  # test süresi: sese eklenen sessizlik (sn)
tr = json.load(open("transcript.json"))["words"]
flat = [(w, si) for si, s in enumerate(SHOW) for w in s.split()]
assert len(flat) == len(tr), (len(flat), len(tr), [(a[0], b["text"]) for a, b in zip(flat, tr)])
words = [dict(w=f[0], s=f[1], t0=w["start_ms"]/1000, t1=w["end_ms"]/1000) for f, w in zip(flat, tr)]
subprocess.run("ffmpeg -v error -y -i vo_raw.wav -ac 1 -ar 44100 vo44.wav", shell=True, check=True)
sr, a = wavfile.read("vo44.wav"); a = a.astype(np.float32); os.remove("vo44.wav")
win = int(sr*.01); env = np.sqrt(np.convolve(a**2, np.ones(win)/win, "same")); quiet = env < 10**(-38/20)*32768
d = np.diff(np.r_[0, quiet.astype(int), 0]); runs = list(zip(np.where(d == 1)[0]/sr, np.where(d == -1)[0]/sr))
nz = np.where(~quiet)[0]; head, tail = max(0, nz[0]/sr-.03), min(len(a)/sr, nz[-1]/sr+.05)
cuts = []   # (başlangıç, bitiş, yerine konan sessizlik)
hold = {next(w["t1"] for w in words if (w["s"], w["w"]) == k): g for k, g in INSERT.items()}
for s0, s1 in runs:
    if s0 < head+.05 or s1 > tail-.05: continue
    h = next((g for t, g in hold.items() if s1-s0 > .12 and s0-.35 < t < s1+.1), 0)
    if h or s1-s0 > MAXGAP: g = min(MAXGAP, s1-s0); cuts.append((s0+g/2, s1-g/2, h))
assert sum(1 for c in cuts if c[2]) == len(INSERT), cuts
def tmap(t):
    t = max(head, min(tail, t)); return t-head+sum(h-max(0, min(t, c1)-c0) for c0, c1, h in cuts if t > c0)
segs, cur = [], head
for c0, c1, h in cuts+[(tail, tail, 0)]:
    x = a[int(cur*sr):int(c0*sr)].copy(); f = int(sr*.005)
    if len(x) > 2*f: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    segs += [x, np.zeros(int(h*sr), np.float32)]; cur = c1
vo = np.concatenate(segs); wavfile.write("vo.wav", sr, vo.astype(np.int16))
for w in words: w["t0"], w["t1"] = round(tmap(w["t0"]), 3), round(tmap(w["t1"]), 3)
TOTAL = round(len(vo)/sr*30)/30
S = [min(w["t0"] for w in words if w["s"] == i) for i in range(len(SHOW))]; S[0] = 0
json.dump(dict(total=TOTAL, s=S, words=words), open("data.json", "w"), ensure_ascii=False, indent=1)
print("toplam", TOTAL, "sahneler", S)

def at(p, s=0, e="t0"): return next(w[e] for w in words if w["s"] >= s and w["w"].lower().startswith(p.lower()))
SR = 44100; N = int(TOTAL*SR); bed = np.zeros(N); fx = np.zeros(N); rng = np.random.default_rng(4)
def addat(buf, t, x, g=1.):
    i = int(t*SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N-i)]; buf[i:i+len(x)] += x*g
def tt(L): return np.arange(int(L*SR))/SR
def pluck(f, L=.5): t = tt(L); return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*9)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*16))*np.exp(-t*7)*np.minimum(1, t/.003)
def bass(f, L=.42): t = tt(L); return np.sin(2*np.pi*f*t+.5*np.sin(2*np.pi*f*t))*np.exp(-t*4.5)*np.minimum(1, t/.006)
def noise(L, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), rng.standard_normal(int(L*SR)))
# müzik: meraklı pizzicato; "Sen olsan"da incelir, "değişti"de susar, büyüteçte geri gelir. Sonu başına bağlanır.
beats = round(TOTAL/.5); B = TOTAL/beats   # tam sayı vuruş: döngü dikişsiz
ch = [("Am", 110, [440, 523.25, 659.25]), ("F", 87.31, [440, 523.25, 698.46]), ("Dm", 73.42*2, [440, 587.33, 698.46]), ("E", 82.41, [415.3, 493.88, 659.25])]
q0, q1, q2 = at("telefonu", 3), S[4]-.05, S[4]   # test sırasında müzik incelir, açıklamada geri gelir
for b in range(beats):
    t = b*B; _, r, n = ch[(b//4) % 4]
    if q1-.55 < t < q2-.05: continue
    thin = q0 <= t < q1
    if not thin or b % 2 == 0: addat(bed, t, bass(r), .55 if b % 2 == 0 else .28)
    if not thin:
        for k, i in enumerate([0, 2, 1, 2] if b % 2 == 0 else [1, 2]): addat(bed, t+k*B/(4 if b % 2 == 0 else 2), pluck(n[i]), .17 if k else .24)
        addat(bed, t+B/2, noise(.05, 6000, 12000)*np.exp(-tt(.05)*70), .10)
        if b % 2: addat(bed, t, noise(.12, 1200, 4500)*np.exp(-tt(.12)*32), .12)
    else: addat(bed, t, noise(.04, 2500, 5000)*np.exp(-tt(.04)*90), .5)   # saat tiki
# efektler
def whoosh(t, L=.5, g=.5, lo=300, hi=2600): addat(fx, t-L/2, noise(L, lo, hi)*np.sin(np.pi*np.linspace(0, 1, int(L*SR)))**2, g)
def pop(t, f=700, g=.32): x = tt(.13); addat(fx, t, np.sin(2*np.pi*(f*x+f*.018*(1-np.exp(-x*45))))*np.exp(-x*32), g)
def ding(t, f=1318.5, g=.22): x = tt(.9); addat(fx, t, (np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*2.01*x)*np.exp(-x*4))*np.exp(-x*5.5), g)
def thud(t, g=.8): x = tt(.4); addat(fx, t, np.sin(2*np.pi*(48*x+4*(1-np.exp(-x*22))))*np.exp(-x*9), g)
def step(t, g=.16): addat(fx, t, noise(.07, 180, 1100)*np.exp(-tt(.07)*55), g*2)
def whistle(t, L=.42, g=.16): x = tt(L); addat(fx, t, (np.sin(2*np.pi*2350*x+5*np.sin(2*np.pi*34*x))+.6*np.sin(2*np.pi*2820*x+5*np.sin(2*np.pi*34*x)))*np.minimum(1, x/.02)*np.minimum(1, (L-x)/.05), g)
def bounce(t, g=.5): x = tt(.16); addat(fx, t, np.sin(2*np.pi*(95*x+2.2*(1-np.exp(-x*60))))*np.exp(-x*26)+.15*noise(.16, 300, 1500)*np.exp(-x*60), g)
def fan(t, ns, g=.2):
    for k, f in enumerate(ns): ding(t+k*.09, f, g)
def bleat(t, L=.55, g=.20): x = tt(L); f = 330+30*np.sin(2*np.pi*9*x); ph = 2*np.pi*np.cumsum(f)/SR; addat(fx, t, sum(np.sin(k*ph)/k for k in range(1, 9))*(.65+.35*np.sin(2*np.pi*9*x))*np.minimum(1, x/.04)*np.minimum(1, (L-x)/.12), g)
def horn(t, g=.13):
    for d in (0, .17): x = tt(.13 if d == 0 else .3); addat(fx, t+d, (np.sign(np.sin(2*np.pi*392*x))+np.sign(np.sin(2*np.pi*494*x)))*.5*np.minimum(1, x/.01)*np.minimum(1, (x[-1]-x)/.03), g)
for k in range(3): thud(.10+k*.62, .35); pop(.06+k*.62, 300+40*k, .22)
thud(at("delik", 0), .9); pop(at("delik", 0), 190, .5)
whoosh(S[1], .5, .6); fan(at("kralı", 1), [784, 987.8, 1174.7], .14)
whoosh(at("kapatıp", 1)-.1, .4, .5); pop(at("kapatıp", 1)+.05, 420, .35); whoosh(at("karşısındakilerin", 1), .4, .6)
for x in (at("kafasını", 1)-.05, at("kafasını", 1)+.28, at("yok", 1), at("yok", 1)+.28): pop(x, 520, .5); whoosh(x+.1, .3, .6, 800, 5000); thud(x, .4)
whoosh(S[2], .5, .7); pop(at("sol", 2), 520, .4); ding(at("soldaki", 2), 1318.5, .18)
whoosh(at("yavaşça", 3)+.5, 1.6, .25, 200, 1200); pop(at("telefonu", 3), 600, .3)
whoosh(S[4], .5, .8); pop(at("sinirinin", 4)-.2, 620, .35); whoosh(at("yerde", 4)-.35, .5, .8)
thud(at("hücre", 4), 1.); pop(at("hücre", 4), 220, .4)
whoosh(S[5], .5, .6)
for k in range(5): whoosh(at("çevredeki", 5)+k*.30, .28, .45, 600, 3500)
pop(at("öbür", 5), 560, .4); fan(at("tamamlıyor", 5), [987.8, 1318.5, 1568], .16); pop(at("tamamlıyor", 5), 480, .4)
whoosh(S[6], .5, .6); pop(at("sağ", 6), 520, .4); ding(at("adamın", 6), 1318.5, .16)
whoosh(S[7], .45, .7); pop(at("hangisi", 7), 520, .4); pop(at("hangisi", 7)+.16, 700, .4)
# seslendirme sırasında müzik kısılır
e = np.abs(np.interp(np.arange(N)/SR, np.arange(len(vo))/sr, vo))/32768; e = np.convolve(e, np.ones(4410)/4410, "same"); duck = 1-.5*np.clip(e/.05, 0, 1)
amb = noise(TOTAL+.01, 200, 900)[:N]*.010
out = bed/np.abs(bed).max()*.30*duck+fx*.30+amb
wavfile.write("bed.wav", SR, (np.clip(out, -1, 1)*32767).astype(np.int16))
