# Seslendirme akıcılığı: konuşmaya DOKUNMADAN yalnızca sessizlikleri düzenler.
# - Baştaki/sondaki boşluğu kırpar (sahne geçişlerindeki ~1 sn'lik duraksamanın asıl nedeni buydu).
# - Cümle arasındaki çok uzun duraksamaları (> UZUN) kısaltır; kısa virgül duraksamalarına dokunmaz.
# Kesimler daima sessizliğin ortasından ve yumuşak geçişle yapılır, kelime sonları korunur.
# Kullanım (bölüm klasöründe): python3 ../../sablon/akicilik.py   -> vo/ yedeklenir (vo_orijinal/), vo/ güncellenir
import os, sys, shutil, wave
import numpy as np

ESIK_DB = -45      # bunun altı sessizlik sayılır (düşük tutuldu ki yumuşak kelime sonları kesilmesin)
UZUN = 0.42        # bundan uzun iç duraksamalar...
HEDEF = 0.36       # ...bu süreye indirilir
BAS, SON = 0.03, 0.08

def oku(p):
    with wave.open(p) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    return (x.reshape(-1, ch).mean(1) if ch > 1 else x), sr

def yaz(p, x, sr):
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

def sessizlikler(x, sr):
    hop = int(0.01 * sr); n = len(x) // hop
    db = 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    q = db < ESIK_DB; out, s = [], None
    for i, b in enumerate(list(q) + [False]):
        if b and s is None: s = i
        if not b and s is not None: out.append((s * hop, min(i * hop, len(x)))); s = None
    return out

def duzenle(x, sr):
    sil = sessizlikler(x, sr)
    bas = sil[0][1] if sil and sil[0][0] == 0 else 0
    son = sil[-1][0] if sil and sil[-1][1] >= len(x) - int(0.011 * sr) else len(x)
    bas, son = max(0, bas - int(BAS * sr)), min(len(x), son + int(SON * sr))
    parcalar, cur, fd = [], bas, int(0.015 * sr)
    for a, b in sil:
        if a <= bas or b >= son: continue
        if (b - a) / sr > UZUN:
            yarim = int(HEDEF * sr / 2)
            p1 = x[cur: a + yarim].copy(); p1[-fd:] *= np.linspace(1, 0, fd)
            parcalar.append(p1)
            cur = b - yarim
            x = x.copy(); x[cur: cur + fd] *= np.linspace(0, 1, fd)
    parcalar.append(x[cur: son])
    y = np.concatenate(parcalar)
    k = int(0.005 * sr); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k)
    return y

if __name__ == "__main__":
    if not os.path.isdir("vo_orijinal"): shutil.copytree("vo", "vo_orijinal")
    for f in sorted(os.listdir("vo_orijinal")):
        if not f.endswith(".wav"): continue
        x, sr = oku(os.path.join("vo_orijinal", f)); y = duzenle(x, sr)
        yaz(os.path.join("vo", f), y, sr)
        konusma = lambda z: int((20 * np.log10(np.abs(z) + 1e-9) > ESIK_DB + 10).sum())
        print(f"{f}: {len(x)/sr:.2f} -> {len(y)/sr:.2f} sn  (konuşma örnekleri {konusma(x)} -> {konusma(y)})")
