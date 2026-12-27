# 024 – Beşiktaş'ın 40 golünün 20'si son yarım saatte (Süper Lig devre arası, 27 Aralık 2026)
# Kaynaklar:
#  beIN SPORTS (25.12.2026) "Beşiktaş sezonun ilk bölümünde bu alanda zirvede": 16 maçta 40 gol, ligin en golcü
#    takımı (FB 39, GS 38, Amed 38); 35 puan, 2. sıra, lider GS'nin 4 puan gerisi; 18 gol yedi, 5 maç gol yemedi;
#    12 farklı golcü, Vlahović 15 (2 pen.), Oh Hyeon-gyu 5, Cerny 4; dakika dağılımı: 1-15: 2, 16-30: 7, 31-45: 7,
#    45+: 0, 46-60: 4, 61-75: 7, 76-90: 9, 90+: 4; 40 golün 20'si son 30 dakikada.
#  Fanatik (25.12.2026) "Süper Lig'in en golcü takımı Beşiktaş": aynı sayılar (40 gol, dağılım, 20 gol son yarım
#    saatte, 12 farklı golcü, Vlahović 15, FB 39, GS 38, Amed 38, Orban 16).
#  Fanatik (24.12.2026) Galatasaray devre arası raporu: GS 39 puanla lider.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

CREAM = (233, 233, 220)
SCENES = [
    dict(kicker="Süper Lig · ilk yarı", title=("40 golün 20'si", "son yarım saatte"),
         blocks=[dict(type="kit", team="Beşiktaş", num="40", chips=["40 gol", "en golcü", "35 puan"])],
         say="Kırk golün yirmisi son yarım saatte. Beşiktaş'ın gol saati maçın sonu.",
         show="40 golün 20'si son yarım saatte. Beşiktaş'ın gol saati maçın sonu.", hl=["20'si"]),
    dict(kicker="Atılan gol · 16 hafta", title=("Ligin en golcü", "takımı"),
         blocks=[dict(type="bars", max=42, items=[("Beşiktaş", 40), ("Fenerbahçe", 39, "Fenerbahçe"),
                                                   ("Galatasaray", 38, "Galatasaray"), ("Amedspor", 38, "Amedspor")])],
         say="On-altı maçta kırk golle Süper Lig'in en golcü takımı Beşiktaş. Fenerbahçe otuz-dokuzda, Galatasaray ve Amedspor otuz-sekizde.",
         show="16 maçta 40 golle Süper Lig'in en golcü takımı Beşiktaş. Fenerbahçe 39'da, Galatasaray ve Amedspor 38'de.",
         hl=["40"]),
    dict(kicker="Gollerin dakikası", title=("Son yarım saat:", "tam 20 gol"),
         blocks=[dict(type="bars", max=22, items=[("1-30. dakika", 9), ("31-60. dakika", 11), ("61-90+ dakika", 20)])],
         say="İlk yarım saatte dokuz gol, ortadaki yarım saatte on-bir. Son yarım saatte, uzatmalar dahil, tam yirmi.",
         show="İlk yarım saatte 9 gol, ortadaki yarım saatte 11. Son yarım saatte, uzatmalar dahil, tam 20.",
         hl=["20."]),
    dict(kicker="En verimli dilim", title=("Geç başlıyor,", "geç bitiriyor"),
         blocks=[dict(type="cards", items=[("2", "ilk 15 dakika", CREAM), ("9", "76-90. dakika"), ("4", "uzatma golü")])],
         say="İlk on-beş dakikada sadece iki gol var. Yetmiş-altı ile doksan arasında dokuz, uzatmalarda dört.",
         show="İlk 15 dakikada sadece 2 gol var. 76 ile 90 arasında 9, uzatmalarda 4.",
         hl=["4."]),
    dict(kicker="Golcüler", title=("12 farklı golcü,", "başta Vlahović"),
         blocks=[dict(type="cards", items=[("15", "Vlahović"), ("5", "Oh Hyeon-gyu"), ("12", "farklı golcü", CREAM)])],
         say="Gollerin on-beşi Vlahoviç'ten. Toplam on-iki farklı oyuncu gol attı.",
         show="Gollerin 15'i Vlahović'ten. Toplam 12 farklı oyuncu gol attı.", hl=["15'i"]),
    dict(kicker="Zirve yarışı", title=("Lidere", "4 puan"), cta=True,
         blocks=[dict(type="vs", left=dict(team="Beşiktaş", big="35", sub="puan"), right=dict(team="Galatasaray", big="39", sub="puan"))],
         say="Beşiktaş, lider Galatasaray'ın dört puan gerisinde. Sence bu son dakika gücü şampiyonluk getirir mi? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Beşiktaş, lider Galatasaray'ın 4 puan gerisinde. Sence bu son dakika gücü şampiyonluk getirir mi? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
