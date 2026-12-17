# 013 – Kasımpaşa-Fenerbahçe (16. hafta açılışı, 18 Aralık 2026 cuma 20:00): iki takım da 27 puanda, FB 14 maçtır yenilmiyor
# Kaynaklar:
#  Sabah / İHA (17.12.2026) "Fenerbahçe ile Kasımpaşa ligde 47. randevuda!": 46 maçta FB 36, Kasımpaşa 4 galibiyet, 6 beraberlik;
#    goller 113-41; FB son 14 maçta yenilmedi (12G 2B); Kasımpaşa'nın son galibiyeti 21 Haziran 2020, 2-0; son iki maç 1-1;
#    FB 15 maçta 8G 3B 4M, 27 puan, 39 gol; Kasımpaşa 7G 6B 2M, 27 puan, son maç Erzurumspor deplasmanı 1-0;
#    Kasımpaşa bu sezon iç sahada yenilmedi (7 maç: 2G 5B); Emre Belözoğlu Kasımpaşa'da 10 maç 4G 5B 1M (17 puan);
#    Emre'nin çalıştırdığı takımlar (FB, Başakşehir, MKE Ankaragücü, Antalyaspor) Kasımpaşa ile 10 lig maçının 10'unu kazandı;
#    Greenwood tüm kulvarlarda 15 gol, ligde son 5 maçın hepsinde gol.
#  Habertürk (17.12.2026) "Fenerbahçe'de hedef Kasımpaşa'ya karşı 14 maçlık seriyi sürdürmek! Emre Belözoğlu eski takımına rakip oluyor":
#    aynı veriler; Kasımpaşa'nın 7 galibiyetinin 5'i deplasmanda, iç sahada 12 attı 8 yedi; puan durumu GS 38, TS 34, BJK 32, Amed 30,
#    FB 27, Kasımpaşa 27, Kocaelispor 27.
#  Yeni Birlik (17.12.2026) "Fenerbahçe, Kasımpaşa deplasmanında 47. randevuya çıkacak": aynı H2H/seri/Emre verileri;
#    Greenwood ligde son 5 maçta 6 gol 3 asist.
#  Sporx / AA (17.12.2026) "Süper Lig'de 16. hafta heyecanı": 18 Aralık cuma 20:00 Kasımpaşa-Fenerbahçe, Recep Tayyip Erdoğan Stadı, haftanın açılışı.
#  durmuyor.com 15. hafta puan tablosu: 5. Fenerbahçe 27 (+24), 6. Kasımpaşa 27 (+7), 7. Kocaelispor 27.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="Kasımpaşa – Fenerbahçe", title=("14 maçtır", "yenemiyor"),
         blocks=[dict(type="cards", items=[("14", "maç"), ("12", "FB galibiyeti"), ("0", "Kasımpaşa galibiyeti", WHITE)])],
         say="Kasımpaşa, Fenerbahçe'yi on-dört maçtır yenemiyor. Son galibiyet, Haziran iki-bin-yirmide.",
         show="Kasımpaşa, Fenerbahçe'yi 14 maçtır yenemiyor. Son galibiyet, Haziran 2020'de.",
         hl=["14", "2020'de."]),
    dict(kicker="Süper Lig · 15. hafta sonu", title=("Aynı puan", "aynı masa"),
         blocks=[dict(type="bars", max=30, items=[("Fenerbahçe", 27, "Fenerbahçe"), ("Kasımpaşa", 27, "Kasımpaşa"), ("Kocaelispor", 27, "Kocaelispor")])],
         say="Ama bu kez tablo farklı. Fenerbahçe de Kasımpaşa da yirmi-yedi puanda, beşinci ve altıncı sırada.",
         show="Ama bu kez tablo farklı. Fenerbahçe de Kasımpaşa da 27 puanda, beşinci ve altıncı sırada.",
         hl=["27"]),
    dict(kicker="Kasımpaşa · iç saha", title=("Evinde", "yenilgi yok"),
         blocks=[dict(type="cards", items=[("7", "iç saha maçı"), ("2", "galibiyet"), ("5", "beraberlik", WHITE)])],
         say="Kasımpaşa bu sezon evinde hiç kaybetmedi: yedi maçta iki galibiyet, beş beraberlik.",
         show="Kasımpaşa bu sezon evinde hiç kaybetmedi: 7 maçta 2 galibiyet, 5 beraberlik.",
         hl=["kaybetmedi:"]),
    dict(kicker="Kulübede ilginç detay", title=("Emre", "Belözoğlu"),
         blocks=[dict(type="kit", team="Kasımpaşa", num="17", chips=["17 puan · 10 maç", "4G 5B 1M"])],
         say="Kulübede Emre Belözoğlu var. Çalıştırdığı takımlar ligde Kasımpaşa ile on kez karşılaştı, onunu da kazandı.",
         show="Kulübede Emre Belözoğlu var. Çalıştırdığı takımlar ligde Kasımpaşa ile 10 kez karşılaştı, onunu da kazandı.",
         hl=["Belözoğlu", "onunu"]),
    dict(kicker="Fenerbahçe'nin silahı", title=("Greenwood", "durmuyor"),
         blocks=[dict(type="cards", items=[("5", "maçtır golde"), ("6", "gol"), ("3", "asist", WHITE)])],
         say="Fenerbahçe'de Grinvud ligde son beş maçın hepsinde gol attı: altı gol, üç asist.",
         show="Fenerbahçe'de Greenwood ligde son beş maçın hepsinde gol attı: 6 gol, 3 asist.",
         hl=["Greenwood", "6"]),
    dict(kicker="Cuma · 20.00", title=("Seri mi", "sürpriz mi?"), cta=True,
         blocks=[dict(type="vs", left=dict(team="Kasımpaşa", big="?", sub="Kasımpaşa"), right=dict(team="Fenerbahçe", big="?", sub="Fenerbahçe"))],
         say="Cuma akşamı seri on-beşe mi çıkar, yoksa Kasımpaşa altı yıllık hasreti bitirir mi? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Cuma akşamı seri 15'e mi çıkar, yoksa Kasımpaşa altı yıllık hasreti bitirir mi? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["15'e", "Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
