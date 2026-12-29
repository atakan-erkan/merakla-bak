# v4 hazırlık: seslendirme → duraklama kısaltma → kelime zamanları (data.json) → müzik + efekt (bed.wav)
# Ses değişince (ör. ElevenLabs): vo_raw.wav + transcript.json değiştir, yeniden çalıştır; animasyon kelimelere bağlıdır.
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
MAXGAP = 0.16
TEMPO = 1.04  # 36 saniyeye sığsın diye hafif hızlandırma
SHOW = [
 "Bahçe sandalyene balon bağlasan uçmazdın, değil mi?",
 "1982'de Los Angeles'ta Larry Walters adlı bir kamyon şoförü, sandalyesine 42 dev balon bağladı.",
 "Çok yükselmeyi düşünmüyordu, ama ip koptu ve sandalye bir anda göğe fırladı.",
 "Yaklaşık 4.900 metreye çıktı ve yolcu uçağı pilotları, gökyüzünde sandalyede oturan bir adam gördü.",
 "İnmek için birkaç balonu patlattı, sonunda elektrik tellerine takıldı ve sapasağlam kurtuldu.",
 "Peki sen parti balonuyla uçmak istesen? 60 kiloysan 4.000'den fazla balon gerekirdi.",
 "Bu arada, Larry havadayken elinden bir şey düştü. Gördüysen tebrikler, kaçırdıysan başa dön ve yorumlara yaz: Ne düştü?",
]
tr = json.load(open("transcript.json"))["words"]
flat = [(w, si) for si, s in enumerate(SHOW) for w in s.split()]
assert len(flat) == len(tr), (len(flat), len(tr), [(a[0], b["text"]) for a, b in zip(flat, tr)])
words = [dict(w=f[0], s=f[1], t0=w["start_ms"]/1000/TEMPO, t1=w["end_ms"]/1000/TEMPO) for f, w in zip(flat, tr)]
subprocess.run(f"ffmpeg -v error -y -i vo_raw.wav -af atempo={TEMPO} -ac 1 -ar 44100 vo44.wav", shell=True, check=True)
sr, a = wavfile.read("vo44.wav"); a = a.astype(np.float32); os.remove("vo44.wav")
win = int(sr*.01); env = np.sqrt(np.convolve(a**2, np.ones(win)/win, "same")); quiet = env < 10**(-38/20)*32768
d = np.diff(np.r_[0, quiet.astype(int), 0]); runs = list(zip(np.where(d == 1)[0]/sr, np.where(d == -1)[0]/sr))
nz = np.where(~quiet)[0]; head, tail = max(0, nz[0]/sr-.03), min(len(a)/sr, nz[-1]/sr+.05)
# "istesen?" sonrası düşünme boşluğu daha uzun kalsın
hold = next(w["t1"] for w in words if w["w"] == "istesen?")
cuts = []
for s0, s1 in runs:
    g = .42 if abs(s0-hold) < .35 else MAXGAP
    if s0 > head+.05 and s1 < tail-.05 and s1-s0 > g: cuts.append((s0+g/2, s1-g/2))
def tmap(t):
    t = max(head, min(tail, t)); return t-head-sum(max(0, min(t, c1)-c0) for c0, c1 in cuts if t > c0)
