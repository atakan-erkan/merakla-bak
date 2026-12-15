# 010 – Gaziantep FK 1-3 Beşiktaş (14 Aralık 2026, 15. hafta): Leverkusen'de 0-4'ün ardından Antep'te ikinci yarı patlaması
# Kaynaklar:
#  Fanatik (14.12.2026) "(ÖZET) Beşiktaş ikinci yarı açıldı! Deplasmanda Gaziantep'i devirdi": İY 0-0; 74' ve 78' Oh Hyeon-gyu,
#    Hansen (Gaziantep) geç gol, 90' Vlahović; hakem Mehmet Türkmen; BJK 32, Gaziantep 8 puan.
#  Ajansspor (14.12.2026) "Gaziantep FK - Beşiktaş: 1-3 (Maç sonucu-yazılı özet)": Oh 74', 78'; Hansen 87'; Vlahović 90+3';
#    BJK 32 puanla 3., Gaziantep 8 puanla 17.; Gaziantep üst üste 10. yenilgi, 11 maçtır kazanamıyor.
#  NTV Spor (14.12.2026) "Süper Lig'de görünüm: Zirvede fark 4'e çıktı": GS 38, TS 34, BJK 32; 16. hafta BJK - Çaykur Rizespor
#    20 Aralık Pazar 19:00.
#  Takvim kaydı 006 (Fanatik/beIN, 10.12.2026): Avrupa Ligi'nde Leverkusen 4-0 Beşiktaş (10 Aralık).
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="Süper Lig · 15. hafta", title=("Leverkusen'de 4", "Antep'te 3"),
         blocks=[dict(type="vs", left=dict(team="Gaziantep FK", big="1", sub="Gaziantep FK"), right=dict(team="Beşiktaş", big="3", sub="Beşiktaş"))],
         say="Dört gün önce Leverkusen'de dört gol yiyen Beşiktaş, Gaziantep'te üç gol attı.",
         show="4 gün önce Leverkusen'de 4 gol yiyen Beşiktaş, Gaziantep'te 3 gol attı.", hl=["4", "3"]),
    dict(kicker="Gaziantep FK 1-3 Beşiktaş", title=("4 dakikada", "2 gol"),
         blocks=[dict(type="list", items=["İlk yarı · 0-0", "74' Oh · 0-1", "78' Oh · 0-2"])],
         say="İlk yarı golsüz bitti. Sonra O Hyon-gyu, yetmiş-dört ve yetmiş-sekizinci dakikalarda iki kez ağları sarstı.",
         show="İlk yarı golsüz bitti. Sonra Oh Hyeon-gyu, 74. ve 78. dakikalarda iki kez ağları sarstı.",
         hl=["Hyeon-gyu,", "iki"]),
    dict(kicker="Son dakikalar", title=("Son söz", "Vlahović'in"),
         blocks=[dict(type="list", items=["Hansen · 1-2", "Vlahović · 1-3"])],
         say="Hansen son dakikalarda farkı bire indirdi. Son sözü ise Vlahoviç söyledi.",
         show="Hansen son dakikalarda farkı bire indirdi. Son sözü ise Vlahović söyledi.",
         hl=["Hansen", "Vlahović"]),
    dict(kicker="Gaziantep FK", title=("Kriz", "derinleşiyor"),
         blocks=[dict(type="cards", items=[("10", "üst üste yenilgi"), ("8", "puan"), ("17.", "sıra", WHITE)])],
         say="Gaziantep üst üste onuncu kez kaybetti. Sekiz puanla on-yedinci sırada.",
         show="Gaziantep üst üste 10. kez kaybetti. 8 puanla 17. sırada.",
         hl=["10.", "17."]),
    dict(kicker="Süper Lig · puan durumu", title=("Fark", "sadece iki"),
         blocks=[dict(type="bars", max=38, items=[("Galatasaray", 38, "Galatasaray"), ("Trabzonspor", 34, "Trabzonspor"), ("Beşiktaş", 32, "Beşiktaş")])],
         say="Beşiktaş otuz-iki puanla üçüncü sırada, ikinci Trabzonspor'un sadece iki puan gerisinde.",
         show="Beşiktaş 32 puanla üçüncü sırada, ikinci Trabzonspor'un sadece iki puan gerisinde.",
         hl=["32", "iki"]),
    dict(kicker="Senin yorumun?", title=("İkincilik", "zorlanır mı?"), cta=True,
         blocks=[dict(type="bignum", value="?", label="Pazar: Beşiktaş – Rizespor")],
         say="Pazar akşamı Rizespor geliyor. Sence Beşiktaş ikinciliği zorlar mı? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Pazar akşamı Rizespor geliyor. Sence Beşiktaş ikinciliği zorlar mı? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
