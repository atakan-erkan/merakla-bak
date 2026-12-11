# 006 – Beşiktaş: ligde Samsunspor'a 6 gol attı, Avrupa Ligi'nde Leverkusen'de 4-0 yenildi (10 Aralık 2026)
# Kaynaklar:
#  Akşam maç raporu (10.12.2026): Bayer Leverkusen 4-0 Beşiktaş, BayArena, İY 1-0; 18' Moreira, 55' Kofane,
#    86' ve 90+1' Quansah; 29' Orkun Kökçü'nün şutunu Flekken çeldi, 39' Oh'un şutu engellendi, 60' Kökçü'nün şutu
#    kornere çelindi; Beşiktaş 10 puanda kaldı, Leverkusen 15; TD Vincenzo Italiano; hakem Urs Schnyder
#  AA (11.12.2026) "UEFA Avrupa Ligi'nin 6. haftası 9 maçla sona erdi": BJK 10 puanla 11. sırada
#  Politikam (10.12.2026): BJK 10 puan, 11. sıra, ilk 8 dışında; lig aşamasının son iki haftası kaldı
#  Habertürk ön izleme (10.12.2026): maç öncesi BJK 10 puanla 7. sıradaydı
#  Haberkenti (11.12.2026): Leverkusen 4-0 Beşiktaş, golcüler aynı
#  Milli Gazete (07.12.2026): 14. hafta sonu GS 35, TS 34, BJK 29 (3.), Amed 27; Beşiktaş 6-2 Samsunspor
#  Fotomaç (10.12.2026): 15. hafta, 14 Aralık Pazartesi 20.00 Gaziantep FK - Beşiktaş
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="Beşiktaş · bir hafta, iki yüz", title=("6 attı,", "4 yedi"),
         blocks=[dict(type="vs", left=dict(team="Leverkusen", big="4", sub="Leverkusen"), right=dict(team="Beşiktaş", big="0", sub="Beşiktaş"))],
         say="Ligde altı gol attı. Almanya'da dört gol yedi. Beşiktaş'a ne oldu?",
         show="Ligde 6 gol attı. Almanya'da 4 gol yedi. Beşiktaş'a ne oldu?", hl=["4"]),
    dict(kicker="Avrupa Ligi · Leverkusen 4-0 BJK", title=("BayArena'da", "dört gol"),
         blocks=[dict(type="timeline", items=[(18, "Moreira"), (55, "Kofane"), (86, "Quansah"), (90, "Quansah", "90+1'")])],
         say="Leverkuzen'de ilk gol on-sekizinci dakikada Moreyra'dan geldi. Kofane farkı ikiye çıkardı, Kuanza son dakikalarda iki kez daha vurdu.",
         show="Leverkusen'de ilk gol 18. dakikada Moreira'dan geldi. Kofane farkı ikiye çıkardı, Quansah son dakikalarda 2 kez daha vurdu.",
         hl=["Quansah"]),
    dict(kicker="Beşiktaş'ın fırsatları", title=("Kökçü denedi,", "Flekken geçit vermedi"),
         blocks=[dict(type="list", items=["29' Kökçü · Flekken çeldi", "39' Oh · şut engellendi", "60' Kökçü · kornere çelindi"])],
         say="Beşiktaş'ın en iyi anları Orkun Kökçü'nün ayağındaydı ama kaleci Flekken geçit vermedi. İlk yarı bir-sıfır bitti.",
         show="Beşiktaş'ın en iyi anları Orkun Kökçü'nün ayağındaydı ama kaleci Flekken geçit vermedi. İlk yarı 1-0 bitti.",
         hl=["Flekken"]),
    dict(kicker="Avrupa Ligi · puan durumu", title=("7. sıradan", "11. sıraya"),
         blocks=[dict(type="cards", items=[("10", "puan · 6 maç"), ("11.", "sıra · ilk 8 dışı"), ("2", "maç kaldı", WHITE)])],
         say="Bu yenilgiyle Beşiktaş altı maçta on puanda kaldı ve yedinci sıradan on-birinci sıraya düştü. İlk sekiz için iki maç kaldı.",
         show="Bu yenilgiyle Beşiktaş 6 maçta 10 puanda kaldı ve 7. sıradan 11. sıraya düştü. İlk 8 için 2 maç kaldı.",
         hl=["11."]),
    dict(kicker="Süper Lig · 14 hafta", title=("Ligde", "3. sırada"),
         blocks=[dict(type="bars", max=35, items=[("Galatasaray", 35, "Galatasaray"), ("Trabzonspor", 34, "Trabzonspor"), ("Beşiktaş", 29, "Beşiktaş"), ("Amedspor", 27, "Amedspor")])],
         say="Ligde ise tablo farklı: Beşiktaş yirmi-dokuz puanla üçüncü. Pazartesi akşamı ise Gaziantep deplasmanı var.",
         show="Ligde ise tablo farklı: Beşiktaş 29 puanla üçüncü. Pazartesi akşamı ise Gaziantep deplasmanı var.",
         hl=["29"]),
    dict(kicker="Senin tahminin?", title=("Hangi Beşiktaş", "sahada olur?"), cta=True,
         blocks=[dict(type="bignum", value="?", label="Gaziantep FK - Beşiktaş")],
         say="Sence Gaziantep'te hangi Beşiktaş sahada olur: altı gol atan mı, dört gol yiyen mi? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Sence Gaziantep'te hangi Beşiktaş sahada olur: 6 gol atan mı, 4 gol yiyen mi? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