segs, cur = [], head
for c0, c1 in cuts+[(tail, tail)]:
    x = a[int(cur*sr):int(c0*sr)].copy(); f = int(sr*.005)
    if len(x) > 2*f: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    segs.append(x); cur = c1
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
# müzik: meraklı pizzicato; "Peki sen"de incelir, "istesen?"de susar, "60 kiloysan"da geri gelir. Sonu başına bağlanır.
beats = round(TOTAL/.5); B = TOTAL/beats   # tam sayı vuruş: döngü dikişsiz
ch = [("Am", 110, [440, 523.25, 659.25]), ("F", 87.31, [440, 523.25, 698.46]), ("Dm", 73.42*2, [440, 587.33, 698.46]), ("E", 82.41, [415.3, 493.88, 659.25])]
q0, q1, q2 = S[5], at("istesen?", 5, "t1"), at("60", 5)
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
def bang(t, g=.9): addat(fx, t, noise(.22, 500, 7000)*np.exp(-tt(.22)*38), g); thud(t, .5)
def squeak(t, L=.22, f0=500, f1=1100, g=.12): x = tt(L); addat(fx, t, np.sin(2*np.pi*np.cumsum(np.linspace(f0, f1, len(x)))/SR)*np.sin(np.pi*x/L), g)
def wind(t, L, g=.16): addat(fx, t, noise(L, 250, 1100)*(.7+.3*np.sin(2*np.pi*.7*tt(L)))*np.minimum(1, tt(L)/.3)*np.minimum(1, (L-tt(L))/.3), g)
for k in range(8): squeak(.05+k*.3, .16, 420+50*(k % 4), 760+60*(k % 4), .10); pop(.05+k*.3, 430+60*(k % 4), .18)
B0, B1 = at("sandalyesine", 1)-.9, at("bağladı.", 1)
whoosh(S[1], .5, .6)
for k in range(21): t = B0+(B1-B0)*k/21; squeak(t, .12, 300+14*k, 520+22*k, .10); pop(t+.05, 300+16*k, .15)
ding(B1, 1046.5, .16)
KP = at("koptu", 2); bang(KP, .8); squeak(KP, .5, 300, 1500, .12); whoosh(at("göğe", 2)+.1, 1.3, 1.1, 250, 3200)
wind(S[3]-.1, at("elektrik", 4)-S[3], .16)
for k in range(12): pop(at("4.900", 3)-.3+k*.09, 380+45*k, .13)
ding(at("metreye", 3), 1318.5)
whoosh(at("yolcu", 3), .5, .6); thud(at("pilotları", 3), .5); whoosh(at("gökyüzünde", 3)+.8, 2.2, 1.1, 100, 900)
P0, P1 = at("birkaç", 4), at("patlattı,", 4)
for t in (P0, (P0+P1)/2, P1+.18): bang(t, 1.)
x = at("elektrik", 4); whoosh(x, .5, .7); thud(at("takıldı", 4), .9)
for k in range(5): addat(fx, at("takıldı", 4)+k*.11, noise(.05, 2500, 9000)*np.exp(-tt(.05)*30), .5)
for k, f in enumerate((880, 1108.7, 1318.5)): ding(at("sapasağlam", 4)+k*.09, f, .16)
whoosh(S[5], .4, .6); pop(at("parti", 5), 520, .3); squeak(at("uçmak", 5), .4, 700, 300, .12)
C0, C1 = at("4.000'den", 5), at("gerekirdi.", 5)
for k in range(40): t = C0+(C1-C0)*(k/40)**.8; pop(t, 320+18*k+60*rng.random(), .13)
whoosh((C0+C1)/2, C1-C0, .7); thud(C1, .7); ding(C1, 1318.5, .16)
whoosh(S[6], .4, .5); wind(S[6], at("yorumlara", 6)-S[6], .13); squeak(at("düştü.", 6), .55, 1300, 280, .16)
pop(at("Gördüysen", 6), 660, .35); ding(at("tebrikler", 6), 1108.7, .18)
whoosh(at("yorumlara", 6)-.05, .45, .7)
for k in range(4): t = TOTAL-1.15+k*.3; squeak(t, .16, 420+50*k, 760+60*k, .10); pop(t, 430+60*k, .18)
# seslendirme sırasında müzik kısılır
e = np.abs(np.interp(np.arange(N)/SR, np.arange(len(vo))/sr, vo))/32768; e = np.convolve(e, np.ones(4410)/4410, "same"); duck = 1-.5*np.clip(e/.05, 0, 1)
amb = noise(TOTAL+.01, 200, 900)[:N]*.010
out = bed/np.abs(bed).max()*.30*duck+fx*.30+amb
wavfile.write("bed.wav", SR, (np.clip(out, -1, 1)*32767).astype(np.int16))
