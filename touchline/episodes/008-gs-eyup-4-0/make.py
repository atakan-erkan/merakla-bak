# 008 – Galatasaray Eyüpspor deplasmanında 4-0; 17 dakikada 3 gol, 38 puanla lider, 12 resmi maçtır yenilmiyor (12 Aralık 2026)
# Kaynaklar:
#  Anadolu Ajansı (12-13.12.2026) "Galatasaray konuk olduğu Eyüpspor'u 4-0 yendi": 15. hafta, hakem Fatih Tokail;
#    17' Batrakov (Barış Alper'in pası, Anıl Yaşar'a çarptı), 32' Eren Elmalı kafa (Batrakov'un pası), 34' Gabriel Sara,
#    83' Renato Nhaga kafa (Sara'nın serbest vuruşu); 78' Deniz Gül golü VAR ile ofsayttan iptal; İY 0-3;
#    GS 35'ten 38 puana, TS'nin 1 puan önünde başladı (TS 34); GS resmi maçlarda 12, ligde 9 maçtır yenilmiyor;
#    Eyüpspor 4 puanla son sırada, ligde 12 maçtır kazanamıyor (11M 1B); TS 13 Aralık'ta Kadıköy'de FB ile oynuyor.
#  Hürriyet Sporarena (12.12.2026) "Eyüpspor 0-4 Galatasaray": aynı golcüler ve dakikalar, VAR iptali, GS 38 puanla lider,
#    Eyüpspor 4 puanla son sırada; GS'nin gelecek haftaki rakibi Alanyaspor.
#  NTV Spor (11.12.2026) fikstür: Fenerbahçe-Trabzonspor 13 Aralık 19.00.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="Süper Lig · 15. hafta", title=("17 dakikada", "3 gol"),
         blocks=[dict(type="vs", left=dict(team="Eyüpspor", big="0", sub="Eyüpspor"), right=dict(team="Galatasaray", big="4", sub="Galatasaray"))],
         say="On-yedi dakikada üç gol. Galatasaray, Eyüp'te maçı ilk yarıda bitirdi.",
         show="17 dakikada 3 gol. Galatasaray, Eyüp'te maçı ilk yarıda bitirdi.", hl=["3"]),
    dict(kicker="Eyüpspor 0-4 Galatasaray", title=("İlk yarı", "3-0"),
         blocks=[dict(type="timeline", items=[(17, "Batrakov"), (32, "Eren Elmalı"), (34, "Sara"), (83, "Nhaga")])],
         say="Batrakov on-yedide açtı, Eren Elmalı kafayla ikinciyi attı, iki dakika sonra Sara üçüncüyü getirdi. Nhaga da seksen-üçte kafayla dördüncüyü yaptı.",
         show="Batrakov 17'de açtı, Eren Elmalı kafayla ikinciyi attı, 2 dakika sonra Sara üçüncüyü getirdi. Nhaga da 83'te kafayla dördüncüyü yaptı.",
         hl=["Batrakov", "Nhaga"]),
    dict(kicker="Geceye damga", title=("Batrakov", "her yerde"),
         blocks=[dict(type="cards", items=[("1", "gol"), ("1", "asist"), ("7", "sezon golü", WHITE)])],
         say="Batrakov bir gol attı, Eren'in golünde de pası verdi. Bu onun sezondaki yedinci golüydü.",
         show="Batrakov 1 gol attı, Eren'in golünde de pası verdi. Bu onun sezondaki 7. golüydü.",
         hl=["7."]),
    dict(kicker="VAR devrede", title=("Beşinci gol", "iptal"),
         blocks=[dict(type="list", items=["78' Deniz Gül · gol", "VAR incelemesi", "Ofsayt · iptal"])],
         say="Deniz Gül de yetmiş-sekizde ağları sarstı ama VAR incelemesinden sonra gol ofsayttan iptal edildi.",
         show="Deniz Gül de 78'de ağları sarstı ama VAR incelemesinden sonra gol ofsayttan iptal edildi.",
         hl=["iptal"]),
    dict(kicker="Süper Lig · puan durumu", title=("Fark", "dört puan"),
         blocks=[dict(type="bars", max=38, items=[("Galatasaray", 38, "Galatasaray"), ("Trabzonspor", 34, "Trabzonspor")])],
         say="Galatasaray otuz-sekiz puanla lider ve resmi maçlarda on-iki maçtır yenilmiyor. Trabzonspor otuz-dört puanla bu akşam Kadıköy'de.",
         show="Galatasaray 38 puanla lider ve resmi maçlarda 12 maçtır yenilmiyor. Trabzonspor 34 puanla bu akşam Kadıköy'de.",
         hl=["38", "34"]),
    dict(kicker="Senin tahminin?", title=("Fark açılır", "mı?"), cta=True,
         blocks=[dict(type="bignum", value="?", label="Kadıköy derbisi farkı nasıl değiştirir?")],
         say="Sence Kadıköy derbisinden sonra fark kaç olur? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Sence Kadıköy derbisinden sonra fark kaç olur? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
