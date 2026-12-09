# 004 – AEK 3-3 Galatasaray (Şampiyonlar Ligi lig aşaması 6. maç, 8 Aralık 2026, OPAP Arena)
# Kaynaklar:
#  Habertürk maç anlatımı + Akşam maç sonucu (08.12.2026): Jovic 25' pen (Kutesa'ya Sanchez müdahalesi), Torreira 41',
#    Barış Alper 49' ve 69', Zini 66' ve 90+2'; Torreira'nın 10' golü 5 dk VAR incelemesi sonrası ofsayt; hakem Sandro Schärer;
#    90+8' Rota (AEK) ve Barış Alper Yılmaz kırmızı kart; GS 10 puan, AEK 4; sıradaki maç evde Feyenoord
#  UEFA.com maç öncesi gerçekler: GS 5 maçta 3G 2M (9 P), son 3 maçı kazandı; galibiyetle 12 puanla kulüp rekoru olacaktı
#  NTV Spor: 90+2'de yenen golle 10 puan, üst üste 4. galibiyet kaçtı
#  GZT + Haberler.com: Okan Buruk hakemi eleştirdi (penaltı kararı, son gol öncesi taç kararı, Torreira golündeki VAR çizgisi),
#    kalan 2 maçta en fazla puanı hedeflediklerini söyledi
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

RED = (220, 40, 50)
SCENES = [
    dict(kicker="Şampiyonlar Ligi · AEK 3-3 GS", title=("90+2'de", "rekor gitti"),
         blocks=[dict(type="bignum", value="90+2", label="dakika · Atina")],
         say="Doksan-artı-iki. Galatasaray kulüp rekorunu bu dakikada kaçırdı.",
         show="90+2. Galatasaray kulüp rekorunu bu dakikada kaçırdı.", hl=["rekorunu"]),
    dict(kicker="AEK 3-3 Galatasaray · 8 Aralık", title=("Atina'da", "6 gollü gece"),
         blocks=[dict(type="timeline", items=[(25, "Jovic", "25' pen"), (41, "Torreira"), (49, "Barış"),
                                              (66, "Zini"), (69, "Barış"), (90, "Zini", "90+2")])],
         say="Atina'da AEK penaltıyla öne geçti. Galatasaray, Torreira ve Barış Alper'in iki golüyle iki kez öne geçti.",
         show="Atina'da AEK penaltıyla öne geçti. Galatasaray, Torreira ve Barış Alper'in 2 golüyle 2 kez öne geçti.",
         hl=["Barış", "Alper'in"]),
    dict(kicker="Son dakikalar", title=("Zini", "iki kez vurdu"),
         blocks=[dict(type="vs", left=dict(team="AEK", big="3", sub="AEK"), right=dict(team="Galatasaray", big="3", sub="Galatasaray"))],
         say="Ama Yunan ekibinde Zini iki kez cevap verdi. Son gol doksan-artı-ikinci dakikada geldi. Maç sonunda saha karıştı, Barış Alper kırmızı kart gördü.",
         show="Ama Yunan ekibinde Zini 2 kez cevap verdi. Son gol 90+2. dakikada geldi. Maç sonunda saha karıştı, Barış Alper kırmızı kart gördü.",
         hl=["Zini", "kırmızı"]),
    dict(kicker="Okan Buruk · maç sonu", title=("Hakeme", "sert tepki"),
         blocks=[dict(type="list", items=["Penaltı kararı", "Son gol öncesi taç", "Torreira'nın iptal edilen golü"])],
         say="Okan Buruk maçtan sonra hakem Sandro Şerer'i eleştirdi. Penaltıyı ve son golden önceki taç kararını hatalı buldu.",
         show="Okan Buruk maçtan sonra hakem Sandro Schärer'i eleştirdi. Penaltıyı ve son golden önceki taç kararını hatalı buldu.",
         hl=["hakem"]),
    dict(kicker="Lig aşaması · 6 maç", title=("10 puan", "2 maç kaldı"),
         blocks=[dict(type="cards", items=[("10", "puan · 6 maç"), ("12", "kaçan kulüp rekoru", (233, 233, 220)), ("2", "maç kaldı")])],
         say="Galatasaray puanını ona çıkardı. Kazansa on-iki puanla kulüp rekoru kıracaktı. Sıradaki maç evde Feyenoord.",
         show="Galatasaray puanını 10'a çıkardı. Kazansa 12 puanla kulüp rekoru kıracaktı. Sıradaki maç evde Feyenoord.",
         hl=["12", "Feyenoord."]),
    dict(kicker="Senin tahminin?", title=("Kalan 2 maçta", "kaç puan?"), cta=True,
         blocks=[dict(type="bignum", value="?", label="kalan 2 maçta puan")],
         say="Sence Galatasaray kalan iki maçtan kaç puan çıkarır? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Sence Galatasaray kalan 2 maçtan kaç puan çıkarır? Yorumlara yaz, Touchline Vault'u takip et.", hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
