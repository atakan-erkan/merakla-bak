# Touchline Vault – arka plan müziği ve geçiş efektleri (telifsiz, kodla üretilir)
# touchline/muzik/ klasöründe .mp3/.wav parça varsa motor onları kullanır (lisanslı kütüphane müziği);
# yoksa buradaki üretici her bölüm için tohum (seed) değerine göre farklı akorlarla bir spor-haber altlığı üretir.
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
def hz(name, octv): return 440.0 * 2 ** ((NOTE[name] + 12 * (octv + 1) - 69) / 12)

PROGS = [  # (kök, minör mü) – her ölçü bir akor
    [("A", 1), ("F", 0), ("C", 0), ("G", 0)],
    [("D", 1), ("A#", 0), ("F", 0), ("C", 0)],
    [("E", 1), ("C", 0), ("G", 0), ("D", 0)],
    [("B", 1), ("G", 0), ("D", 0), ("A", 0)],
]

def _f(x, kind, fc, order=2):
    fc = np.atleast_1d(fc) / (SR / 2)
    return sosfilt(butter(order, fc if len(fc) > 1 else fc[0], btype=kind, output="sos"), x)

def _env(n, a, d):
    t = np.arange(n) / SR
    e = np.exp(-t / d)
    na = int(a * SR)
    if na > 0: e[:na] *= np.linspace(0, 1, na)
    return e

def _saw(f, n, phase=0.0, harm=12):
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k in range(1, harm + 1):
        if f * k > SR / 2.2: break
        y += np.sin(2 * np.pi * f * k * t + phase * k) / k
    return y * 0.6

def kick(n=int(0.35 * SR)):
    t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.16) + 0.25 * np.random.randn(n) * np.exp(-t / 0.004)

def clap(rng, n=int(0.25 * SR)):
    x = rng.standard_normal(n)
    e = np.zeros(n)
    for off in (0, 0.011, 0.022):
        o = int(off * SR); e[o:] = np.maximum(e[o:], _env(n - o, 0.001, 0.012 if off < 0.02 else 0.09))
    return _f(x * e, "band", [900, 4200]) * 1.6

def hat(rng, dec=0.03, n=int(0.12 * SR)):
    return _f(rng.standard_normal(n), "high", 7000) * _env(n, 0.0005, dec)

def chord_notes(root, minor, octv=3):
    r = NOTE[root]
    ints = (0, 3, 7) if minor else (0, 4, 7)
    out = []
    for i in ints:
        k = r + i; out.append((list(NOTE)[k % 12], octv + k // 12))
    return out

def make_track(duration, seed=1, bpm=124, intro_beats=0):
    rng = np.random.default_rng(seed)
    prog = PROGS[seed % len(PROGS)]
    beat = 60.0 / bpm; bar = 4 * beat
    N = int((duration + 2) * SR)
    drums, bass, pad, arp, side = (np.zeros(N) for _ in range(5))
    K, C = kick(), clap(rng)
    nbeats = int(duration / beat) + 2
    for b in range(nbeats):
        i = int(b * beat * SR)
        if i >= N: break
        full = b >= intro_beats
        if full:
            seg = K[: N - i]; drums[i:i + len(seg)] += seg * 0.9
            # yan zincir (sidechain) zarfı
            m = min(int(0.28 * SR), N - i)
            side[i:i + m] = np.maximum(side[i:i + m], np.exp(-np.arange(m) / SR / 0.09))
        if b % 4 in (1, 3) and full:
            seg = C[: N - i]; drums[i:i + len(seg)] += seg * 0.45
        for s16 in range(4):  # hi-hat 16'lık
            j = i + int(s16 * beat / 4 * SR)
            if j >= N: break
            if s16 == 2: h = hat(rng, 0.05) * 0.32
            elif s16 in (1, 3) and full: h = hat(rng, 0.018) * 0.12
            else: continue
            h = h[: N - j]; drums[j:j + len(h)] += h
    nbars = int(duration / bar) + 2
    for k in range(nbars):
        root, minor = prog[k % 4]
        i0 = int(k * bar * SR)
        if i0 >= N: break
        # pad: üç nota, hafif akort kayması, yavaş giriş
        n = min(int(bar * SR) + int(0.2 * SR), N - i0)
        p = np.zeros(n)
        for nm, o in chord_notes(root, minor, 3):
            for det in (-0.12, 0.12):
                p += _saw(hz(nm, o) * 2 ** (det / 12), n, rng.uniform(0, 6), harm=8)
        p *= np.minimum(1, np.arange(n) / (0.15 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.2 * SR))
        pad[i0:i0 + n] += p * 0.11
        # bas: 8'lik nabız
        for e8 in range(8):
            j = i0 + int(e8 * beat / 2 * SR)
            if j >= N: break
            m = min(int(beat / 2 * SR * 0.9), N - j)
            f0 = hz(root, 1) * (2 if e8 in (3, 7) else 1)
            bass[j:j + m] += _saw(f0, m, harm=6) * _env(m, 0.004, 0.18) * 0.55
        # arpej: 16'lık pluck, akor notaları üst oktav
        notes = chord_notes(root, minor, 4) + [chord_notes(root, minor, 5)[0]]
        pat = [0, 1, 2, 3, 2, 1, 0, 2, 1, 3, 2, 0, 3, 1, 2, 3]
        for s in range(16):
            j = i0 + int(s * beat / 4 * SR)
            if j >= N: break
            m = min(int(0.22 * SR), N - j)
            nm, o = notes[pat[s]]
            t = np.arange(m) / SR
            tone = np.sin(2 * np.pi * hz(nm, o) * t) + 0.3 * np.sin(4 * np.pi * hz(nm, o) * t)
            arp[j:j + m] += tone * _env(m, 0.002, 0.07) * (0.10 if s % 4 == 0 else 0.07)
    pump = 1 - 0.65 * side
    bass = _f(bass, "low", 420) * pump
    pad = _f(pad, "low", 2400) * pump
    d = int(beat * 0.75 * SR)  # noktalı 8'lik yankı
    echo = np.zeros(N); echo[d:] = arp[:-d] * 0.35; echo[2 * d:] += arp[:-2 * d] * 0.15
    arp = _f(arp + echo, "high", 300) * (0.6 + 0.4 * pump)
    mixd = drums + bass + pad + arp
    mixd = mixd[: int(duration * SR)]
    fo = int(1.2 * SR); mixd[-fo:] *= np.linspace(1, 0, fo)
    fi = int(0.05 * SR); mixd[:fi] *= np.linspace(0, 1, fi)
    mixd /= np.max(np.abs(mixd)) + 1e-9
    return np.tanh(mixd * 1.2) * 0.8

def whoosh(dur=0.45, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n); hop = 512
    for s in range(0, n, hop):  # yükselen band geçiren süpürme
        u = s / n; fc = 400 + 5000 * u ** 1.5
        seg = _f(x[s:s + hop * 2], "band", [fc * 0.7, min(fc * 1.4, SR / 2.3)])[:hop]
        out[s:s + len(seg)] = seg
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return out * env / (np.max(np.abs(out * env)) + 1e-9) * 0.5

def impact(seed=0):
    rng = np.random.default_rng(seed)
    n = int(1.2 * SR); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t / 0.06)) / SR) * np.exp(-t / 0.45)
    hit = _f(rng.standard_normal(n), "low", 2500) * np.exp(-t / 0.08)
    y = boom + 0.35 * hit
    return y / np.max(np.abs(y)) * 0.8

