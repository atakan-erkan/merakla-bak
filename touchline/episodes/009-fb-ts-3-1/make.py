# 009 – Fenerbahçe 3-1 Trabzonspor (13 Aralık 2026, 15. hafta): TS'nin 9 maçlık galibiyet serisi Kadıköy'de bitti
# Kaynaklar:
#  Fanatik (13.12.2026) "(ÖZET) Kadıköy'de seri sonu! ... Fenerbahçe - Trabzonspor maç sonucu 3-1": 15. hafta, Chobani Stadyumu,
#    hakem Abdullah Buğra Taşkınsoy; İY 1-1; 10' Salah (Ederson'un hatalı çıkışı, Ozan Tufan'ın pası), 44' Skriniar kafa
#    (Greenwood korneri), 46' Muriqi (Archie Brown'ın pası), 51' Greenwood; 29' Muriqi'nin penaltısını Onana kurtardı;
#    FB bu sezon 5 penaltıdan 4'ünü kaçırdı; TS'nin ligdeki 9 maçlık galibiyet serisi bitti; FB 27, TS 34 puan.
#  Bold Medya (14.12.2026) "Kadıköy'de muhteşem geri dönüş: Fenerbahçe 3-1 kazandı": aynı golcüler/dakikalar; penaltı VAR
#    sonrası verildi, Onana kurtardı; FB ligde 5 penaltıdan yalnız 1'ini gole çevirdi; Reis yönetiminde 9 maçlık seri,
#    Reis'in ligdeki ilk yenilgisi; TS 7 dakikada 3 gol yedi; GS 38 puanla lider, TS 34, FB 27.
#  Sporx canlı anlatım (13.12.2026): FB 3-1 TS, goller 10' Salah, 44' Skriniar, 46' Muriqi, 51' Greenwood; 29' Muriqi penaltı kaçırdı.
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

WHITE = (233, 233, 220)
SCENES = [
    dict(kicker="Süper Lig · 15. hafta", title=("Seri", "Kadıköy'de bitti"),
         blocks=[dict(type="vs", left=dict(team="Fenerbahçe", big="3", sub="Fenerbahçe"), right=dict(team="Trabzonspor", big="1", sub="Trabzonspor"))],
         say="Trabzonspor'un dokuz maçlık serisi, yedi dakikada gelen üç golle bitti.",
         show="Trabzonspor'un 9 maçlık serisi, 7 dakikada gelen 3 golle bitti.", hl=["9", "3"]),
    dict(kicker="Fenerbahçe 3-1 Trabzonspor", title=("Önce", "Trabzonspor"),
         blocks=[dict(type="list", items=["10' Salah · 0-1", "29' Muriqi · penaltı", "Onana kurtardı"])],
         say="Salah onuncu dakikada Ederson'un hatasını affetmedi. Yirmi-dokuzda Muriçi penaltıdan atamadı, Onana kurtardı.",
         show="Salah 10. dakikada Ederson'un hatasını affetmedi. 29'da Muriqi penaltıdan atamadı, Onana kurtardı.",
         hl=["Salah", "Onana"]),
    dict(kicker="44' – 51'", title=("7 dakikada", "geri dönüş"),
         blocks=[dict(type="list", items=["44' Skriniar · 1-1", "46' Muriqi · 2-1", "51' Greenwood · 3-1"])],
         say="Kırk-dörtte Şkriniar kafayla eşitledi, kırk-altıda Muriçi öne geçirdi, elli-birde Grinvud farkı ikiye çıkardı.",
         show="44'te Skriniar kafayla eşitledi, 46'da Muriqi öne geçirdi, 51'de Greenwood farkı ikiye çıkardı.",
         hl=["Skriniar", "Muriqi", "Greenwood"]),
    dict(kicker="Penaltı kabusu", title=("5 penaltı", "1 gol"),
         blocks=[dict(type="cards", items=[("5", "penaltı"), ("1", "gol"), ("4", "kaçan", WHITE)])],
         say="Fenerbahçe bu sezon ligde beş penaltı kullandı, sadece birini gole çevirebildi.",
         show="Fenerbahçe bu sezon ligde 5 penaltı kullandı, sadece birini gole çevirebildi.",
         hl=["5", "birini"]),
    dict(kicker="Süper Lig · puan durumu", title=("Fark", "hâlâ dört"),
         blocks=[dict(type="bars", max=38, items=[("Galatasaray", 38, "Galatasaray"), ("Trabzonspor", 34, "Trabzonspor"), ("Fenerbahçe", 27, "Fenerbahçe")])],
         say="Galatasaray otuz-sekiz puanla lider, Trabzonspor otuz-dörtte kaldı. Fenerbahçe yirmi-yedi puana yükseldi.",
         show="Galatasaray 38 puanla lider, Trabzonspor 34'te kaldı. Fenerbahçe 27 puana yükseldi.",
         hl=["38", "34'te"]),
    dict(kicker="Senin yorumun?", title=("Yarış", "kopar mı?"), cta=True,
         blocks=[dict(type="bignum", value="?", label="Trabzonspor zirve yarışında kalır mı?")],
         say="Sence bu yenilgi Trabzonspor'u zirve yarışından koparır mı? Yorumlara yaz, Touchline Vault'u takip et.",
         show="Sence bu yenilgi Trabzonspor'u zirve yarışından koparır mı? Yorumlara yaz, Touchline Vault'u takip et.",
         hl=["Yorumlara"]),
]

if __name__ == "__main__":
    run(SCENES)
