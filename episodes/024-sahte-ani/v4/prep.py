# v4 hazırlık: seslendirme → duraklama kısaltma → kelime zamanları (data.json) → müzik + efekt (bed.wav)
# Ses değişince (ör. ElevenLabs): vo_raw.wav + transcript.json değiştir, yeniden çalıştır; animasyon kelimelere bağlıdır.
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
MAXGAP = 0.20
SHOW = [
 "Hafızana güveniyorsun, değil mi? O zaman şu 8 kelimeyi aklında tut.",
 "Yatak, yastık, gece, rüya, yorgan, pijama, horlamak, esnemek.",
 "Şimdi dürüst ol, bu listede gece var mıydı? Peki ya uyku?",
 "Gece vardı, ama uyku kelimesini sana hiç söylemedim.",
 "İki psikolog öğrencilere böyle listeler dinletti ve öğrenciler, listede olmayan o tek kelimeyi denemelerin %55'inde hatırladı.",
 "Çünkü benzer kelimeler duyunca beynin ortak anlamı da canlandırır ve sonra onu gerçekten duyduğunu sanabilir.",
 "Peki listenin altıncı kelimesi neydi? Hatırlamıyorsan başa dön ve cevabını yorumlara yaz.",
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
# kelimeden sonra kalacak boşluk (sn): liste kelimeleri okunabilsin, "uyku?" sonrası izleyici düşünsün
GAP = {(w["w"], w["s"]): .36 for w in words if w["s"] == 1}
GAP.update({("tut.", 0): .40, ("esnemek.", 1): .45, ("mıydı?", 2): .50, ("uyku?", 2): 1.05, ("neydi?", 6): .55})
cuts = []   # (c0, c1, eklenen sessizlik)
for s0, s1 in runs:
    if s0 <= head+.05 or s1 >= tail-.05 or s1-s0 < .08: continue
    w = min(words, key=lambda w: abs(w["t1"]-s0)); g = GAP.get((w["w"], w["s"]), min(MAXGAP, s1-s0)); d = s1-s0
    if d > g: cuts.append((s0+g/2, s1-g/2, 0))
    elif d < g: cuts.append(((s0+s1)/2, (s0+s1)/2, g-d))
def tmap(t):
    t = max(head, min(tail, t)); return t-head-sum(max(0, min(t, c1)-c0)-ex for c0, c1, ex in cuts if t > c0)
segs, cur = [], head
for c0, c1, ex in cuts+[(tail, tail, 0)]:
    x = a[int(cur*sr):int(c0*sr)].copy(); f = int(sr*.005)
    if len(x) > 2*f: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    segs.append(x); segs.append(np.zeros(int(ex*sr), np.float32)); cur = c1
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
q0, q1, q2 = S[2], at("uyku?", 2, "t1")+.3, S[3]
for b in range(beats):
    t = b*B; _, r, n = ch[(b//4) % 4]
    thin = q0 <= t < q2-.05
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
whoosh(.32, .5, .8); thud(.42, .7); pop(.44, 240, .4)                       # yastık
whoosh(at("O", 0), .5, .6)
for k in range(8): pop(at("8", 0)+k*.07, 420+60*k, .24)
for k in range(8):
    t = next(w for w in words if w["s"] == 1 and w["w"] == SHOW[1].split()[k])["t0"]; whoosh(t-.12, .34, .45, 400, 3200); pop(t+.02, 520+30*k, .22)
whoosh(S[2], .4, .5); whoosh(at("gece", 2)-.1, .3, .4); pop(at("gece", 2), 620); whoosh(at("uyku", 2)-.1, .3, .5); thud(at("uyku", 2), .8)
whoosh(S[3]-.05, .35, .5); ding(at("vardı", 3), 1318.5); whoosh(at("uyku", 3)-.1, .3, .5); thud(at("hiç", 3), 1.0); whoosh(at("söylemedim", 3)+.35, .8, .9, 200, 1800)
whoosh(S[4], .4, .5); pop(S[4]+.1, 330, .3); pop(S[4]+.35, 390, .3)
for t in np.arange(at("dinletti", 4)-.5, at("ve", 4), .16): addat(fx, t, noise(.03, 3000, 7000)*np.exp(-tt(.03)*110), .25)
whoosh(at("ve", 4), .4, .5)
for t in np.arange(at("öğrenciler", 4), at("tek", 4), .13): addat(fx, t, noise(.09, 2500, 6500)*np.sin(np.pi*np.linspace(0, 1, int(.09*SR))), .14)
whoosh(at("denemelerin", 4)-.1, .4, .6)
for k in range(11): pop(at("%55", 4)-.1+k*.07, 330+35*k, .26)
thud(at("hatırladı.", 4), .8)
whoosh(S[5], .4, .5)
for k in range(8): pop(at("benzer", 5)+k*.11, 440+40*k, .18)
ding(at("canlandırır", 5), 987.8, .3); ding(at("canlandırır", 5)+.12, 1318.5, .25); whoosh(at("sonra", 5), .5, .6)
whoosh(S[6], .4, .5); thud(at("altıncı", 6), .8); pop(at("altıncı", 6), 300, .4)
L = TOTAL-at("yorumlara", 6)-.1; x = tt(L); addat(fx, at("yorumlara", 6)+.1, (np.sin(2*np.pi*np.cumsum(300+1500*(x/L)**2+120*np.sin(2*np.pi*17*x))/SR)*.12+noise(L, 700, 6000)[:len(x)]*.35)*(x/L)**1.4*np.minimum(1, (L-x)/.03), 1.)
# seslendirme sırasında müzik kısılır
e = np.abs(np.interp(np.arange(N)/SR, np.arange(len(vo))/sr, vo))/32768; e = np.convolve(e, np.ones(4410)/4410, "same"); duck = 1-.5*np.clip(e/.05, 0, 1)
amb = noise(TOTAL+.01, 200, 900)[:N]*.010
out = bed/np.abs(bed).max()*.30*duck+fx*.30+amb
wavfile.write("bed.wav", SR, (np.clip(out, -1, 1)*32767).astype(np.int16))