def write_wav(path, y):
    import wave
    y16 = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    if y16.ndim == 1: y16 = np.stack([y16, y16], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y16.tobytes())

if __name__ == "__main__":
    import sys
    write_wav(sys.argv[1] if len(sys.argv) > 1 else "muzik_test.wav", make_track(30, int(sys.argv[2]) if len(sys.argv) > 2 else 1))

# ---------------- sakin arka fon (v3) ----------------
# Davul ve bas nabzı yok: yumuşak sinüs/üçgen pad + seyrek, keçe piyano benzeri notalar.
# Konuşmanın altında "hissedilen ama dinlenmeyen" bir doku olsun diye tasarlandı.
CALM_PROGS = [
    [("D", 0), ("A", 0), ("B", 1), ("G", 0)],
    [("C", 0), ("G", 0), ("A", 1), ("F", 0)],
    [("F", 0), ("C", 0), ("D", 1), ("A#", 0)],
    [("G", 0), ("D", 0), ("E", 1), ("C", 0)],
]
def _soft(f, n, t0=0.0):
    t = np.arange(n) / SR + t0
    return np.sin(2 * np.pi * f * t) + 0.18 * np.sin(4 * np.pi * f * t) + 0.05 * np.sin(6 * np.pi * f * t)

def make_calm(duration, seed=1, bpm=84):
    rng = np.random.default_rng(seed)
    prog = CALM_PROGS[seed % len(CALM_PROGS)]
    beat = 60.0 / bpm; span = 4 * beat  # her akor bir ölçü
    N = int((duration + 3) * SR)
    pad, keys, sub = np.zeros(N), np.zeros(N), np.zeros(N)
    for k in range(int(duration / span) + 2):
        root, minor = prog[k % 4]
        i0 = int(k * span * SR)
        if i0 >= N: break
        n = min(int((span + 1.2) * SR), N - i0)
        env = np.minimum(1, np.arange(n) / (0.9 * SR)) * np.minimum(1, (n - np.arange(n)) / (1.2 * SR))
        p = np.zeros(n)
        for nm, o in chord_notes(root, minor, 3):
            for det in (-0.05, 0.05):
                p += _soft(hz(nm, o) * 2 ** (det / 12), n, rng.uniform(0, 1))
        pad[i0:i0 + n] += p * env * 0.12
        s = _soft(hz(root, 2), n) * env * 0.10; sub[i0:i0 + n] += s
        notes = chord_notes(root, minor, 4) + [chord_notes(root, minor, 5)[0]]
        for b in (0, 1.5, 2.5, 3):  # seyrek, sakin melodi vuruşları
            j = i0 + int(b * beat * SR)
            if j >= N: break
            m = min(int(1.6 * SR), N - j)
            nm, o = notes[rng.integers(0, len(notes))]
            keys[j:j + m] += _soft(hz(nm, o), m) * _env(m, 0.012, 0.55) * (0.09 if b == 0 else 0.06)
    lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.18 * np.arange(N) / SR)
    pad = _f(pad * lfo, "low", 1400)
    keys = _f(keys, "low", 3500)
    d = int(beat * 0.75 * SR); echo = np.zeros(N); echo[d:] = keys[:-d] * 0.3
    y = (pad + sub + keys + echo)[: int(duration * SR)]
    fo = int(1.5 * SR); y[-fo:] *= np.linspace(1, 0, fo)
    fi = int(0.6 * SR); y[:fi] *= np.linspace(0, 1, fi)
    return y / (np.max(np.abs(y)) + 1e-9) * 0.7
