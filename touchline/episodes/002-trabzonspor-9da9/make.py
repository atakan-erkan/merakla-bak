# 002 – Trabzonspor 9'da 9 (14. hafta, 6 Aralık 2026)
# Kaynaklar: Ajansspor / Dirilis Postası / Anka (Trabzonspor 3-0 Arca Çorum FK, 6.12.2026: 9. galibiyet üst üste,
# goller Salah 10', Ali Habeşoğlu 24', Onuachu 90+; son 5 maçta gol yemedi; 34 puan, GS 35),
# beIN Sports (Trabzonspor 14 maç 31-8, 34 P; GS 14 maç 35 P), Bölge Gazetesi Van (FB-TS 13 Aralık 19.00, FB 24 P)
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

SCENES = [
    dict(kicker="14. hafta · Trabzonspor", title=("9 maç", "9 galibiyet"),
         blocks=[dict(type="kit", team="Trabzonspor", num="9", chips=["üst üste", "süper lig"])],
         say="Dokuz maç, dokuz galibiyet. Trabzonspor durdurulamıyor.",
         show="9 maç, 9 galibiyet. Trabzonspor durdurulamıyor.", hl=["galibiyet."]),
    dict(kicker="Trabzonspor 3-0 Çorum FK", title=("Pazar", "gecesi"),
         blocks=[dict(type="timeline", items=[(10, "Salah"), (24, "Habeşoğlu"), (90, "Onuachu", "90+")])],
         say="Pazar akşamı Çorum FK'yı üç golle geçti. Goller Salah, Habeşoğlu ve Onuaçu'dan.",
         show="Pazar akşamı Çorum FK'yı 3 golle geçti. Goller Salah, Habeşoğlu ve Onuachu'dan.", hl=["3"]),
    dict(kicker="Savunma", title=("Son 5 maç", "gol yok"),
         blocks=[dict(type="cards", items=[("5", "maç gol yemedi"), ("8", "yenen gol · 14 maç"), ("31", "atılan gol", (233, 233, 220))])],
         say="Asıl korkutucu olan savunma. Son beş maçta kalesinde gol görmedi. On-dört maçta yalnızca sekiz gol yedi.",
         show="Asıl korkutucu olan savunma. Son 5 maçta kalesinde gol görmedi. 14 maçta yalnızca 8 gol yedi.",
         hl=["savunma.", "8"]),
    dict(kicker="Puan durumu · 14. hafta", title=("Zirvede", "fark 1 puan"),
         blocks=[dict(type="bars", max=35, items=[("Galatasaray", 35, "Galatasaray"), ("Trabzonspor", 34, "Trabzonspor"), ("Fenerbahçe", 24, "Fenerbahçe")])],
         say="Lider Galatasaray otuz-beş puanda, Trabzonspor otuz-dört. Aradaki fark sadece bir puan.",
         show="Lider Galatasaray 35 puanda, Trabzonspor 34. Aradaki fark sadece 1 puan.", hl=["1"]),
    dict(kicker="13 Aralık · 19.00 · Kadıköy", title=("Serinin", "en zor sınavı"),
         blocks=[dict(type="vs", left=dict(team="Fenerbahçe", big="24", sub="puan"), right=dict(team="Trabzonspor", big="34", sub="puan"))],
         say="Ve seri şimdi en zor sınavına gidiyor. On-üç Aralık'ta Kadıköy'de rakip Fenerbahçe.",
         show="Ve seri şimdi en zor sınavına gidiyor. 13 Aralık'ta Kadıköy'de rakip Fenerbahçe.", hl=["Fenerbahçe."]),
    dict(kicker="Senin tahminin?", title=("Seri", "10 olur mu?"), cta=True,
         blocks=[dict(type="bignum", value="10", label="maçlık seri?")],
         say="Sence seri on maça çıkar mı? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Sence seri 10 maça çıkar mı? Yorumlara yaz, Touchline Vault'u takip et.", hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
