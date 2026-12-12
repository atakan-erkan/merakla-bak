# 007 – Amedspor Çorum'da 4-0 kazandı, şimdilik 3. sırada; Gift Orban 14 golle gol krallığında zirvede (11 Aralık 2026)
# Kaynaklar:
#  Fanatik (11.12.2026) "Çorum FK - Amedspor maç sonucu 0-4": Çorum Şehir, hakem Ali Yılmaz; 18' Çağlar Söyüncü (k.k.),
#    39' ve 51' Gift Orban, 63' Samuel Ballet; İY 0-2; 45' Jesus Ramirez (Çorum) kırmızı kart; Amedspor 15 maçta 9G 3B 3M,
#    30 puan, 3. sıra, averaj +16; Çorum 16 puanla 11., üst üste 5. yenilgi; Amedspor TD Besnik Hasi
#  Haberler.com canlı anlatım (11.12.2026): aynı gol dakikaları ve golcüler, 15. hafta, 20:00
#  24 Saat Gazetesi (11.12.2026) puan durumu: GS 35 (14), TS 34 (14), Amedspor 30 (15), BJK 29 (14)
#  24 Saat Gazetesi (11.12.2026) + Kalenin Sesi (12.12.2026): Orban 14 gol (12'den 14'e), Vlahović 13 gol
#  Gazete Pazar / BHA (12.12.2026): 15. hafta programı, Eyüpspor-GS 12 Ara, FB-TS 13 Ara, Gaziantep-BJK 14 Ara
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="Süper Lig · 15. hafta", title=("Çorum'da 4 gol,", "Amedspor 3."),
         blocks=[dict(type="vs", left=dict(team="Çorum FK", big="0", sub="Çorum FK"), right=dict(team="Amedspor", big="4", sub="Amedspor"))],
         say="Deplasmanda dört gol, ligde üçüncü sıra. Amedspor'un yükselişi sürüyor.",
         show="Deplasmanda 4 gol, ligde 3. sıra. Amedspor'un yükselişi sürüyor.", hl=["3."]),
    dict(kicker="Çorum FK 0-4 Amedspor", title=("Çorum'da", "gol yağmuru"),
         blocks=[dict(type="timeline", items=[(18, "Söyüncü (k.k.)"), (39, "Orban"), (51, "Orban"), (63, "Ballet")])],
         say="Cuma akşamı Çorum'da ilk gol on-sekizinci dakikada kendi kalesine geldi. Sonra Orban iki kez, Bale bir kez vurdu.",
         show="Cuma akşamı Çorum'da ilk gol 18. dakikada kendi kalesine geldi. Sonra Orban 2 kez, Ballet 1 kez vurdu.",
         hl=["Orban"]),
    dict(kicker="Gol krallığı", title=("Orban", "zirvede"),
         blocks=[dict(type="bars", max=14, items=[("Gift Orban", 14, "Amedspor"), ("Vlahović", 13, "Beşiktaş")])],
         say="İki golle Gift Orban on-dört gole ulaştı ve gol krallığında Vlahoviç'i geçerek zirveye çıktı.",
         show="İki golle Gift Orban 14 gole ulaştı ve gol krallığında Vlahović'i geçerek zirveye çıktı.",
         hl=["14"]),
    dict(kicker="Ev sahibi için kötü gece", title=("Çorum", "10 kişi kaldı"),
         blocks=[dict(type="list", items=["45' Ramirez · kırmızı kart", "Üst üste 5. yenilgi", "16 puanla 11. sıra"])],
         say="Ev sahibi Çorum ilk yarının sonunda kırmızı kartla on kişi kaldı. Bu, üst üste beşinci yenilgileri oldu.",
         show="Ev sahibi Çorum ilk yarının sonunda kırmızı kartla 10 kişi kaldı. Bu, üst üste 5. yenilgileri oldu.",
         hl=["5."]),
    dict(kicker="Süper Lig · puan durumu", title=("Şimdilik", "üçüncü sırada"),
         blocks=[dict(type="bars", max=35, items=[("Galatasaray", 35, "Galatasaray"), ("Trabzonspor", 34, "Trabzonspor"), ("Amedspor", 30, "Amedspor"), ("Beşiktaş", 29, "Beşiktaş")])],
         say="Amedspor on-beş maçta otuz puanla şimdilik üçüncü. Galatasaray ve Trabzonspor bu hafta sonu, Beşiktaş pazartesi oynayacak.",
         show="Amedspor 15 maçta 30 puanla şimdilik üçüncü. Galatasaray ve Trabzonspor bu hafta sonu, Beşiktaş pazartesi oynayacak.",
         hl=["30"]),
    dict(kicker="Senin tahminin?", title=("Bu tempo", "sürer mi?"), cta=True,
         blocks=[dict(type="bignum", value="?", label="Amedspor ilk 4'te biter mi?")],
         say="Sence Amedspor sezonu ilk dörtte bitirebilir mi? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Sence Amedspor sezonu ilk 4'te bitirebilir mi? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
