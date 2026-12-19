# 015 – Amedspor 3-0 Göztepe (16. hafta, 18 Aralık 2026): Gift Orban 16 maçta 16 gol, Amedspor 33 puanla 3.
# Kaynaklar:
#  Sporkolik (18.12.2026) "Amedspor 3-0 Göztepe maç özeti": 16. hafta, hakem Oğuzhan Çakır; 4' Gift Orban, 10' Dia Saba,
#    14' Gift Orban (asist Dia Saba); Amedspor 16 maçta 33 puanla 3.; Göztepe 22 puanla 10.
#  Fanatik (18.12.2026) "Amed fişi ilk yarıda çekti! Orban'dan duble": aynı goller ve dakikalar, devre 3-0, ikinci yarıda gol yok.
#  Haber.com (18.12.2026): Amed SK 3-0 Göztepe, Diyarbakır Atatürk Stadyumu; 4' Orban, 10' Dia Saba, 14' Orban.
#  Tigris Haber (19.12.2026) "Gift Orban 16'da 16 yaparak kral oldu": 16 lig maçında 16 gol, gol krallığında lider; Vlahović 2 gol geride.
#  Mücadele Gazetesi (19.12.2026): Orban 16 gol, Vlahović 14 ile ikinci.
#  Diyarbakır.net (19.12.2026): Dia Saba 7 gol; ikilinin 23 golü Eyüpspor, Gaziantep FK, Samsunspor, Alanyaspor, Konyaspor,
#    Erzurumspor, Gençlerbirliği, Kocaelispor ve Rizespor'un (9 takım) sezon toplam gollerinden fazla.
#  Memurlar.net (14.12.2026) 15. hafta sonu puan durumu: GS 38, TS 34, BJK 32, Amed 30 (hepsi 15 maç).
#  Timeturk: 16. hafta programı (GS 19 Ara, BJK 20 Ara, TS 21 Ara). 007 bölümü: 15. hafta Çorum FK 0-4 Amedspor.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="Süper Lig · gol krallığı", title=("16 maç,", "16 gol"),
         blocks=[dict(type="kit", team="Amedspor", num="16", chips=["16 maç", "16 gol"])],
         say="On-altı maç, on-altı gol. Gift Orban ligde her maça bir gol düşürüyor.",
         show="16 maç, 16 gol. Gift Orban ligde her maça bir gol düşürüyor.", hl=["16"]),
    dict(kicker="Amedspor 3-0 Göztepe", title=("14 dakikada", "üç gol"),
         blocks=[dict(type="cards", items=[("4'", "Orban"), ("10'", "Dia Saba"), ("14'", "Orban · 2. gol", WHITE)])],
         say="Cuma akşamı Diyarbakır'da Amedspor, Göztepe'yi ilk on-dört dakikada bulduğu üç golle geçti. İkisi Orban'dan.",
         show="Cuma akşamı Diyarbakır'da Amedspor, Göztepe'yi ilk 14 dakikada bulduğu 3 golle geçti. İkisi Orban'dan.",
         hl=["Orban'dan."]),
    dict(kicker="Gol krallığı", title=("Orban", "tek başına zirvede"),
         blocks=[dict(type="bars", max=16, items=[("Orban", 16, "Amedspor"), ("Vlahović", 14, "Beşiktaş")])],
         say="Orban, gol krallığında Beşiktaş'ın yıldızı Vlahoviç'in iki gol önünde.",
         show="Orban, gol krallığında Beşiktaş'ın yıldızı Vlahović'in 2 gol önünde.", hl=["2"]),
    dict(kicker="Amedspor'un hücum ikilisi", title=("İki oyuncu,", "23 gol"),
         blocks=[dict(type="cards", items=[("16", "Orban"), ("7", "Dia Saba"), ("23", "toplam", WHITE)])],
         say="Takım arkadaşı Dia Saba'nın da yedi golü var. İkilinin yirmi-üç golü, ligde dokuz takımın sezon boyunca attığı golden fazla.",
         show="Takım arkadaşı Dia Saba'nın da 7 golü var. İkilinin 23 golü, ligde 9 takımın sezon boyunca attığı golden fazla.",
         hl=["23"]),
    dict(kicker="Puan durumu · cuma akşamı", title=("Amedspor", "yine üçüncü"),
         blocks=[dict(type="bars", max=38, items=[("Galatasaray", 38, "Galatasaray"), ("Trabzonspor", 34, "Trabzonspor"), ("Amedspor", 33, "Amedspor"), ("Beşiktaş", 32, "Beşiktaş")])],
         say="Son iki maçta yedi gol atıp hiç yemeyen Amedspor, otuz-üç puanla üçüncü. Rakiplerinin bu hafta henüz maçı var.",
         show="Son 2 maçta 7 gol atıp hiç yemeyen Amedspor, 33 puanla üçüncü. Rakiplerinin bu hafta henüz maçı var.",
         hl=["33"]),
    dict(kicker="Senin tahminin?", title=("Sezon sonunda", "kaç gol?"), cta=True,
         blocks=[dict(type="bignum", value="16", label="gol · 16 maçta")],
         say="Sence Orban sezonu kaç golle bitirir? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Sence Orban sezonu kaç golle bitirir? Yorumlara yaz, Touchline Vault'u takip et.", hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
