# 005 – Fenerbahçe iki maçta iki kez 2-2 (Başakşehir 5 Aralık, LASK 9 Aralık 2026), Emre Belözoğlu TS maçında cezalı
# Kaynaklar:
#  Hürriyet maç özeti (09.12.2026): LASK 2-2 Fenerbahçe, Oberösterreich Arena; İY 1-0; Guendouzi 26', Adeniran 58',
#    Greenwood (76'/77', Turkinform 71' -> dakika verilmedi), Lang 83'; FB 9 puan; 7. maçta FB evde Villarreal
#  Habertürk + Turkinform (10.12.2026): aynı goller, hakem João Pinheiro
#  Posta + Diken (25.11.2026): FB 1-0 Shakhtar sonrası 5 maçta 8 puan (8 + 1 = 9)
#  Bölüm 003 kaynakları (Sabır Gazetesi, Sondakika): Başakşehir 2-2 FB (5.12): 15' VAR penaltı, Muriqi'yi Muhammed Şengezer
#    kurtardı; Skriniar 30' k.k., Greenwood 56', Selke 61', Nene 87'
#  Cumhuriyet 14. hafta raporu: GS 35, TS 34, FB 24 puan
#  beIN Sports (05.12.2026) + Politikam: Emre Belözoğlu Başakşehir maçının 15. dakikasında sarı kart gördü, Kasımpaşa
#    dönemindeki kartlarla cezalı duruma düştü, 15. hafta Trabzonspor maçında kulübede olamayacak
#  Fanatik EN (05.12.2026): sezonun 4. sarı kartı; Belözoğlu "hayal kırıklığı, gerçekçi olmalıyız"
#  Bölüm 002 kaynağı (Bölge Gazetesi Van): FB-TS 13 Aralık 19.00 (Kadıköy); TS üst üste 9 galibiyet
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="Fenerbahçe · son 2 maç", title=("2 maç", "iki kez 2-2"),
         blocks=[dict(type="bignum", value="2-2", label="ligde ve Avrupa'da")],
         say="İki maç, iki kez iki-iki. Fenerbahçe ne ligde ne Avrupa'da kazanabildi.",
         show="2 maç, 2 kez 2-2. Fenerbahçe ne ligde ne Avrupa'da kazanabildi.", hl=["2-2."]),
    dict(kicker="Şampiyonlar Ligi · LASK 2-2 FB", title=("Linz'de", "iki kez öndeydi"),
         blocks=[dict(type="list", items=["26' Guendouzi · 1-0", "58' Adeniran · 1-1", "Greenwood · 2-1", "83' Lang · 2-2"])],
         say="Linz'de Gendüzi ve Grinvud, Fenerbahçe'yi iki kez öne geçirdi. Lask ikisine de cevap verdi, eşitlik golü seksen-üçüncü dakikada geldi.",
         show="Linz'de Guendouzi ve Greenwood, Fenerbahçe'yi 2 kez öne geçirdi. LASK ikisine de cevap verdi, eşitlik golü 83. dakikada geldi.",
         hl=["83."]),
    dict(kicker="Süper Lig · 14. hafta", title=("Başakşehir'de", "kaçan penaltı"),
         blocks=[dict(type="vs", left=dict(team="Başakşehir", big="2", sub="Başakşehir"), right=dict(team="Fenerbahçe", big="2", sub="Fenerbahçe"))],
         say="Ondan dört gün önce Başakşehir'de de skor aynıydı. On-beşinci dakikada Muriki'nin penaltısını kaleci Muhammed Şengezer kurtardı.",
         show="Ondan 4 gün önce Başakşehir'de de skor aynıydı. 15. dakikada Muriqi'nin penaltısını kaleci Muhammed Şengezer kurtardı.",
         hl=["penaltısını"]),
    dict(kicker="Puan durumu · 14 hafta", title=("Zirveye", "11 puan"),
         blocks=[dict(type="bars", max=35, items=[("Galatasaray", 35, "Galatasaray"), ("Trabzonspor", 34, "Trabzonspor"), ("Fenerbahçe", 24, "Fenerbahçe")])],
         say="Ligde Fenerbahçe yirmi-dört puanda kaldı. Lider Galatasaray'ın on-bir, Trabzonspor'un on puan gerisinde. Avrupa'da ise altı maçta dokuz puanı var.",
         show="Ligde Fenerbahçe 24 puanda kaldı. Lider Galatasaray'ın 11, Trabzonspor'un 10 puan gerisinde. Avrupa'da ise 6 maçta 9 puanı var.",
         hl=["11,"]),
    dict(kicker="Pazar · Fenerbahçe - Trabzonspor", title=("Kulübede", "Emre yok"),
         blocks=[dict(type="cards", items=[("4.", "sarı kart · ceza"), ("9", "maçlık TS serisi", WHITE), ("13", "Aralık · Kadıköy")])],
         say="Ve pazar günü Kadıköy'de seri yapan Trabzonspor var. Emre Belözoğlu ise Başakşehir'de gördüğü dördüncü sarı kart nedeniyle kulübede olamayacak.",
         show="Ve pazar günü Kadıköy'de seri yapan Trabzonspor var. Emre Belözoğlu ise Başakşehir'de gördüğü 4. sarı kart nedeniyle kulübede olamayacak.",
         hl=["kulübede"]),
    dict(kicker="Senin tahminin?", title=("Emre'siz derbi", "seri biter mi?"), cta=True,
         blocks=[dict(type="bignum", value="?", label="Fenerbahçe - Trabzonspor")],
         say="Sence Fenerbahçe, Emre'nin olmadığı maçta bu seriyi durdurabilir mi? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Sence Fenerbahçe, Emre'nin olmadığı maçta bu seriyi durdurabilir mi? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
