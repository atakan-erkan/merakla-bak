# 020 – Fenerbahçe 6-1 Erzincanspor (Ziraat Türkiye Kupası 5. eleme turu, 22 Aralık 2026, Chobani Stadyumu): Nene 48 dakikada hat-trick.
# Kaynaklar:
#  Hürriyet Sporarena (22.12.2026) "Fenerbahçe 6-1 Erzincanspor": 5' Nene (kafa, asist İrfan Can), 25' Atabey Çiçek, 31' Nene,
#    40' Kerem Aktürkoğlu, 48' Nene, 58' İrfan Can Kahveci, 69' Lukaku; son 16 kurası 25 Aralık, son 16 maçları 12-14 Ocak 2027.
#  Haber7 (22.12.2026): Nene (23 yaşında) 5', 31', 48' hat-trick; stat Chobani; hakem Alpaslan Şen; FB son 16'da.
#  A Spor (22.12.2026): goller ve dakikalar aynı; Nene'nin ilk golü İrfan Can'ın ortasından kafa.
#  dokuz8HABER (23.12.2026): ilk gün 5 maç, devre 3-1; son 16 kurası 25 Aralık 2026 saat 15.00.
#  NTV "Günün spor sayfaları" (21.12.2026, Milliyet): Fenerbahçe ilk yarıyı 28 puanla tamamladı, son 5 sezonun en düşük puanı.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="Türkiye Kupası · 5. tur", title=("48 dakikada", "hat-trick"),
         blocks=[dict(type="kit", team="Fenerbahçe", num="", chips=["Nene", "3 gol", "48 dk"])],
         say="Kırk-sekiz dakika, üç gol. Dorgeles Nene, kupada şov yaptı.",
         show="48 dakika, 3 gol. Dorgeles Nene, kupada şov yaptı.", hl=["48"]),
    dict(kicker="Fenerbahçe · Nene'nin golleri", title=("5, 31", "ve 48"),
         blocks=[dict(type="timeline", items=[(5, "Nene"), (31, "Nene"), (48, "Nene")])],
         say="Beşinci dakikada kafayla, otuz-birde ve kırk-sekizde yine o: Yirmi-üç yaşındaki Nene'den hat-trick.",
         show="5. dakikada kafayla, 31'de ve 48'de yine o: 23 yaşındaki Nene'den hat-trick.", hl=["hat-trick."]),
    dict(kicker="Fenerbahçe - Erzincanspor", title=("Erzincan", "direndi"),
         blocks=[dict(type="cards", items=[("25'", "Atabey Çiçek", WHITE), ("1-1", "eşitlik", WHITE), ("3-1", "ilk yarı")])],
         say="Erzincanspor, yirmi-beşte Atabey Çiçek'le eşitliği bulmuştu ama devre üç-bir bitti.",
         show="Erzincanspor, 25'te Atabey Çiçek'le eşitliği bulmuştu ama devre 3-1 bitti.", hl=["3-1"]),
    dict(kicker="Gol yağmuru", title=("Altı gol,", "dört golcü"),
         blocks=[dict(type="list", items=["40' Kerem Aktürkoğlu", "58' İrfan Can Kahveci", "69' Lukaku"])],
         say="Kerem Aktürkoğlu, İrfan Can Kahveci ve Lukaku da ağları sarstı: Altı-bir.",
         show="Kerem Aktürkoğlu, İrfan Can Kahveci ve Lukaku da ağları sarstı: 6-1.", hl=["6-1."]),
    dict(kicker="Süper Lig · devre arası", title=("Ligde 28 puan,", "kupada 6 gol"),
         blocks=[dict(type="bignum", value="28", label="puan · son 5 sezonun en düşüğü")],
         say="Ligde devre arasına yirmi-sekiz puanla, son beş sezonun en düşük puanıyla giren Fenerbahçe'ye kupa nefes aldırdı.",
         show="Ligde devre arasına 28 puanla, son 5 sezonun en düşük puanıyla giren Fenerbahçe'ye kupa nefes aldırdı.",
         hl=["nefes"]),
    dict(kicker="Senin tahminin?", title=("Kupada", "nereye kadar?"), cta=True,
         blocks=[dict(type="bignum", value="16", label="son 16 · kura 25 Aralık")],
         say="Son on-altı kurası yirmi-beş Aralık'ta çekiliyor. Fenerbahçe kupada nereye kadar gider? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Son 16 kurası 25 Aralık'ta çekiliyor. Fenerbahçe kupada nereye kadar gider? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
