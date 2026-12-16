# 012 – Euro Club Index: 15. hafta sonrası Süper Lig şampiyonluk ihtimalleri (Galatasaray yüzde 85)
# Kaynaklar:
#  Fotomaç (16.12.2026 12:26) "Süper Lig'de şampiyonluk ihtimalleri açıklandı! Derbinin ardından Galatasaray...": Euro Club Index;
#    GS %85,3, TS %8,5, BJK %4,1, FB %2,1; sezon sonu tahmini puan GS 85, TS 74, BJK 73, FB 72; FB 3-1 TS sonrası.
#  Son Dakika (16.12.2026 10:45): Euro Club Index; GS %85,3, TS %8,5, BJK %4,1, FB %2,1; 85/74/73/72 puan (2026-27 sezon sonu).
#  Dokuz Eylül / Cumhuriyet (16.12.2026): 15. hafta sonrası GS %85,4, TS %8,2, BJK %4,2, FB %2,2; 85/74/73/72 puan.
#    (Kaynaklar ondalıkta ayrışıyor; videoda tam sayıya yuvarlandı: 85, 8, 4, 2.)
#  12punto (02.12.2026): 13. hafta sonrası Euro Club Index: GS %80,3, TS %12,5, BJK %3,6, FB %3,5.
#  Politikam (14.12.2026) 15. hafta puan durumu: GS 38, TS 34, BJK 32, Amedspor 30, FB 27. 18 takım → 34 hafta, 19 hafta kaldı.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="Euro Club Index · 15. hafta", title=("Yüzde 85", "Galatasaray"),
         blocks=[dict(type="bignum", value="%85", label="şampiyonluk ihtimali")],
         say="Yüzde seksen-beş. Bir tahmin modeline göre Galatasaray'ın şampiyonluk ihtimali bu.",
         show="Yüzde 85. Bir tahmin modeline göre Galatasaray'ın şampiyonluk ihtimali bu.", hl=["85.", "Galatasaray'ın"]),
    dict(kicker="Euro Club Index", title=("İki haftada", "80'den 85'e"),
         blocks=[dict(type="cards", items=[("%80", "13. hafta sonrası", WHITE), ("%85", "15. hafta sonrası")])],
         say="İki hafta önce bu oran yüzde seksendi. Kadıköy derbisinden sonra yüzde seksen-beşe çıktı.",
         show="İki hafta önce bu oran yüzde 80'di. Kadıköy derbisinden sonra yüzde 85'e çıktı.", hl=["80'di.", "85'e"]),
    dict(kicker="Fenerbahçe 3-1 Trabzonspor", title=("Trabzonspor", "yüzde 8'de"),
         blocks=[dict(type="cards", items=[("%12", "13. hafta sonrası", WHITE), ("%8", "15. hafta sonrası")])],
         say="Derbiyi kaybeden Trabzonspor'un şansı yüzde on-ikiden yüzde sekize indi.",
         show="Derbiyi kaybeden Trabzonspor'un şansı yüzde 12'den yüzde 8'e indi.", hl=["8'e"]),
    dict(kicker="Şampiyonluk ihtimali", title=("Rakiplerin toplamı", "%15 bile değil"),
         blocks=[dict(type="bars", max=100, items=[("Galatasaray", 85, "Galatasaray", "%85"), ("Trabzonspor", 8, "Trabzonspor", "%8"),
                                                    ("Beşiktaş", 4, "Beşiktaş", "%4"), ("Fenerbahçe", 2, "Fenerbahçe", "%2")])],
         say="Beşiktaş yüzde dört, Fenerbahçe yüzde iki. Rakiplerin toplamı yüzde on-beş bile değil.",
         show="Beşiktaş yüzde 4, Fenerbahçe yüzde 2. Rakiplerin toplamı yüzde 15 bile değil.", hl=["4,", "2."]),
    dict(kicker="Tahmini sezon sonu puanı", title=("İkincilik", "2 puanlık yarış"),
         blocks=[dict(type="bars", max=85, items=[("Galatasaray", 85, "Galatasaray"), ("Trabzonspor", 74, "Trabzonspor"),
                                                   ("Beşiktaş", 73, "Beşiktaş"), ("Fenerbahçe", 72, "Fenerbahçe")])],
         say="Modele göre sezonu seksen-beş puanla bitirecek. Arkasında üç takım, iki puanlık bir ikincilik yarışında.",
         show="Modele göre sezonu 85 puanla bitirecek. Arkasında üç takım, iki puanlık bir ikincilik yarışında.", hl=["85", "iki"]),
    dict(kicker="Senin yorumun?", title=("Model", "yanılır mı?"), cta=True,
         blocks=[dict(type="bignum", value="19", label="hafta daha var")],
         say="Ama ligde daha on-dokuz hafta var. Sence bu tahmin tutar mı? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Ama ligde daha 19 hafta var. Sence bu tahmin tutar mı? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["19", "Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
