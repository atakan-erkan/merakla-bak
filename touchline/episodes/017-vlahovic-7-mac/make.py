# 017 – Beşiktaş 3-0 Çaykur Rizespor (16. hafta, 20 Aralık 2026, Tüpraş Stadyumu): Vlahović üst üste 7. lig maçında gol; BJK 2. sıraya çıktı.
# Kaynaklar:
#  Sözcü (20.12.2026) "Beşiktaş Rizespor'u farklı geçti": 44' Cerny, 50' Olaitan, 74' Vlahović; BJK ligde 8 maçtır yenilmiyor;
#    35 puanla maç fazlasıyla 2.; Galatasaray ile fark 4; Rizespor 23 puanla 9.
#  Hürriyet (20.12.2026) "Beşiktaş 3-0 Çaykur Rizespor maç özeti": aynı goller/dakikalar; Vlahović'in golünde asist Orkun; BJK 35 puan.
#  Gündem Beşiktaş maç arşivi: 20 Aralık 2026 19:00, Tüpraş Stadyumu, 3-0 (İY 1-0).
#  Haberler.com (20.12.2026): Vlahović 14 lig maçında 15 gol, son 7 maçta 9 gol; 8 maçlık seri 6G 2B.
#  Milliyet Skorer (20.12.2026) "Kariyer rekoru kırdı": üst üste 7. lig maçında gol, kariyerinde ilk kez; 15 gol.
#  Posta (04.12.2026): Vlahović'in önceki kariyer rekoru Fiorentina'da 6 maç üst üste gol.
#  Onedio (21.12.2026) + Saray Medya: Beşiktaş'ta üst üste 7 lig maçında gol serisini en son 1987-88'de Ali Gültiken yapmıştı;
#    seri BJK'nın 8. haftadaki Trabzonspor yenilgisinden sonra başladı.
#  Hürriyet puan durumu (20.12.2026): GS 39 (16 maç), TS 34 (15), Amed 33 (16); BJK 32'den 35'e.
#  Timeturk 16. hafta programı: Trabzonspor-Kocaelispor 21 Aralık pazartesi 20:00.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="16. hafta · Tüpraş Stadyumu", title=("7 maç", "7 maçta gol"),
         blocks=[dict(type="kit", team="Beşiktaş", num="9", chips=["Vlahović", "üst üste 7"])],
         say="Yedi maç, yedi maçta gol. Dusan Vlahoviç durmuyor.",
         show="7 maç, 7 maçta gol. Dusan Vlahović durmuyor.", hl=["7"]),
    dict(kicker="Beşiktaş 3-0 Rizespor", title=("Üç gol,", "üç farklı isim"),
         blocks=[dict(type="timeline", items=[(44, "Cerny"), (50, "Olaitan"), (74, "Vlahović")])],
         say="Beşiktaş, Rizespor'u üç-sıfır geçti. Çerni, Olaitan ve yetmiş-dördüncü dakikada Vlahoviç.",
         show="Beşiktaş, Rizespor'u 3-0 geçti. Cerny, Olaitan ve 74. dakikada Vlahović.", hl=["3-0"]),
    dict(kicker="Vlahović · bu sezon", title=("Rakamlar", "konuşuyor"),
         blocks=[dict(type="cards", items=[("15", "lig golü"), ("14", "maç"), ("9", "gol · son 7 maç", WHITE)])],
         say="On-dört lig maçında on-beş gol. Son yedi maçta tam dokuz gol.",
         show="14 lig maçında 15 gol. Son 7 maçta tam 9 gol.", hl=["9"]),
    dict(kicker="Tarihe not", title=("1987-88'den", "beri ilk"),
         blocks=[dict(type="list", items=["Fiorentina'da rekoru · 6 maç", "Beşiktaş'ta son · Ali Gültiken 1987-88", "Vlahović · 7 maç"])],
         say="Kariyerinde ilk kez yedi maç üst üste attı. Beşiktaş'ta bunu en son Ali Gültiken yapmıştı.",
         show="Kariyerinde ilk kez 7 maç üst üste attı. Beşiktaş'ta bunu en son Ali Gültiken yapmıştı.", hl=["Gültiken"]),
    dict(kicker="Puan durumu · 21 Aralık", title=("Beşiktaş", "ikinci sırada"),
         blocks=[dict(type="bars", max=39, items=[("Galatasaray", 39, "Galatasaray"), ("Beşiktaş", 35, "Beşiktaş"), ("Trabzonspor", 34, "Trabzonspor"), ("Amedspor", 33, "Amedspor")])],
         say="Beşiktaş ligde sekiz maçtır yenilmiyor ve otuz-beş puanla ikinci. Liderle fark dört, ama Trabzonspor'un bir maçı eksik.",
         show="Beşiktaş ligde 8 maçtır yenilmiyor ve 35 puanla ikinci. Liderle fark 4, ama Trabzonspor'un bir maçı eksik.",
         hl=["4,"]),
    dict(kicker="Senin tahminin?", title=("Seri", "8 olur mu?"), cta=True,
         blocks=[dict(type="bignum", value="8?", label="maç üst üste gol")],
         say="Sence Vlahoviç sekizinci maçta da atar mı? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Sence Vlahović 8. maçta da atar mı? Yorumlara yaz, Touchline Vault'u takip et.", hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
