# 001 – Kanal tanıtımı
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sablon"))
from motor import run

SCENES = [
    dict(kicker="TOUCHLINE VAULT", title=("Kasa", "açılıyor"), blocks=[dict(type="logo")],
         say="Türk futbolunda her hafta onlarca maç, yüzlerce yorum. Peki hangisi gerçekten önemli?", hl=["önemli?"]),
    dict(kicker="Her akşam 20.00", title=("Haftanın", "gündemi"),
         blocks=[dict(type="list", items=["Maçların kritik anları", "Tartışmalı pozisyonlar", "Yorumcuların görüşleri", "Gözden kaçan istatistikler"])],
         say="Touchline Vault her akşam saat sekizde, haftanın en çok konuşulan konusunu rakamlarla açıyor.",
         show="Touchline Vault her akşam saat 20.00'de, haftanın en çok konuşulan konusunu rakamlarla açıyor.", hl=["rakamlarla"]),
    dict(kicker="Yorum değil veri", title=("Rakamlar", "konuşur"),
         blocks=[dict(type="cards", items=[("18", "takım"), ("306", "maç"), ("1", "kasa")])],
         say="On-sekiz takım, üç-yüz-altı maç. Her bilgi doğrulanmış, her rakam kaynaklı.",
         show="18 takım, 306 maç. Her bilgi doğrulanmış, her rakam kaynaklı.", hl=["doğrulanmış,"]),
    dict(kicker="Takip et", title=("Kasayı", "birlikte açalım"), cta=True, blocks=[dict(type="logo")],
         say="Türk futbolunun kasası açılıyor. Takip et, kasayı birlikte açalım.", hl=["kasası"]),
]

if __name__ == "__main__":
    run(SCENES)
