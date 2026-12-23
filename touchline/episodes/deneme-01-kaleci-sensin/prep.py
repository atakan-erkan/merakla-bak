# v4 hazırlık: seslendirme → duraklama kısaltma → kelime zamanları (data.json) → müzik + efekt (bed.wav)
# Ses değişince (ör. ElevenLabs): vo_raw.wav + transcript.json değiştir, yeniden çalıştır; animasyon kelimelere bağlıdır.
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
MAXGAP = 0.20
SHOW = [
 "Kaleci sensin! Sağ mı, sol mu? Hemen seç!",
 "Seçtiysen, golü yedin. Çünkü sana bir seçeneği söylemedim: orta.",
 "Araştırmacılar 286 penaltıyı inceledi. Kaleciler, %94'ünde bir köşeye atladı.",
 "Oysa ortada kalanlar, topu iki kat daha sık kurtardı.",
 "Peki neden atlıyorlar? Araştırmacılara göre, kıpırdamadan gol yemek, atlayıp gol yemekten daha kötü hissettiriyor.",
 "Üstelik ipucu, ilk saniyede gözünün önündeydi. Oyuncunun yere bastığı ayak, topun gideceği yeri ele verebilir.",
 "İnanmıyorsan başa dön. Bu kez topa değil, o ayağa bak.",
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
hold = [w["t1"] for w in words if w["w"] in ("seç!", "orta.")]   # vuruş ve "orta" sonrası nefes
cuts = []
for s0, s1 in runs:
    g = .40 if min(abs(s0-h) for h in hold) < .35 else MAXGAP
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

# ---- müzik: tribün alkışı (güm güm şak) + bas; "seç!" öncesi kalp atışı. Efektler kelimelere bağlı.
B = TOTAL/round(TOTAL/.5); ch = [(110, [440, 523.25, 659.25]), (87.31, [440, 523.25, 698.46]), (130.81, [392, 523.25, 659.25]), (98, [392, 493.88, 587.33])]
kick_t = at("seç!")+.12; zone = at("Çünkü", 1); drop = SC2 = S[2]
def tom(g=1.): x = tt(.28); return np.sin(2*np.pi*(70*x+5*(1-np.exp(-x*30))))*np.exp(-x*13)*g
def clap(g=1.): x = tt(.16); return noise(.16, 900, 5200)*(np.exp(-x*38)+.6*np.exp(-np.abs(x-.018)*160))*g
def ding(t, f=1318.5, g=.22): x = tt(.9); addat(fx, t, (np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*2.01*x)*np.exp(-x*4))*np.exp(-x*5.5), g)
def whoosh(t, L=.5, g=.5, lo=300, hi=2600): addat(fx, t-L/2, noise(L, lo, hi)*np.sin(np.pi*np.linspace(0, 1, int(L*SR)))**2, g)
def pop(t, f=700, g=.32): x = tt(.13); addat(fx, t, np.sin(2*np.pi*(f*x+f*.018*(1-np.exp(-x*45))))*np.exp(-x*32), g)
def thud(t, g=.8): x = tt(.4); addat(fx, t, np.sin(2*np.pi*(48*x+4*(1-np.exp(-x*22))))*np.exp(-x*9), g)
def kick(t, g=1.): x = tt(.2); addat(fx, t, np.sin(2*np.pi*(95*x+7*(1-np.exp(-x*50))))*np.exp(-x*20), g); addat(fx, t, noise(.05, 700, 4200)*np.exp(-tt(.05)*70), g*1.3)
def net(t, g=.5): x = tt(.55); addat(fx, t, noise(.55, 2200, 9000)*np.exp(-x*8)*np.minimum(1, x/.02), g)
def crowd(t, L, g, up=.25, lo=350, hi=1900): x = tt(L); addat(fx, t, noise(L, lo, hi)*np.minimum(1, x/up)*np.minimum(1, (L-x)/(L*.6))*(1+.25*np.sin(2*np.pi*5.3*x)), g)
quiet_iv = [(0, kick_t+.55), (S[4], at("Araştırmacılara", 4)), (at("daha", 4), S[5]), (at("Oyuncunun", 5), at("topun", 5))]
for b in range(int(round(TOTAL/B))):
    t = b*B; r, n = ch[(b//4) % 4]
    if any(a-.05 <= t < c-.05 for a, c in quiet_iv): continue
    addat(bed, t, bass(r), .5 if b % 2 == 0 else .3)
    if b % 2 == 0: addat(bed, t, tom(.75)); addat(bed, t+B/2, tom(.65))
    else: addat(bed, t, clap(.55))
    for k in range(2): addat(bed, t+k*B/2, pluck(n[(b+k) % 3]), .17)
hb = .10
while hb < kick_t-.12:   # hızlanan kalp atışı
    thud(hb, .85); thud(hb+.13, .5); hb += .62-.30*hb/kick_t
for t in (.04, .20, .34): addat(fx, t, noise(.08, 180, 1100)*np.exp(-tt(.08)*50), .5)
x = tt(.36); addat(fx, .28, np.sin(2*np.pi*np.cumsum(420*np.exp(-x*7)+40)/SR)*np.exp(-x*4), .45)   # zaman donar
pop(at("Sağ"), 560); pop(at("sol"), 740)
x = tt(1.0); addat(fx, kick_t-1.0, noise(1.0, 400, 5000)*(x/1.)**3, .4)
kick(kick_t, 1.5); whoosh(kick_t+.42, .5, 1.0, 200, 3000)
N0 = at("golü", 1)-.42+.17; net(N0, .7); thud(N0, .8); crowd(N0+.02, 1.9, .55, .12)
whoosh(zone, .4, .5); pop(at("sana", 1), 480); pop(at("bir", 1), 520); thud(at("orta.", 1), 1.2); ding(at("orta.", 1), 880, .28)
g0 = at("Kaleciler,", 2)-.05
for i in range(int((g0-S[2]+.04)/.36)+1): kick(S[2]-.04+i*.36, .6); net(S[2]+.11+i*.36, .28); whoosh(S[2]+.05+i*.36, .22, .35, 700, 4000)
for i in range(16): pop(g0+i*.022, 300+25*i, .14)
for i in range(15): whoosh(at("%94", 2)+.35+i*.045, .16, .22, 700, 4500)
ding(at("%94", 2)+.95, 987.8, .26)
h = at("kalanlar,", 3)+.05; kick(h-.42, .7); thud(h, 1.1); crowd(h, 2.4, .42, .1, 500, 2600)
x = tt(.6); addat(fx, at("topu", 3), np.sin(2*np.pi*np.cumsum(220+520*x/.6)/SR)*np.minimum(1, x/.02)*np.minimum(1, (.6-x)/.05), .16); ding(at("topu", 3)+.6, 1318.5, .26)
for i in range(3): pop(at("neden", 4)+i*.11, 420+90*i, .3)
pop(at("Araştırmacılara", 4), 620)
for d, up in ((0, .1), (1.085, .1)): q = at("gol", 4)+d; kick(q-.42, .7); net(q, .45); crowd(q, .9, .34, up, 250, 900)
thud(at("daha", 4), .9); x = tt(.7); addat(fx, at("daha", 4), np.sin(2*np.pi*np.cumsum(330-120*x/.7)/SR)*np.exp(-x*3.5), .2)
x = tt(.34); addat(fx, S[5]-.16, noise(.34, 700, 6000)*np.sin(np.pi*x/.34), .6); addat(fx, S[5]+.2, np.sin(2*np.pi*np.cumsum(420*np.exp(-tt(.36)*7)+40)/SR)*np.exp(-tt(.36)*4), .35)
pop(at("ilk", 5), 560); thud(at("yere", 5), .8); pop(at("bastığı", 5), 700)
a, b_ = at("topun", 5), at("yeri", 5); 
for i in range(9): pop(a+(b_-a)*i/9, 380+70*i, .2)
ding(b_, 1318.5, .3)
pop(at("başa", 6), 330, .4); R0 = at("Bu", 6)-.03; L = .74; x = tt(L); addat(fx, R0, np.sin(2*np.pi*np.cumsum(300+1500*(x/L)**2+120*np.sin(2*np.pi*17*x))/SR)*.13+noise(L, 700, 6000)[:len(x)]*.30*np.sin(np.pi*x/L), 1.)
pop(at("o", 6), 780, .4)
e = np.abs(np.interp(np.arange(N)/SR, np.arange(len(vo))/sr, vo))/32768; e = np.convolve(e, np.ones(4410)/4410, "same"); duck = 1-.45*np.clip(e/.05, 0, 1)
tn = np.arange(N)/SR; amb = noise(TOTAL+.05, 250, 1300)[:N]*.022*(1+.3*np.sin(2*np.pi*tn*3/TOTAL)); amb *= np.where((tn > .36) & (tn < kick_t), .35, 1)
out = bed/np.abs(bed).max()*.30*duck+fx*.27*(1-.25*(1-duck)/.45)+amb
wavfile.write("bed.wav", SR, (np.clip(out, -1, 1)*32767).astype(np.int16))
