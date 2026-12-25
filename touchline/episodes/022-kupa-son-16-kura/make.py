# 022 – Ziraat Türkiye Kupası son 16 kurası (25 Aralık 2026, 15.00, TFF Hasan Doğan Tesisleri, Riva)
# Kaynaklar:
#  Anadolu Ajansı (25.12.2026) "Ziraat Türkiye Kupası'nda son 16 turu kura çekimi yapıldı": eşleşmeler
#    Amedspor-Samsunspor, Fenerbahçe-Kocaelispor, Gaziantep FK-Galatasaray, Kasımpaşa-Beşiktaş, Rizespor-Alanyaspor,
#    Konyaspor-Erzurumspor FK, Çorum FK-Trabzonspor, Gençlerbirliği-Başakşehir; tek maç eleme, 12-14 Ocak 2027.
#    (Ev sahipliği sayfada açıkça yazmadığı için videoda ev/deplasman iddiası yok.)
#  Hürriyet Sporarena (25.12.2026, 15:26 güncelleme): aynı 8 eşleşme, tek maç, 12-14 Ocak 2027.
#  018 kaynakları: Trabzonspor 0-1 Kocaelispor (21.12.2026), 90+5' Gulliksen; puan durumu Kocaelispor 30, FB 28 (Ajansspor, HaberGo).
#  016 kaynakları: Kasımpaşa 0-0 Fenerbahçe (18.12.2026); Hürriyet: GS 17. haftada Gaziantep FK deplasmanında.
#  017 kaynakları: Beşiktaş ligde 8 maçtır yenilmiyor (Sözcü 20.12.2026).
#  015 kaynakları: Gift Orban 16 lig maçında 16 gol (Amedspor). 021 kaynakları: Erzurumspor 6-0 Antalyaspor (kupa 5. tur).
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

SCENES = [
    dict(kicker="Türkiye Kupası · son 16 kurası", title=("Kura çekildi:", "Fener'e Kocaeli"),
         blocks=[dict(type="kit", team="Kocaelispor", num="95", chips=["90+5", "Trabzon'u yıktı", "şimdi FB"])],
         say="Trabzonspor'u doksan-beşinci dakikada yıkan Kocaelispor, kupada Fenerbahçe'nin rakibi oldu.",
         show="Trabzonspor'u 95. dakikada yıkan Kocaelispor, kupada Fenerbahçe'nin rakibi oldu.", hl=["95."]),
    dict(kicker="Süper Lig · devre arası", title=("Ligde Kocaeli", "FB'nin önünde"),
         blocks=[dict(type="vs", left=dict(team="Fenerbahçe", big="28", sub="puan"), right=dict(team="Kocaelispor", big="30", sub="puan"))],
         say="Üstelik ligde Kocaelispor otuz puanla Fenerbahçe'nin iki puan önünde.",
         show="Üstelik ligde Kocaelispor 30 puanla Fenerbahçe'nin iki puan önünde.", hl=["30"]),
    dict(kicker="Galatasaray", title=("Gaziantep'le", "art arda iki maç"),
         blocks=[dict(type="kit", team="Galatasaray", num="2", chips=["kupa · son 16", "lig · 17. hafta", "rakip Gaziantep"])],
         say="Galatasaray'ın rakibi Gaziantep FK. Ligde ikinci yarının ilk maçında da yine Gaziantep'e gidecek.",
         show="Galatasaray'ın rakibi Gaziantep FK. Ligde ikinci yarının ilk maçında da yine Gaziantep'e gidecek.",
         hl=["Gaziantep'e"]),
    dict(kicker="Beşiktaş", title=("Beşiktaş'a", "Kasımpaşa"),
         blocks=[dict(type="vs", left=dict(team="Kasımpaşa", sub="FB'yi 0-0 tuttu"), right=dict(team="Beşiktaş", big="8", sub="maç yenilmez"))],
         say="Beşiktaş, ligde Fenerbahçe'yi golsüz durduran Kasımpaşa ile eşleşti. Siyah-beyazlılar ligde sekiz maçtır yenilmiyor.",
         show="Beşiktaş, ligde Fenerbahçe'yi golsüz durduran Kasımpaşa ile eşleşti. Siyah-beyazlılar ligde 8 maçtır yenilmiyor.",
         hl=["8"]),
    dict(kicker="Diğer eşleşmeler", title=("Trabzon'a Çorum,", "Erzurum'a Konya"),
         blocks=[dict(type="list", items=["Çorum FK – Trabzonspor", "Amedspor – Samsunspor", "Konyaspor – Erzurumspor",
                                          "Gençlerbirliği – Başakşehir"])],
         say="Trabzonspor Çorum FK ile, golcüsü Orban'ın parladığı Amedspor Samsunspor ile, kupada altı atan Erzurumspor da Konyaspor ile eşleşti.",
         show="Trabzonspor Çorum FK ile, golcüsü Orban'ın parladığı Amedspor Samsunspor ile, kupada 6 atan Erzurumspor da Konyaspor ile eşleşti.",
         hl=["Orban'ın"]),
    dict(kicker="Senin tahminin?", title=("Hangi büyük", "erken veda eder?"), cta=True,
         blocks=[dict(type="bignum", value="12-14", label="Ocak · tek maç")],
         say="Maçlar on-iki, on-üç ve on-dört Ocak'ta, tek maç. Sence hangi büyük kupaya veda eder? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Maçlar 12, 13 ve 14 Ocak'ta, tek maç. Sence hangi büyük kupaya veda eder? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
