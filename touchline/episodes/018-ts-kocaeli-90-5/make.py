# 018 – Trabzonspor 0-1 Kocaelispor (16. hafta, 21 Aralık 2026, Papara Park): 90+5' Gulliksen; TS'nin bu sezon ligde evindeki ilk yenilgisi.
# Kaynaklar:
#  Fanatik maç önü (21.12.2026): TS bu sezon ligde oynadığı 7 iç saha maçının hepsini kazandı; TS 15 maçta 34 puan;
#    Kocaelispor 27 puanla 7.; teknik direktörler Thomas Reis / Selçuk İnan; hakem Halil Umut Meler.
#  Fanatik özet başlığı (21.12.2026): "Trabzonspor evinde ilk kez kayıp! Gulliksen'den son dakika golü".
#  Hürriyet maç özeti (21.12.2026): 90+5' Gulliksen, Berkan Kutlu'nun pasıyla; 47' Franculino kafası direk dibinden döndü;
#    63' Tayfur Bingöl kafası üst direkten döndü; TS 34 puan, liderin 5 gerisinde.
#  Ajansspor (21.12.2026): 0-1, 90+5' Gulliksen; TS 34 puanla 3., Kocaelispor 30 puanla 5.
#  Yorumla.net istatistik: top TS %59 - %41, şut 11 (4 isabet) - 8 (3), korner 9-4; asist Berkan Kutlu.
#  HaberGo / Sabır Gazetesi puan durumu (21.12.2026): GS 39, BJK 35, TS 34, Amed 33, Kocaelispor 30, FB 28; lig ikinci yarıya ocakta başlıyor.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="16. hafta · Papara Park", title=("7 maç", "7 galibiyet"),
         blocks=[dict(type="vs", left=dict(team="Trabzonspor", big="7/7", sub="iç saha"), right=dict(team="Kocaelispor", big="90+5", sub="dakika"))],
         say="Yedi iç saha maçı, yedi galibiyet. Ta ki doksan-beşinci dakikaya kadar.",
         show="7 iç saha maçı, 7 galibiyet. Ta ki 95. dakikaya kadar.", hl=["95."]),
    dict(kicker="Trabzonspor · maç boyu", title=("Baskı vardı,", "gol yoktu"),
         blocks=[dict(type="cards", items=[("%59", "topla oynama"), ("11", "şut"), ("9", "korner", WHITE)])],
         say="Trabzonspor topa yüzde elli-dokuz sahip oldu, on-bir şut çekti ama ağları sarsamadı.",
         show="Trabzonspor topa yüzde 59 sahip oldu, 11 şut çekti ama ağları sarsamadı.", hl=["59"]),
    dict(kicker="Trabzonspor 0-1 Kocaelispor", title=("İki kafa,", "iki direk"),
         blocks=[dict(type="timeline", items=[(47, "Franculino"), (63, "Tayfur"), (90, "Gulliksen")])],
         say="Önce Franculino'nun, sonra Tayfur Bingöl'ün kafası direkten döndü.",
         show="Önce Franculino'nun, sonra Tayfur Bingöl'ün kafası direkten döndü.", hl=["direkten"]),
    dict(kicker="90+5. dakika", title=("Son vuruş", "Gulliksen"),
         blocks=[dict(type="kit", team="Kocaelispor", num="", chips=["Gulliksen", "asist: Berkan Kutlu"])],
         say="Doksan-artı-beşte Berkan Kutlu'nun pasında Gulliksen, Onana'yı avladı: Sıfır-bir.",
         show="90+5'te Berkan Kutlu'nun pasında Gulliksen, Onana'yı avladı: 0-1.", hl=["0-1."]),
    dict(kicker="Puan durumu · 21 Aralık", title=("Trabzonspor", "üçüncü sırada"),
         blocks=[dict(type="bars", max=39, items=[("Galatasaray", 39, "Galatasaray"), ("Beşiktaş", 35, "Beşiktaş"), ("Trabzonspor", 34, "Trabzonspor"), ("Kocaelispor", 30, "Kocaelispor")])],
         say="Trabzonspor otuz-dört puanda kaldı, liderin beş gerisinde üçüncü. Kocaelispor otuz puanla beşinciliğe yükseldi.",
         show="Trabzonspor 34 puanda kaldı, liderin 5 gerisinde üçüncü. Kocaelispor 30 puanla beşinciliğe yükseldi.",
         hl=["5"]),
    dict(kicker="Senin tahminin?", title=("Zirve yarışı", "sürer mi?"), cta=True,
         blocks=[dict(type="bignum", value="5", label="puan · lider farkı")],
         say="Devre arasına bu yenilgiyle giren Trabzonspor zirve yarışında kalır mı? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Devre arasına bu yenilgiyle giren Trabzonspor zirve yarışında kalır mı? Yorumlara yaz, Touchline Vault'u takip et.", hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
