# 029 – Turkcell Süper Kupa 4-9 Ocak 2027: 4 takım, 3 maç, 6 gün (1 Ocak 2027)
# Kaynaklar:
#  beIN SPORTS (07.12.2026) "Turkcell Süper Kupa'da maç tarihleri ve statları belli oldu": yarı final 1
#    Galatasaray-TÜMOSAN Konyaspor 4 Ocak 2027 Pazartesi 20.30 Yeni Adana Stadı; yarı final 2 Trabzonspor-Fenerbahçe
#    5 Ocak 2027 Salı 20.30 İzmir (ISONEM Park Gürsel Aksel); final 9 Ocak 2027 Cumartesi 20.30 Antalya Stadı.
#  Milliyet (29.12.2026): TS geçen sezon Ziraat Türkiye Kupası şampiyonu, FB Süper Lig ikincisi; tek maç, eşitlikte
#    uzatma ve penaltılar. Milliyet (27.12.2026): Galatasaray geçen sezonun Süper Lig şampiyonu; maç ATV'de.
#  beIN SPORTS (22.05.2026) + Wikipedia "2026 Turkish Cup final": kupa finali 22 Mayıs 2026 Antalya,
#    Trabzonspor 2-1 Konyaspor → Konyaspor kupa finalisti olarak Süper Kupa'da.
#  Fanatik: Konyaspor 2-0 Galatasaray, 21 Şubat 2026, 2025-26 Süper Lig 23. hafta (75' Adil Demirbağ, 81' Kramer).
#  Takvim kaydı 009 (Fanatik/beIN 13.12.2026): Fenerbahçe 3-1 Trabzonspor, 15. hafta, Kadıköy.
#  NTV (10.01.2026): Süper Kupa finali Galatasaray 0-2 Fenerbahçe (28' Guendouzi, 48' Oosterwolde),
#    Atatürk Olimpiyat Stadı; FB'nin 4. Süper Kupası.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

CREAM = (233, 233, 220)
SCENES = [
    dict(kicker="Turkcell Süper Kupa", title=("Lig tatilde,", "kupa başlıyor"),
         blocks=[dict(type="cards", items=[("4", "takım"), ("3", "maç"), ("6", "gün", CREAM)])],
         say="Dört takım, üç maç, altı gün. Lig tatilde ama kupa başlıyor.",
         show="4 takım, 3 maç, 6 gün. Lig tatilde ama kupa başlıyor.", hl=["4", "kupa"]),
    dict(kicker="Kim, neden orada?", title=("Neden", "bu dördü?"),
         blocks=[dict(type="list", items=["Galatasaray · lig şampiyonu", "Fenerbahçe · lig ikincisi",
                                          "Trabzonspor · kupa şampiyonu", "Konyaspor · kupa finalisti"])],
         say="Galatasaray geçen sezonun şampiyonu, Fenerbahçe ikincisi. Trabzonspor kupayı kazandı, finalde yendiği Konyaspor da burada.",
         hl=["şampiyonu,", "kupayı"]),
    dict(kicker="4 Ocak · Adana", title=("Galatasaray'ın", "Konya sınavı"),
         blocks=[dict(type="vs", left=dict(team="Galatasaray", sub="lig şampiyonu"), right=dict(team="Konyaspor", sub="kupa finalisti"))],
         say="Pazartesi Adana'da Galatasaray, Konyaspor'la oynuyor. Konyaspor geçen şubat Galatasaray'ı iki-sıfır yenmişti.",
         show="Pazartesi Adana'da Galatasaray, Konyaspor'la oynuyor. Konyaspor geçen şubat Galatasaray'ı 2-0 yenmişti.",
         hl=["2-0"]),
    dict(kicker="5 Ocak · İzmir", title=("Kadıköy'ün", "rövanşı mı?"),
         blocks=[dict(type="vs", left=dict(team="Fenerbahçe", big="3", sub="13 Aralık"), right=dict(team="Trabzonspor", big="1", sub="Kadıköy"))],
         say="Salı İzmir'de Trabzonspor ile Fenerbahçe karşılaşıyor. Fenerbahçe on-üç Aralık'ta Kadıköy'de Trabzonspor'u üç-bir yenmişti.",
         show="Salı İzmir'de Trabzonspor ile Fenerbahçe karşılaşıyor. Fenerbahçe 13 Aralık'ta Kadıköy'de Trabzonspor'u 3-1 yenmişti.",
         hl=["3-1"]),
    dict(kicker="9 Ocak · Antalya", title=("Kupa şu an", "Fenerbahçe'de"),
         blocks=[dict(type="kit", team="Fenerbahçe", num="4", chips=["Son şampiyon", "GS 0-2 FB"])],
         say="Final cumartesi Antalya'da. Kupa şu an Fenerbahçe'de: geçen ocak finalde Galatasaray'ı iki-sıfır yenmişti.",
         show="Final cumartesi Antalya'da. Kupa şu an Fenerbahçe'de: geçen ocak finalde Galatasaray'ı 2-0 yenmişti.",
         hl=["Antalya'da.", "2-0"]),
    dict(kicker="Senin tahminin", title=("Kupayı kim", "kaldırır?"), cta=True,
         blocks=[dict(type="logo")],
         say="Sence kupayı kim kaldırır? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
