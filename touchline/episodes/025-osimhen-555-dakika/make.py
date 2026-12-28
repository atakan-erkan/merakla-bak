# 025 – Osimhen 555 dakikada 9 gol: Galatasaray onunla ve onsuz (Süper Lig devre arası, 28 Aralık 2026)
# Kaynaklar:
#  Türkgün (24.12.2026) "Galatasaray'ın ilk yarı karnesi": 16 haftada 12G 3B 1M, 39 puan, 38 attı 20 yedi;
#    tek yenilgi 6. hafta Trabzonspor deplasmanı 4-0; ardından 10 maç yenilmezlik; Osimhen sakatlık nedeniyle
#    8 lig maçında 9 gol, takımın en golcüsü; Sara 7 asistle ligin asist lideri.
#  Afrik-Foot (15.12.2026) "Victor Osimhen's season in numbers": 2026-27 ligde 8 maç (7 ilk 11), 555 dakika,
#    9 gol (1 penaltı), 62 dakikada bir gol; 3 Kasım 2026'da sol diz sakatlığı, artroskopik ameliyat;
#    Emre Kaplan'a göre 19 Ocak Feyenoord maçında dönmesi bekleniyor. Osimhen'li 8 maç: 7G 1B, 22 gol.
#    Osimhen'siz 7 maç: 5G 1B 1M, 15 gol (15. haftaya kadar).
#  16. hafta GS 1-1 Alanyaspor (19.12.2026) Osimhen yok (takvim kaydı 016). => Osimhen'siz 8 maç: 5G 2B 1M = 17 puan,
#    16 gol; Osimhen'li 8 maç 22 puan (toplam 39 ve 38 gol tutuyor).
#  İlke TV (22.12.2026): gol krallığı Orban 16, Vlahović 15, Salah 11, Greenwood 10, Osimhen 9'lu grupta.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

CREAM = (233, 233, 220)
SCENES = [
    dict(kicker="Süper Lig · devre arası", title=("555 dakika,", "9 gol"),
         blocks=[dict(type="kit", team="Galatasaray", num="45", chips=["8 maç", "9 gol", "555 dk"])],
         say="Beş-yüz-elli-beş dakika, dokuz gol. Osimhen, Kasım'dan beri sahada yok.",
         show="555 dakika, 9 gol. Osimhen, Kasım'dan beri sahada yok.", hl=["9"]),
    dict(kicker="Gol hızı", title=("Her 62 dakikada", "bir gol"),
         blocks=[dict(type="cards", items=[("8", "lig maçı", CREAM), ("9", "gol"), ("62'", "dakikada bir gol")])],
         say="Sadece sekiz lig maçında dokuz gol attı. Ortalama her altmış-iki dakikada bir.",
         show="Sadece 8 lig maçında 9 gol attı. Ortalama her 62 dakikada bir.", hl=["62"]),
    dict(kicker="3 Kasım", title=("Dizinden", "ameliyat"),
         blocks=[dict(type="list", items=["3 Kasım: sol diz sakatlığı", "Artroskopik ameliyat", "Ocakta dönüş bekleniyor"])],
         say="Üç Kasım'da sol dizinden sakatlandı ve ameliyat oldu. Haberlere göre Ocak'ta dönmesi bekleniyor.",
         show="3 Kasım'da sol dizinden sakatlandı ve ameliyat oldu. Haberlere göre Ocak'ta dönmesi bekleniyor.",
         hl=["ameliyat"]),
    dict(kicker="Osimhen'li 8 maç", title=("7 galibiyet,", "1 beraberlik"),
         blocks=[dict(type="cards", items=[("7", "galibiyet"), ("1", "beraberlik", CREAM), ("22", "gol")])],
         say="Osimhen'in oynadığı sekiz maçta Galatasaray hiç kaybetmedi: yedi galibiyet, bir beraberlik, yirmi-iki gol.",
         show="Osimhen'in oynadığı 8 maçta Galatasaray hiç kaybetmedi: 7 galibiyet, 1 beraberlik, 22 gol.",
         hl=["kaybetmedi:"]),
    dict(kicker="Puan karşılaştırması", title=("Onunla 22,", "onsuz 17 puan"),
         blocks=[dict(type="bars", max=24, items=[("Osimhen'li 8 maç", 22, "Galatasaray"), ("Osimhen'siz 8 maç", 17)])],
         say="Onsuz sekiz maçta on-yedi puan, on-altı gol ve sezonun tek yenilgisi geldi.",
         show="Onsuz 8 maçta 17 puan, 16 gol ve sezonun tek yenilgisi geldi.", hl=["17"]),
    dict(kicker="Zirve yarışı", title=("Osimhen'siz de", "lider"), cta=True,
         blocks=[dict(type="vs", left=dict(team="Galatasaray", big="39", sub="puan"), right=dict(team="Beşiktaş", big="35", sub="puan"))],
         say="Yine de Galatasaray dört puan farkla lider. Sence Osimhen dönünce fark açılır mı? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Yine de Galatasaray 4 puan farkla lider. Sence Osimhen dönünce fark açılır mı? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
