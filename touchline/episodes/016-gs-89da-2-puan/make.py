# 016 – Galatasaray 1-1 Alanyaspor (16. hafta, 19 Aralık 2026, RAMS Park): lider 89'da 2 puan bıraktı; Fenerbahçe de 0-0.
# Kaynaklar:
#  Sabah (19.12.2026) "Galatasaray evinde galibiyeti kaçırdı! Alanyaspor 89'da puanı kaptı": 10' Torreira, 89' Ivan Cedric
#    (Hadergjonaj kornerinden); Alanyaspor kalecisi Victor 5', 60', 85' ve 90+3'te kurtardı; GS 39, Alanyaspor 14 puan.
#  Hürriyet (19.12.2026) "Galatasaray 1-1 Alanyaspor maç özeti": 5' Deniz Gül karşı karşıya (Victor), 60' Sara şutu (Victor),
#    85' Sane karşı karşıya (Victor), 90+3' Abdülkerim kafa (Victor); 89' Cedric boş kaleye; GS 17. haftada Gaziantep FK deplasmanında.
#  Haberkenti / Bursa Hakimiyet (18.12.2026): Kasımpaşa 0-0 Fenerbahçe (16. hafta, cuma); FB 28 puan, Kasımpaşa 28.
#  Hürriyet puan durumu (20.12.2026 02:43): GS 39 (16 maç), TS 34 (15), Amed 33 (16), BJK 32 (15), FB 28 (16).
#  Timeturk 16. hafta programı: Trabzonspor-Kocaelispor 21 Aralık pazartesi 20:00; Beşiktaş-Rizespor 20 Aralık 19:00.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="16. hafta · RAMS Park", title=("89. dakika", "2 puan gitti"),
         blocks=[dict(type="bignum", value="89'", label="lider evinde takıldı")],
         say="Seksen-dokuzuncu dakika. Lider Galatasaray evinde iki puanı bıraktı.",
         show="89. dakika. Lider Galatasaray evinde 2 puanı bıraktı.", hl=["2"]),
    dict(kicker="Galatasaray 1-1 Alanyaspor", title=("Erken gol,", "sonra sessizlik"),
         blocks=[dict(type="timeline", items=[(10, "Torreira"), (89, "Cedric")])],
         say="Torreira onuncu dakikada skoru açtı. Ama Galatasaray ikinci golü bir türlü bulamadı.",
         show="Torreira 10. dakikada skoru açtı. Ama Galatasaray ikinci golü bir türlü bulamadı.", hl=["10."]),
    dict(kicker="Alanyaspor kalecisi", title=("Kaleci", "duvar oldu"),
         blocks=[dict(type="list", items=["5' Deniz Gül · karşı karşıya", "60' Sara · şut", "85' Sane · karşı karşıya", "90+3' Abdülkerim · kafa"])],
         say="Çünkü karşısında Viktor vardı. Deniz Gül'ü, Sara'yı, Sane'yi ve uzatmada Abdülkerim'i durdurdu.",
         show="Çünkü karşısında Victor vardı. Deniz Gül'ü, Sara'yı, Sane'yi ve uzatmada Abdülkerim'i durdurdu.", hl=["Victor"]),
    dict(kicker="89' · korner", title=("Son dakikada", "1-1"),
         blocks=[dict(type="vs", left=dict(team="Galatasaray", big="1", sub="Torreira 10'"), right=dict(team="Alanyaspor", big="1", sub="Cedric 89'"))],
         say="Ve seksen-dokuzda bir korner. Sedrik boş kaleye dokundu: Bir-bir.",
         show="Ve 89'da bir korner. Cedric boş kaleye dokundu: 1-1.", hl=["1-1."]),
    dict(kicker="Puan durumu · 20 Aralık", title=("Zirvede", "fark 5"),
         blocks=[dict(type="bars", max=39, items=[("Galatasaray", 39, "Galatasaray"), ("Trabzonspor", 34, "Trabzonspor"), ("Amedspor", 33, "Amedspor"), ("Beşiktaş", 32, "Beşiktaş")])],
         say="Bir gece önce Fenerbahçe de Kasımpaşa'da sıfır-sıfır kaldı. Şimdi gözler Trabzonspor'da: Pazartesi kazanırsa fark ikiye iner.",
         show="Bir gece önce Fenerbahçe de Kasımpaşa'da 0-0 kaldı. Şimdi gözler Trabzonspor'da: Pazartesi kazanırsa fark 2'ye iner.",
         hl=["2'ye"]),
    dict(kicker="Senin tahminin?", title=("Zirve", "sallanıyor mu?"), cta=True,
         blocks=[dict(type="bignum", value="5", label="puan fark · şimdilik")],
         say="Sence Galatasaray'ın farkı eriyor mu? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Sence Galatasaray'ın farkı eriyor mu? Yorumlara yaz, Touchline Vault'u takip et.", hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
