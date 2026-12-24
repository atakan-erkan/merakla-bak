# 021 – Erzurumspor FK 6-0 Antalyaspor (Ziraat Türkiye Kupası 5. eleme turu, 23 Aralık 2026, Kazım Karabekir Stadyumu)
# Kaynaklar:
#  A Spor (23.12.2026) "Erzurumspor FK Antalyaspor'u farklı mağlup etti! Son 16 turuna yükseldi": 11' ve 35' Emirhan Acar,
#    13' Lawrence Agyekum, 73' Ibrahim Diabate (pen.), 75' Ramazan Eroğlu (k.k.), 90+ Miguel Cardoso (pen.);
#    teknik direktörler Serkan Özbalta (Erzurumspor) / Osman Özköylü (Antalyaspor); Erzurumspor Süper Lig'de, Antalyaspor 1. Lig'de.
#  A Spor KupaTV gol videoları (1-0 ... 6-0, 23.12.2026) sıralamayı doğruluyor.
#  Haber Gazetesi (23.12.2026): 5. tur sonuçları, Erzurumspor FK 6-0 Antalyaspor; son 16 kurası 25 Aralık 2026 15.00 (Riva),
#    son 16 maçları tek maç, 12-14 Ocak 2027.
#  Wikipedia "2026–27 Süper Lig" (20.12.2026 itibarıyla): Erzurumspor 16 maç, 16 puan, 13 gol attı, 25 yedi, 14. sırada;
#    beş sezon aradan sonra Süper Lig'e döndü; Antalyaspor 2025-26'da küme düştü.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="Türkiye Kupası · 5. tur", title=("Ligde 13 gol,", "kupada 6"),
         blocks=[dict(type="kit", team="Erzurumspor", num="6", chips=["Erzurumspor", "tek gece", "6 gol"])],
         say="Ligde on-altı maçta on-üç gol atan Erzurumspor, kupada tek gecede altı attı.",
         show="Ligde 16 maçta 13 gol atan Erzurumspor, kupada tek gecede 6 attı.", hl=["6"]),
    dict(kicker="23 Aralık · Kazım Karabekir", title=("Erzurumspor", "6-0 Antalyaspor"),
         blocks=[dict(type="vs", left=dict(team="Erzurumspor", big="6", sub="Süper Lig"), right=dict(team="Antalyaspor", big="0", sub="1. Lig"))],
         say="Rakip, geçen sezon Süper Lig'den düşen Antalyaspor'du. Skor: Altı-sıfır.",
         show="Rakip, geçen sezon Süper Lig'den düşen Antalyaspor'du. Skor: 6-0.", hl=["6-0."]),
    dict(kicker="İlk yarı", title=("35 dakikada", "3-0"),
         blocks=[dict(type="timeline", items=[(11, "E. Acar"), (13, "Agyekum"), (35, "E. Acar")])],
         say="Otuz-beş dakikada fark üç oldu: Emirhan Acar iki kez, Lawrence Agyekum bir kez.",
         show="35 dakikada fark 3 oldu: Emirhan Acar iki kez, Lawrence Agyekum bir kez.", hl=["Emirhan", "Acar"]),
    dict(kicker="İkinci yarı", title=("İki penaltı,", "bir kendi kalesi"),
         blocks=[dict(type="list", items=["73' Diabate · penaltı", "75' kendi kalesine", "90+ Cardoso · penaltı"])],
         say="İkinci yarıda iki penaltı ve bir kendi kalesine gol geldi. Son sözü uzatmada Miguel Cardoso söyledi.",
         show="İkinci yarıda iki penaltı ve bir kendi kalesine gol geldi. Son sözü uzatmada Miguel Cardoso söyledi.",
         hl=["penaltı"]),
    dict(kicker="Süper Lig · devre arası", title=("Ligde", "14. sırada"),
         blocks=[dict(type="cards", items=[("14.", "sıra", WHITE), ("16", "puan", WHITE), ("13", "gol · 16 maç")])],
         say="Beş sezon sonra Süper Lig'e dönen Erzurumspor, ligde on-altı puanla on-dördüncü sırada.",
         show="Beş sezon sonra Süper Lig'e dönen Erzurumspor, ligde 16 puanla 14. sırada.", hl=["14."]),
    dict(kicker="Senin tahminin?", title=("Kupada", "sürpriz mi?"), cta=True,
         blocks=[dict(type="bignum", value="16", label="son 16 · kura 25 Aralık")],
         say="Son on-altı kurası yarın çekiliyor. Sence Erzurumspor kupada sürpriz yapar mı? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Son 16 kurası yarın çekiliyor. Sence Erzurumspor kupada sürpriz yapar mı? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
