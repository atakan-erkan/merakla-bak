# Tek seferde seslendirilmiş metni (full.wav) sahnelere böler ve uzun duraksamaları kısaltır.
# Neden: her sahneyi ayrı seslendirmek tonlamayı her sahnede sıfırlıyor ve araya uzun boşluklar giriyordu.
# Kullanım (bölüm klasöründe):  python3 ../../sablon/ses_hazirla.py vo/full.wav
#   make.py'deki SCENES'in "say" metinlerine bakarak kesim noktalarını cümle sonu sessizliklerinden seçer,
#   vo/s0.wav ... vo/sN.wav yazar. Elle kesim: --cuts 4.4,11.8,22.2 ...
import os, sys, re, wave
import numpy as np

MAX_PAUSE = 0.24   # bundan uzun iç duraksamalar bu süreye iner (sn)
THR_DB = -38

def read(p):
    with wave.open(p) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    return x, sr

def write(p, x, sr):
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

def silences(x, sr, min_d=0.12):
    hop = int(0.01 * sr); n = len(x) // hop
    rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, 1) + 1e-12)
    quiet = 20 * np.log10(rms) < THR_DB
    out, s = [], None
    for i, q in enumerate(list(quiet) + [False]):
        if q and s is None: s = i
        if not q and s is not None:
            if (i - s) * 0.01 >= min_d: out.append((s * 0.01, i * 0.01))
            s = None
    return out

def compress(x, sr, lead=0.0, tail=0.0):
    sil = silences(x, sr); keep, cur = [], 0
    fade = int(0.008 * sr)
    for a, b in sil:
        ia, ib = int(a * sr), int(b * sr)
        if ia == 0:  # baştaki sessizlik
            cur = max(0, ib - int(lead * sr)); continue
        if ib >= len(x) - int(0.02 * sr):  # sondaki sessizlik
            keep.append(x[cur: ia + int(tail * sr)]); cur = len(x); break
        if b - a > MAX_PAUSE:
            h = int(MAX_PAUSE * sr / 2)
            seg = x[cur: ia + h].copy(); seg[-fade:] *= np.linspace(1, 0, fade); keep.append(seg)
            cur = ib - h; nxt = x[cur: cur + fade].copy()
            x = x.copy(); x[cur: cur + fade] = nxt * np.linspace(0, 1, fade)
    if cur < len(x): keep.append(x[cur:])
    return np.concatenate(keep)

def auto_cuts(x, sr, says):
    sil = [(a, b) for a, b in silences(x, sr, 0.25)]
    L = [len(s) for s in says]; tot = sum(L); dur = len(x) / sr
    cuts, acc, used = [], 0, set()
    for l in L[:-1]:
        acc += l; want = dur * acc / tot
        best = min((k for k in range(len(sil)) if k not in used and (not cuts or (sil[k][0] + sil[k][1]) / 2 > cuts[-1])),
                   key=lambda k: abs((sil[k][0] + sil[k][1]) / 2 - want) - 0.15 * (sil[k][1] - sil[k][0]))
        used.add(best); cuts.append((sil[best][0] + sil[best][1]) / 2)
    return cuts

if __name__ == "__main__":
    full = sys.argv[1]
    x, sr = read(full)
    if "--cuts" in sys.argv:
        cuts = [float(v) for v in sys.argv[sys.argv.index("--cuts") + 1].split(",")]
    else:
        src = open("make.py", encoding="utf-8").read()
        says = re.findall(r'say="([^"]+)"', src)
        cuts = auto_cuts(x, sr, says)
    edges = [0.0] + cuts + [len(x) / sr]
    out = os.path.dirname(full)
    for i in range(len(edges) - 1):
        seg = x[int(edges[i] * sr): int(edges[i + 1] * sr)]
        seg = compress(seg, sr, lead=0.02, tail=0.06)
        write(os.path.join(out, f"s{i}.wav"), seg, sr)
        print(f"s{i}: {edges[i]:.2f}-{edges[i+1]:.2f} -> {len(seg)/sr:.2f} sn")
