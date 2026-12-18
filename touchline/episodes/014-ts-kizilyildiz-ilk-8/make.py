# 014 – Kızılyıldız 2-1 Trabzonspor (Konferans Ligi lig aşaması 6. maç, 17 Aralık 2026): yenildi ama ilk 8'de bitirdi
# Kaynaklar:
#  Habertürk (18.12.2026) "Kızılyıldız-Trabzonspor maçı kaç kaç bitti...": 2-1, Rajko Mitić Stadı, devre 0-1;
#    43' Jabol-Folcarelli, 64' Bamba Dieng, 85' Tomás Händel; TS 12 puan (4G 2M) ile 7., son haftadan önce 3.; doğrudan son 16.
#  NTV Spor (17.12.2026) "Trabzonspor, UEFA Konferans Ligi'ni ilk 8'de bitirdi": 43' Folcarelli, 64' Dieng, 85' Handel;
#    77' Onuachu'nun golü ofsayt nedeniyle iptal; TS 12, Kızılyıldız 11 puan; Salah ve Fabinho sakat.
#  Milli Gazete (18.12.2026) "Trabzonspor avantajını koruyamadı": devre 1-0 TS; 77' Onuachu golü ofsayttan iptal;
#    83' Aral Şimşir üst direk; 85' Händel (Ivanic pası); Onana'nın kurtarışları; Süper Lig'de TS 15 maçta 34 puanla 2.
#  t24 / Sözcü başlıkları: "Yenildi ama kazandı: Trabzonspor ilk 8'e girdi, doğrudan son 16'ya yükseldi"; Sözcü maç öncesi: TS 5 maçta 12 puan (4G 1M), 3.
#  Timeturk (14.12.2026) 16. hafta programı: 21 Aralık pazartesi 20:00 Trabzonspor-Kocaelispor. Kocaelispor 15. hafta sonrası 27 puan (013 kaynakları).
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

SCENES = [
    dict(kicker="Konferans Ligi · son maç", title=("Kaybetti", "ama kazandı"),
         blocks=[dict(type="kit", team="Trabzonspor", num="8", chips=["ilk 8", "son 16"])],
         say="Belgrad'da yenildi, yine de ilk sekizde. Trabzonspor son on-altıda.",
         show="Belgrad'da yenildi, yine de ilk 8'de. Trabzonspor son 16'da.", hl=["16'da."]),
    dict(kicker="Kızılyıldız 2-1 Trabzonspor", title=("Devre önde", "maç geride"),
         blocks=[dict(type="timeline", items=[(43, "Folcarelli"), (64, "Dieng"), (85, "Händel")])],
         say="Folkarelli'nin golüyle devreyi önde kapattı. Ama Kızılyıldız, Diyeng ve Hendel'le maçı çevirdi.",
         show="Folcarelli'nin golüyle devreyi önde kapattı. Ama Kızılyıldız, Dieng ve Händel'le maçı çevirdi.",
         hl=["çevirdi."]),
    dict(kicker="Kaçan fırsatlar", title=("Ofsayt", "ve direk"),
         blocks=[dict(type="cards", items=[("77'", "Onuachu golü ofsayt"), ("83'", "Aral'ın şutu direkte")])],
         say="Yetmiş-yedinci dakikada Onuaçu'nun golü ofsayttan iptal edildi. Aral Şimşir'in vuruşu da direkten döndü.",
         show="77. dakikada Onuachu'nun golü ofsayttan iptal edildi. Aral Şimşir'in vuruşu da direkten döndü.",
         hl=["ofsayttan", "direkten"]),
    dict(kicker="Lig aşaması · final", title=("3.'lükten", "7.'liğe"),
         blocks=[dict(type="cards", items=[("3.", "son maç öncesi"), ("7.", "final sırası"), ("12", "puan · 4G 2M", (233, 233, 220))])],
         say="Son maça üçüncü sırada girdi, yedinci bitirdi. On-iki puan, ilk sekize yetti.",
         show="Son maça 3. sırada girdi, 7. bitirdi. 12 puan, ilk 8'e yetti.", hl=["yetti."]),
    dict(kicker="21 Aralık · Pazartesi 20.00", title=("Play-off yok", "sırada lig"),
         blocks=[dict(type="vs", left=dict(team="Trabzonspor", big="34", sub="puan"), right=dict(team="Kocaelispor", big="27", sub="puan"))],
         say="Play-off oynamadan doğrudan son on-altıya çıktı. Şimdi sıra ligde: pazartesi rakip Kocaelispor.",
         show="Play-off oynamadan doğrudan son 16'ya çıktı. Şimdi sıra ligde: pazartesi rakip Kocaelispor.",
         hl=["Kocaelispor."]),
    dict(kicker="Senin tahminin?", title=("Avrupa'da", "nereye kadar?"), cta=True,
         blocks=[dict(type="bignum", value="16", label="sonrası?")],
         say="Sence Trabzonspor Avrupa'da ne kadar ilerler? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Sence Trabzonspor Avrupa'da ne kadar ilerler? Yorumlara yaz, Touchline Vault'u takip et.", hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
