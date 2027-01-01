# v4 hazırlık: seslendirme → duraklama kısaltma → kelime zamanları (data.json) → müzik + efekt (bed.wav)
# Ses değişince (ör. ElevenLabs): vo_raw.wav + transcript.json değiştir, yeniden çalıştır; animasyon kelimelere bağlıdır.
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
MAXGAP = 0.20
SHOW = [
 "Sence bir odaya kaç kişi toplarsan, ikisinin aynı gün doğmuş olma ihtimali yarıyı geçer?",
 "Bir yılda 365 gün var diye belki 180 dedin, ama yalnızca 23 kişi yetiyor.",
 "2014 Dünya Kupası'nda 32 takımın hepsi 23 kişiydi ve tam 16'sında aynı gün doğmuş iki oyuncu vardı.",
 "Şaşırıyorsun, çünkü yalnızca kendine eş arıyorsun, oysa odadaki herkes birbiriyle eşleşebilir.",
 "23 kişiden 253 farklı çift çıkıyor, yani 253 ayrı şans.",
 "Ama senin doğum gününü paylaşan birini arıyorsan, 23 kişi yetmez, bu sefer 253 kişi lazım.",
 "Şimdi başa dön, bu partideki 23 kişiden ikisi aynı gün doğdu, hangi gün olduğunu yorumlara yaz.",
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
# seçim yapılırken kısa bir düşünme boşluğu kalsın
hold = words[13]["t1"]
cuts = []
for s0, s1 in runs:
    g = .50 if abs(s0-hold) < .45 else MAXGAP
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
# müzik: parti pizzicatosu; tahmin (365/180) boyunca incelir (saat tiki), "23"ten önce susar, "23"te geri gelir. Sonu başına bağlanır.
beats = round(TOTAL/.5); B = TOTAL/beats   # tam sayı vuruş: döngü dikişsiz
ch = [("C", 130.81, [523.25, 659.25, 783.99]), ("Am", 110, [440, 523.25, 659.25]), ("F", 87.31, [440, 523.25, 698.46]), ("G", 98, [392, 493.88, 587.33])]
q0, q1, q2 = at("365", 1), at("dedin", 1, "t1"), at("23", 1)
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
whoosh(.08, .3, .5); thud(.22, 1.0); step(.24, .4)
for k in range(6): pop(.05+k*.045, 500+90*k, .2)
for k in range(5): step(at("ihtimali", 0)+k*.13, .22)
ding(at("yarıyı", 0), 1046.5, .18)
whoosh(S[1], .4, .5)
for k in range(12): pop(at("365", 1)-.05+k*.07, 480+28*k, .16)
ding(at("180", 1), 880, .2); pop(at("180", 1), 420, .3)
whoosh(at("ama", 1), .4, .6); thud(at("23", 1), 1.0); ding(at("23", 1), 1318.5, .28); ding(at("yetiyor", 1), 1568, .2)
whoosh(S[2], .4, .5)
for k in range(2): thud(at("2014", 2)+.12+k*.62, .5); pop(at("2014", 2)+.12+k*.62, 300, .3)
whoosh(at("32", 2), .4, .6)
for k in range(8): pop(at("32", 2)+k*.055, 420+40*k, .18)
ding(at("23", 2), 987.8, .2)
for k in range(16): pop(at("16", 2)-.1+k*.035, 560+45*k, .17)
ding(at("16", 2)+.5, 1568, .24); whoosh(at("aynı", 2)+.1, .35, .5); pop(at("iki", 2), 700); pop(at("oyuncu", 2), 880); ding(at("oyuncu", 2), 1318.5, .22)
whoosh(S[3], .4, .5); whoosh(at("kendine", 3)+.3, .9, .7, 500, 3500)
for k in range(11): pop(at("kendine", 3)+k*.07, 600+20*k, .12)
x = tt(1.3); addat(fx, at("herkes", 3), np.sin(2*np.pi*np.cumsum(260+900*(x/1.3)**2)/SR)*np.minimum(1, (1.3-x)/.1)*np.minimum(1, x/.1), .12); whoosh(at("birbiriyle", 3)+.2, 1.3, .7, 400, 3000)
whoosh(S[4], .4, .5)
for k in range(14): pop(at("253", 4)+k*.05, 500+45*k, .14)
thud(at("253", 4)+.68, .8); ding(at("253", 4)+.68, 1318.5, .26); ding(at("Yani", 4)+.2, 1046.5, .2); ding(at("şans", 4), 1568, .22)
whoosh(S[5], .4, .5); pop(at("senin", 5), 660)
for k in range(2): pop(at("yetmez", 5)+k*.16, 240-30*k, .5)
whoosh(at("sefer", 5)+.35, 1.1, .9, 200, 2200)
for k in range(18): pop(at("sefer", 5)+k*.05, 380+30*k, .15)
thud(at("253", 5)+.5, 1.0); ding(at("253", 5)+.5, 1318.5, .26)
whoosh(at("başa", 6), .5, .7); ding(at("ikisi", 6), 987.8, .2); ding(at("Hangi", 6), 1046.5, .2); ding(at("yorumlara", 6), 1174.7)
whoosh(TOTAL-.12, .4, .5)
# seslendirme sırasında müzik kısılır
e = np.abs(np.interp(np.arange(N)/SR, np.arange(len(vo))/sr, vo))/32768; e = np.convolve(e, np.ones(4410)/4410, "same"); duck = 1-.5*np.clip(e/.05, 0, 1)
amb = noise(TOTAL+.01, 200, 900)[:N]*.010
out = bed/np.abs(bed).max()*.30*duck+fx*.30+amb
wavfile.write("bed.wav", SR, (np.clip(out, -1, 1)*32767).astype(np.int16))
