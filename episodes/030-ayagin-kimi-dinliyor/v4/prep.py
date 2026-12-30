# v4 hazırlık: seslendirme → duraklama kısaltma → kelime zamanları (data.json) → müzik + efekt (bed.wav)
# Ses değişince (ör. ElevenLabs): vo_raw.wav + transcript.json değiştir, yeniden çalıştır; animasyon kelimelere bağlıdır.
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
MAXGAP = 0.20
SHOW = [
 "Kendi ayağına söz geçirebildiğinden emin misin?",
 "Otur, sağ ayağını kaldır ve saat yönünde çevirmeye başla, sakın durma.",
 "Ayağın dönerken sağ elinle havaya kocaman bir 6 çiz.",
 "Ayağın birden ters yöne döndü, değil mi? Dönmediyse tebrikler, bunu herkes başaramıyor.",
 "1982'de İtalyan araştırmacılar, aynı taraftaki el ile ayağın aynı yöne gitmeye yatkın olduğunu gösterdi. Ters yöne zorlayınca ikisi yine aynı yöne kayıyordu.",
 "Çünkü sağ elini de sağ ayağını da beyninin sol yarısı yönetiyor ve iki zıt hareketi birlikte yürütmekte zorlanıyor.",
 "Şimdi başa dön ve sol ayağınla dene, büyük ihtimalle daha kolay gelecek.",
 "Seninki döndü mü, dayandı mı? Yorumlara yaz.",
]
tr = json.load(open("transcript.json"))["words"]
flat = [(w, si) for si, s in enumerate(SHOW) for w in s.split()]
assert len(flat) == len(tr), (len(flat), len(tr), [(a[0], b["text"]) for a, b in zip(flat, tr)])
words = [dict(w=f[0], s=f[1], t0=w["start_ms"]/1000, t1=w["end_ms"]/1000) for f, w in zip(flat, tr)]
subprocess.run("ffmpeg -v error -y -i vo_raw.wav -ac 1 -ar 44100 vo44.wav", shell=True, check=True)
sr, a = wavfile.read("vo44.wav"); a = a.astype(np.float32); os.remove("vo44.wav")
win = int(sr*.01); env = np.sqrt(np.convolve(a**2, np.ones(win)/win, "same")); quiet = env < 10**(-38/20)*32768
d = np.diff(np.r_[0, quiet.astype(int), 0]); runs = list(zip(np.where(d == 1)[0]/sr, np.where(d == -1)[0]/sr))
nz = np.where(~quiet)[0]; head, tail = max(0, nz[0]/sr-.03), min(len(a)/sr, nz[-1]/sr+.05)
# izleyici hareketi yapabilsin: "durma." ve "çiz." sonrası boşluk uzar (HOLD: eklenen sessizlik, sn)
HOLD = {next(w["t1"] for w in words if w["w"] == "durma."): .25, next(w["t1"] for w in words if w["w"] == "çiz."): .75}
ins = []
cuts = []
for s0, s1 in runs:
    h = next((v for k, v in HOLD.items() if abs(s0-k) < .2), 0); g = .42 if h else MAXGAP
    if h: ins.append(((s0+s1)/2, h))
    if s0 > head+.05 and s1 < tail-.05 and s1-s0 > g: cuts.append((s0+g/2, s1-g/2) if not h else (s1-.1-(s1-s0-g), s1-.1))
def s_at(p): return p
assert len(ins) == 2, ins
def tmap(t):
    t = max(head, min(tail, t)); return t-head-sum(max(0, min(t, c1)-c0) for c0, c1 in cuts if t > c0)+sum(h for p, h in ins if t > s_at(p))
