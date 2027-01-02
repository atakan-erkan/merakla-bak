# v4 hazırlık: seslendirme → duraklama kısaltma → kelime zamanları (data.json) → müzik + efekt (bed.wav)
# Ses değişince (ör. ElevenLabs): vo_raw.wav + transcript.json değiştir, yeniden çalıştır; animasyon kelimelere bağlıdır.
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
MAXGAP = 0.20
SHOW = [
 "Şu kazaya iyi bak, çünkü kendi gözünle gördüğün bir şeyi doğru hatırlarsın, değil mi?",
 "Peki arabalar parçalandığında yere saçılan kırık camları gördün mü?",
 "1974'te psikolog Elizabeth Loftus, 150 öğrenciye bir kaza filmi izletti ve arabaların hızını sordu.",
 "Ama kimine “çarptığında”, kimine “parçalandığında” dedi, bir hafta sonra da kırık cam görüp görmediklerini sordu.",
 "“Parçalandı” sözünü duyan 50 kişiden 16'sı cam gördüğünü söyledi, oysa filmde hiç kırık cam yoktu.",
 "Az önce ben de sana “parçalandı” dedim, cam görmediysen tebrikler, çünkü o kazada tek bir cam bile kırılmadı.",
 "Şimdi başa dön, kazayı uzaktan izleyen bir hayvan var, hangisi olduğunu yorumlara yaz.",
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
hold = next(w["t1"] for w in words if w["w"] == "mü?")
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
# müzik: meraklı dedektif pizzicatosu; polis sorusunda incelir (saat tiki), "gördün mü?"den sonra susar, 1974 ile geri gelir; "kırık cam yoktu"da kısa durur. Sonu başına bağlanır.
beats = round(TOTAL/.5); B = TOTAL/beats   # tam sayı vuruş: döngü dikişsiz
ch = [("Am", 110, [440, 523.25, 659.25]), ("F", 87.31, [440, 523.25, 698.46]), ("Dm", 73.42*2, [440, 587.33, 698.46]), ("E", 82.41, [415.3, 493.88, 659.25])]
q0, q1, q2 = S[1], at("gördün", 1), S[2]
h0, h1 = at("hiç", 4)-.05, S[5]-.05
for b in range(beats):
    t = b*B; _, r, n = ch[(b//4) % 4]
    if q1-.05 < t < q2-.05 or h0 < t < h1: continue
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
def clank(t, g=.3, f=900):
    x = tt(.35); addat(fx, t, sum(np.sin(2*np.pi*f*m*x)*np.exp(-x*(14+5*i)) for i, m in enumerate([1, 1.83, 2.71, 3.9]))/2.5, g)
def screech(t, L, g=.16): x = tt(L); addat(fx, t, (np.sin(2*np.pi*np.cumsum(1250+60*np.sin(2*np.pi*31*x)-180*x/L)/SR)*.6+noise(L, 1500, 3800)[:len(x)]*.7)*np.minimum(1, x/.03)*np.minimum(1, (L-x)/.04), g)
# kaza: lastik sesi → tok teneke çarpması (cam sesi YOK, bilerek) → yuvarlanan jant kapağı → buhar
H = at("bak", 0)
screech(.02, H-.06); thud(H, 1.5); thud(H+.05, 1.0); addat(fx, H, noise(.30, 150, 1500)*np.exp(-tt(.30)*16), 1.5); clank(H+.01, .45, 420); clank(H+.09, .25, 610)
for k in range(9): clank(H+.45+.43*(1-.82**k)/.18*.42, .13*.88**k, 1150)
addat(fx, H+.25, noise(2.2, 2500, 7000)*np.exp(-tt(2.2)*1.6)*np.minimum(1, tt(2.2)/.1), .10)
whoosh(S[1], .35, .5); pop(at("parçalandığında", 1), 420, .3); pop(at("kırık", 1), 700); ding(at("gördün", 1), 987.8, .22)
for k in range(2): step(at("mü", 1, "t1")+.05+k*.22, .3)
whoosh(S[2], .4, .6); ding(S[2]+.05, 880, .2)
for k in range(18): step(S[2]+.1+k*.085, .07)      # film makinesi
pop(at("Elizabeth", 2), 660)
whoosh(at("150", 2), .4, .5)
for k in range(12): pop(at("150", 2)+k*.035, 420+30*k, .15)
mini = at("150", 2)+(S[3]-at("150", 2))*.9/2.6
thud(mini, .8); clank(mini, .18, 500)
pop(at("hızını", 2)-.1, 760); ding(at("hızını", 2)+.05, 1174.7, .2)
whoosh(S[3], .4, .5); thud(at("“çarptı", 3), .6); pop(at("“çarptı", 3), 440, .35); thud(at("“parça", 3), 1.0); pop(at("“parça", 3), 620, .35); clank(at("“parça", 3)+.03, .14, 520)
whoosh(at("bir", 3), .4, .5)
for k in range(7): step(at("bir", 3)-.05+k*.13, .3)
for k in range(7): ding(at("kırık", 3)-.05+k*.09, 2093+180*k, .05)
whoosh(S[4], .4, .5); pop(at("50", 4), 600)
for k in range(16): pop(at("16", 4)-.1+k*.03, 520+45*k, .17)
ding(at("16", 4)+.42, 1568, .24); pop(at("cam", 4)+.28, 480, .25)
whoosh(at("oysa", 4), .35, .5); thud(at("hiç", 4), 1.0); ding(at("yoktu", 4), 659.25, .2)
whoosh(S[5], .4, .5); pop(at("ben", 5), 560); thud(at("“parça", 5), .7)
pop(at("cam", 5), 700)
for k, f in enumerate([1046.5, 1318.5, 1568]): ding(at("tebrikler", 5)+k*.08, f, .18)
whoosh(at("çünkü", 5), .35, .5)
for k, t_ in enumerate([at("tek", 5)+.1, at("tek", 5)+.32, at("kırılmadı", 5)+.18, at("kırılmadı", 5)+.4]): ding(t_, 1568+130*k, .12)
whoosh(S[6], .5, .7)
x = tt(1.1); addat(fx, S[6]+.25, np.sin(2*np.pi*np.cumsum(700-420*x/1.1+90*np.sin(2*np.pi*14*x))/SR)*np.sin(np.pi*x/1.1), .10)   # geri sarma
ding(at("hayvan", 6), 987.8, .2); ding(at("hangisi", 6), 1046.5, .2); ding(at("yorumlara", 6), 1174.7)
whoosh(TOTAL-.12, .4, .5)
# seslendirme sırasında müzik kısılır
e = np.abs(np.interp(np.arange(N)/SR, np.arange(len(vo))/sr, vo))/32768; e = np.convolve(e, np.ones(4410)/4410, "same"); duck = 1-.5*np.clip(e/.05, 0, 1)
amb = noise(TOTAL+.01, 200, 900)[:N]*.010
out = bed/np.abs(bed).max()*.30*duck+fx*.30+amb
wavfile.write("bed.wav", SR, (np.clip(out, -1, 1)*32767).astype(np.int16))
