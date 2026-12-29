# 026 – Arda Güler, Globe Soccer Awards'ta iki ödül (Dubai, 28 Aralık 2026)
# Kaynaklar:
#  Euronews TR (29.12.2026) "Arda Güler, Globe Soccer'da Maradona ve sezonun en iyi golü ödüllerini aldı":
#    17. Globe Soccer Ödülleri, Dubai, pazartesi 28 Aralık; Diego Maradona Ödülü + sezonun en iyi golü;
#    gol Elche'ye karşı, Real Madrid 4-1 kazandı, kendi yarı sahasından, kaleci öndeydi; Arda 21 yaşında;
#    Maradona Ödülü'nün önceki sahipleri Bellingham (2024), Lamine Yamal (2025); yılın oyuncusu Mbappé;
#    "Tüm Zamanların En İyisi" Cristiano Ronaldo.
#  Fotomaç (28.12.2026) "Arda Güler'e büyük onur! 2 ödül birden aldı": 17. Globe Soccer; 2025/26 sezonunun
#    en iyi golü + Maradona Ödülü; Elche maçı (LaLiga 28. hafta, Bernabéu) 4-1, kaleci Dituro öndeydi,
#    "65 metreden fazla"; Arda'nın aday olduğu Yılın Yükselen Oyuncusu ödülünü Pau Cubarsí kazandı.
#  Milli Gazete (28.12.2026) kazananlar listesi: en iyi gol (LaLiga 2025-26) ve Maradona Ödülü Arda Güler;
#    Bellingham ve Yamal da Maradona Ödülü almıştı; en iyi erkek futbolcu Mbappé; yükselen oyuncu Cubarsí.
#  Hürriyet Spor manşeti (29.12.2026, Ankara Masası özeti): Arda Güler Globe Soccer Awards 2026'da iki ödül.
#  Not: golün dakikası (88/89) ve mesafesi (65-70 m) kaynaklarda farklı; videoda yalnız "65 metreden fazla".
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

CREAM = (233, 233, 220)
SCENES = [
    dict(kicker="Globe Soccer · Dubai", title=("Yarı sahadan", "iki ödül"),
         blocks=[dict(type="kit", team="Türkiye", num="8", chips=["21 yaş", "2 ödül"])],
         say="Kendi yarı sahasından attığı tek gol, ona Dubai'de iki ödül getirdi.",
         hl=["iki"]),
    dict(kicker="28 Aralık gecesi", title=("Maradona Ödülü", "+ en iyi gol"),
         blocks=[dict(type="list", items=["Diego Maradona Ödülü", "Sezonun en iyi golü", "17. Globe Soccer gecesi"])],
         say="Arda Güler, Globe Soccer gecesinde Maradona Ödülü'nü ve sezonun en iyi golü ödülünü aldı.",
         hl=["Maradona"]),
    dict(kicker="Real Madrid 4-1 Elche", title=("Kaleci öndeydi,", "Arda vurdu"),
         blocks=[dict(type="vs", left=dict(team="Real Madrid", label="REAL MADRID", big="4", sub="LaLiga · 28. hafta"),
                      right=dict(team="Elche", label="ELCHE", big="1", sub="Bernabéu"))],
         say="Gol, Elche'yle oynanan ve dört-bir biten maçtan. Kaleciyi önde gören Arda, altmış-beş metreden fazla uzaktan vurdu.",
         show="Gol, Elche'yle oynanan ve 4-1 biten maçtan. Kaleciyi önde gören Arda, 65 metreden fazla uzaktan vurdu.",
         hl=["65"]),
    dict(kicker="Maradona Ödülü", title=("Bellingham, Yamal", "ve şimdi Arda"),
         blocks=[dict(type="list", items=["2024 · Jude Bellingham", "2025 · Lamine Yamal", "2026 · Arda Güler"])],
         say="Bu ödülü ondan önce Jude Bellingham ve Lamine Yamal kazanmıştı. Şimdi sıra Arda'da.",
         hl=["Arda'da."]),
    dict(kicker="Aynı gece", title=("Mbappé yılın", "oyuncusu"),
         blocks=[dict(type="list", items=["Yılın oyuncusu: Mbappé", "Yükselen oyuncu: Cubarsí", "Arda: 2 ödül"])],
         say="Aynı gece yılın oyuncusu Embape oldu. Arda'nın aday olduğu yükselen oyuncu ödülünü ise Pau Kubarsi aldı.",
         show="Aynı gece yılın oyuncusu Mbappé oldu. Arda'nın aday olduğu yükselen oyuncu ödülünü ise Pau Cubarsí aldı.",
         hl=["Mbappé"]),
    dict(kicker="21 yaşında", title=("Sıradaki durak:", "Altın Top?"), cta=True,
         blocks=[dict(type="logo")],
         say="Arda daha yirmi-bir yaşında. Sence bir gün Altın Top'u kazanır mı? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Arda daha 21 yaşında. Sence bir gün Altın Top'u kazanır mı? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
