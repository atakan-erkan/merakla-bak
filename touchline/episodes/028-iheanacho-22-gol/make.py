# 028 – Iheanacho ilk yarıda 22 gol, Bursaspor 1. Lig lideri (devre arası, 30 Aralık 2026)
# Kaynaklar:
#  Ortadoğu Gazetesi (26.12.2026) "Bursasporlu Iheanacho 22 golle 1. Lig'de tarihe geçti": 2026-27 ilk yarıda
#    22 gol, 19 maçın 17'sinde gol, 3'ü penaltı; Yunus Altun'un 2002-03'te Çaykur Rizespor'la attığı 18 golle
#    tutulan ilk yarı rekorunu 16. haftada Vanspor maçında geçti; lig tek grup olduğu 2001-02'den beri ilk yarı
#    rekoru; Bursaspor ilk yarıda 41 gol; sezon rekoru 29 gol (Marco Paixão 2018-19, Mbaye Diagne 2025-26).
#  Yorumla.net (25.12.2026) aynı bilgiler: 19 maçın hepsinde oynadı, 13. ve 19. haftada gol atamadı, 3 penaltı,
#    41 golün yarısından fazlası, sezon rekoru 29 (Paixão, Diagne).
#  Bursaport / İHA (15.12.2026): 18 maçta 22 gol, Bursaspor 39 gol (18. hafta sonrası).
#  Milli Gazete (20.12.2026): Bursaspor 19 maç 14G 3B 2M, 41-14, 45 puan; 19. haftada Ümraniyespor'u 2-0 yendi
#    (Saranić, Boutrah). Haberci TV (19. hafta): ilk yarının lideri, en yakın takipçi Kayserispor 38 puan (fark 7).
#  Wikipedia "2026-27 TFF 1. Lig" (21.12.2026 itibarıyla tablo): Bursaspor 45, Kayserispor 38, Iğdır 38;
#    Bursaspor 2025-26 TFF 2. Lig'den yükseldi.
#  Takvim (19.04.2026): Bursaspor 2. Lig Kırmızı Grup şampiyonu, 5 yıl sonra 1. Lig'e döndü; önceki sezon
#    (2024-25) 3. Lig'den yükselmişti → "iki sezon önce 3. Lig'deydi".
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

CREAM = (233, 233, 220)
SCENES = [
    dict(kicker="1. Lig · ilk yarı", title=("22 gol", "tek devrede"),
         blocks=[dict(type="kit", team="Bursaspor", num="22", chips=["Iheanacho", "Bursaspor"])],
         say="Yirmi-iki gol. Üstelik sadece bir devrede.",
         show="22 gol. Üstelik sadece bir devrede.", hl=["22"]),
    dict(kicker="Kelechi Iheanacho", title=("19 maçın", "17'sinde gol"),
         blocks=[dict(type="cards", items=[("22", "gol · ilk yarı"), ("17", "maçta gol attı"), ("3", "penaltı golü", CREAM)])],
         say="Bursaspor'un golcüsü Kelechi İheanaço, Birinci Lig'in ilk yarısında yirmi-iki gol attı. On-dokuz maçın on-yedisinde gol buldu.",
         show="Bursaspor'un golcüsü Kelechi Iheanacho, 1. Lig'in ilk yarısında 22 gol attı. 19 maçın 17'sinde gol buldu.",
         hl=["22", "17'sinde"]),
    dict(kicker="İlk yarı rekoru", title=("18'lik rekor", "tarih oldu"),
         blocks=[dict(type="bars", max=22, items=[("Iheanacho · 2026-27", 22, "Bursaspor"), ("Yunus Altun · 2002-03", 18, "Rizespor")])],
         say="Bu, ligin tek grup olduğu iki-bin-bir'den beri bir ilk yarının rekoru. Eski rekor Yunus Altun'un on-sekiz golüydü.",
         show="Bu, ligin tek grup olduğu 2001'den beri bir ilk yarının rekoru. Eski rekor Yunus Altun'un 18 golüydü.",
         hl=["rekoru."]),
    dict(kicker="Bursaspor · ilk yarı", title=("41 golün", "22'si onun"),
         blocks=[dict(type="cards", items=[("41", "takım golü"), ("22", "Iheanacho"), ("19", "diğer herkes", CREAM)])],
         say="Bursaspor ilk yarıda kırk-bir gol attı. Yarısından fazlası tek bir adamın ayağından.",
         show="Bursaspor ilk yarıda 41 gol attı. Yarısından fazlası tek bir adamın ayağından.",
         hl=["fazlası"]),
    dict(kicker="1. Lig · 19. hafta sonu", title=("Zirvede", "7 puan fark"),
         blocks=[dict(type="bars", max=45, items=[("Bursaspor", 45, "Bursaspor"), ("Kayserispor", 38, "Kayserispor")])],
         say="Sonuç: Bursaspor kırk-beş puanla lider, en yakın rakibinin yedi puan önünde. İki sezon önce Üçüncü Lig'deydi.",
         show="Sonuç: Bursaspor 45 puanla lider, en yakın rakibinin 7 puan önünde. İki sezon önce 3. Lig'deydi.",
         hl=["lider,", "3."]),
    dict(kicker="Sezon rekoru", title=("Hedef 29:", "7 gol kaldı"), cta=True,
         blocks=[dict(type="bignum", value="29", label="gol · sezon rekoru")],
         say="Ligde sezon rekoru yirmi-dokuz gol. Sence İheanaço bu rekoru kırar mı? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Ligde sezon rekoru 29 gol. Sence Iheanacho bu rekoru kırar mı? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