segs, cur = [], head
PTS = sorted([(c0, c1, 0) for c0, c1 in cuts]+[(p, p, h) for p, h in ins]+[(tail, tail, 0)])
for c0, c1, hh in PTS:
    x = a[int(cur*sr):int(c0*sr)].copy(); f = int(sr*.005)
    if len(x) > 2*f: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    segs.append(x); segs.append(np.zeros(int(hh*sr), np.float32)); cur = c1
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
# müzik: meraklı pizzicato; izleyici 6 çizerken saat tikine iner, ayak ters dönünce geri gelir. Sonu başına bağlanır.
beats = round(TOTAL/.5); B = TOTAL/beats   # tam sayı vuruş: döngü dikişsiz
ch = [("Am", 110, [440, 523.25, 659.25]), ("F", 87.31, [440, 523.25, 698.46]), ("Dm", 73.42*2, [440, 587.33, 698.46]), ("E", 82.41, [415.3, 493.88, 659.25])]
q0, q1, q2 = S[2], S[3]-.02, S[3]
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
def squeak(t, L=.22, f0=500, f1=1100, g=.12): x = tt(L); addat(fx, t, np.sin(2*np.pi*np.cumsum(np.linspace(f0, f1, len(x)))/SR)*np.sin(np.pi*x/L), g)
for k in range(6): squeak(.04+k*.36, .18, 420+60*(k % 3), 760+80*(k % 3), .12); pop(.04+k*.36, 430+60*(k % 3), .18)
whoosh(S[1], .4, .5); thud(S[1]+.22, .8); whoosh(at("sağ", 1), .4, .6); pop(at("kaldır", 1), 520, .3)
for t in np.arange(at("saat", 1), S[3]-.7, .62): whoosh(t+.3, .5, .28, 300, 1500)
ding(at("saat", 1), 987.8, .16)
D0, D1 = at("kocaman", 2)-.1, S[3]-.12; L = D1-D0; x = tt(L)
addat(fx, D0, np.sin(2*np.pi*np.cumsum(520+420*np.sin(np.pi*x/L*1.5))/SR)*np.sin(np.pi*x/L)**.5, .10); addat(fx, D0, noise(L, 1500, 6000)[:len(x)]*np.sin(np.pi*x/L), .16)
squeak(S[3]-.5, .5, 1200, 260, .20); thud(S[3], 1.); whoosh(at("ters", 3), .5, .8); thud(at("ters", 3), .7)
for k in range(3): pop(at("değil", 3)+k*.12, 380+90*k, .28)
whoosh(at("Dönmediyse", 3), .4, .6)
for k, f in enumerate((880, 1108.7, 1318.5, 1760)): ding(at("tebrikler", 3)+k*.09, f, .15)
whoosh(S[4], .5, .7); pop(at("İtalyan", 4), 620, .3)
A0, A1, A2 = at("aynı", 4), at("Ters", 4), at("yine", 4)
for k, t in enumerate(np.arange(A0, A1-.1, .45)): pop(t, 520 if k % 2 else 660, .20)
thud(A1, .8)
for k in range(5): squeak(A1+.1+k*.24, .16, 700-60*k, 420, .12)
squeak(A2-.1, .35, 400, 1100, .16); ding(A2+.25, 1318.5, .18)
whoosh(S[5], .5, .7); ding(at("elini", 5), 880, .16); ding(at("ayağını", 5), 987.8, .16); ding(at("sol", 5), 1318.5, .22)
for k in range(9): addat(fx, at("zıt", 5)+k*.17, noise(.05, 2500, 9000)*np.exp(-tt(.05)*30), .32)
thud(at("zıt", 5), .8); whoosh(at("zorlanıyor", 5)+.2, .7, .6, 1500, 7000)
whoosh(S[6], .5, .7); pop(at("sol", 6), 620, .35); ding(at("kolay", 6), 1108.7, .16); ding(at("kolay", 6)+.1, 1318.5, .16)
whoosh(S[7], .4, .6); pop(at("döndü", 7), 420, .35); pop(at("dayandı", 7), 640, .35)
for k in range(4): t = TOTAL-1.40+k*.36; squeak(t, .18, 420+60*(k % 3), 760+80*(k % 3), .12); pop(t, 430+60*(k % 3), .18)
# seslendirme sırasında müzik kısılır
e = np.abs(np.interp(np.arange(N)/SR, np.arange(len(vo))/sr, vo))/32768; e = np.convolve(e, np.ones(4410)/4410, "same"); duck = 1-.5*np.clip(e/.05, 0, 1)
amb = noise(TOTAL+.01, 200, 900)[:N]*.010
out = bed/np.abs(bed).max()*.30*duck+fx*.30+amb
wavfile.write("bed.wav", SR, (np.clip(out, -1, 1)*32767).astype(np.int16))
