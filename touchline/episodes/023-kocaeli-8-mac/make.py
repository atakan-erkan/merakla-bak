# 023 – Kocaelispor 8 maçtır yenilmiyor (Süper Lig devre arası, 26 Aralık 2026)
# Kaynaklar:
#  Fanatik (22.12.2026) "Selçuk İnan'ın en uzun yenilmezlik serisi": TS 0-1 Kocaelispor (16. hafta) ile seri 8 maç,
#    30 puanla 5. sıra; seri 18 Ekim'de evde Göztepe yenilgisinden sonra başladı, 8 maçta 24 puanın 18'i;
#    İnan'ın kariyerindeki en uzun lig yenilmezlik serisi (önceki: Gaziantep FK 4, geçen sezon Kocaelispor 6);
#    9G 3B 4M, 21 attı 14 yedi, ligin en az gol yiyen 2. takımı (TS 12); 16 maçın 7'sinde gol yemedi;
#    ilk 8 hafta 12 puan, son 8 hafta 18 puan; son 5 deplasman: Alanyaspor, Eyüpspor, Çorum FK, Trabzonspor G,
#    Erzurumspor B, 8 attı 3 yedi; TS'nin 7 maçlık iç saha galibiyet serisini bitirdi.
#  İşçi Haber (21.12.2026) "Süper Lig'de ilk yarının enleri": Kocaelispor serisi 8 maç, 5. sıra 30 puan; FB 28;
#    Serhat Öztaşdelen 7 maç gol yemedi; Kocaelispor TD Selçuk İnan.
#  İlke TV (22.12.2026): yenilen gol en az TS, Kocaelispor 14, Fenerbahçe 15.
#  022 kaynakları: Kupa son 16'da Fenerbahçe-Kocaelispor, tek maç, 12-14 Ocak 2027 (AA, Hürriyet).
#  Fotomaç (26.12.2026): Süper Lig 15 Ocak 2027'de 17. haftayla dönüyor.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

SCENES = [
    dict(kicker="Süper Lig · devre arası", title=("Sekiz maç,", "sıfır yenilgi"),
         blocks=[dict(type="kit", team="Kocaelispor", num="8", chips=["8 maç yenilmez", "30 puan", "5. sıra"])],
         say="Sekiz maç, sıfır yenilgi. Süper Lig'in en sessiz yükselişi Kocaelispor'dan.",
         show="8 maç, sıfır yenilgi. Süper Lig'in en sessiz yükselişi Kocaelispor'dan.", hl=["8"]),
    dict(kicker="Seri nasıl başladı?", title=("Göztepe'den sonra", "24 puanda 18"),
         blocks=[dict(type="cards", items=[("8", "maç yenilgisiz"), ("18", "puan"), ("24", "puandan", (233, 233, 220))])],
         say="On-sekiz Ekim'de Göztepe'ye kaybettikten sonra Kocaelispor sekiz maçta yirmi-dört puanın on-sekizini topladı.",
         show="18 Ekim'de Göztepe'ye kaybettikten sonra Kocaelispor 8 maçta 24 puanın 18'ini topladı.", hl=["18'ini"]),
    dict(kicker="Yenilen gol · 16 hafta", title=("Ligin en sağlam", "ikinci savunması"),
         blocks=[dict(type="bars", max=16, items=[("Trabzonspor", 12, "Trabzonspor"), ("Kocaelispor", 14, "Kocaelispor"),
                                                   ("Fenerbahçe", 15, "Fenerbahçe")])],
         say="On-altı maçta sadece on-dört gol yedi. Trabzonspor'dan sonra ligin en az gol yiyen takımı. Yedi maçta kalesini kapattı.",
         show="16 maçta sadece 14 gol yedi. Trabzonspor'dan sonra ligin en az gol yiyen takımı. 7 maçta kalesini kapattı.",
         hl=["14"]),
    dict(kicker="Son 5 deplasman", title=("Deplasmanda", "kaybetmiyor"),
         blocks=[dict(type="list", items=["Alanya, Eyüp, Çorum · 3 galibiyet", "Erzurumspor · beraberlik",
                                          "Trabzonspor · 1-0 · 90+5"])],
         say="Son beş deplasmanda dört galibiyet, bir beraberlik. Sonuncusu, evinde yedide yedi yapan Trabzonspor'a doksan-artı-beşte gelen bir-sıfır.",
         show="Son beş deplasmanda dört galibiyet, bir beraberlik. Sonuncusu, evinde 7'de 7 yapan Trabzonspor'a 90+5'te gelen 1-0.",
         hl=["1-0."]),
    dict(kicker="Selçuk İnan", title=("Hocanın kariyer", "rekoru"),
         blocks=[dict(type="cards", items=[("4", "Gaziantep FK"), ("6", "Kocaeli · geçen sezon"), ("8", "şimdi", (233, 233, 220))])],
         say="Bu seri, Selçuk İnan'ın teknik direktörlük kariyerindeki en uzun yenilmezlik serisi. Önceki rekoru altı maçtı.",
         show="Bu seri, Selçuk İnan'ın teknik direktörlük kariyerindeki en uzun yenilmezlik serisi. Önceki rekoru 6 maçtı.",
         hl=["rekoru"]),
    dict(kicker="Sıradaki sınav", title=("Ocak'ta kupada", "Fenerbahçe"), cta=True,
         blocks=[dict(type="vs", left=dict(team="Fenerbahçe", big="28", sub="puan"), right=dict(team="Kocaelispor", big="30", sub="puan"))],
         say="Ocak'ta kupada rakip Fenerbahçe. Sence bu seri ikinci yarıda da sürer mi? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Ocak'ta kupada rakip Fenerbahçe. Sence bu seri ikinci yarıda da sürer mi? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
