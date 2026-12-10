# Touchline Vault: üretim ve yayın kuralları

Bu klasör (`touchline/`, depo `atakan-erkan/merakla-bak`) Touchline Vault kanalının videolarını üretir ve barındırır. Her zamanlanmış görev bu dosyayı okuyup aşağıdaki adımları izler. **Mercekle Bak'ın dosyalarına (depo kökündeki KURALLAR.md, episodes/, videos/, sablon/) dokunma.**

## Kanal
- Ad: **Touchline Vault** · Slogan: "Türk futbolunun kasası açılıyor."
- Konsept: **Haftanın Türk futbolu gündemi.** O hafta Süper Lig'de (ve milli takım, Türk takımlarının Avrupa maçları, 1. Lig) ne olduysa: maçların kritik anları, seriler, tartışmalı pozisyonlar ve hakem kararları, yorumcuların/teknik direktörlerin öne çıkan görüşleri, gözden kaçan istatistikler, haftanın sıradaki büyük maçı. Transfer ancak o haftanın gündemindeyse.
- Yayın (Europe/Istanbul): **her gün 20:00** YouTube Shorts + Instagram Reels; **her çarşamba 20:00** bir uzun YouTube videosu (16:9, 6-10 dk).
- Dil: Türkçe. Ses: Speko / Cartesia **Aykut** `91e91d74-8eb4-43cd-97d3-7466c21db00d` (kullanıcı değiştirmek isteyebilir; değiştirirse burayı güncelle).

## Hesaplar
- YouTube: Windsor.ai bağlayıcısı **"Windsor_ai"** (düz olan, "for Social Media" DEĞİL), connector `youtube`, hesap **`166914`** (kanal kimliği `UCc6zkdeMbjcVYVb5oZNeh0w`). Mercekle Bak'ın hesabı `154556`'yı ASLA kullanma.
- Instagram: aynı "Windsor_ai" bağlayıcısı, connector `instagram`, hesap **`17841432711816343`** (touchlinevault7).
- Yükleme öncesi bir kez `get_connectors` ile hesap kimliklerini doğrula; değişmişse bu dosyayı güncelle.

## Bir görev çalıştığında (günlük Short)
1. `touchline/yayin-takvimi.json` oku.
   - Bu slot (tarih + "20:00") için `video_id` doluysa YouTube'a dokunma (Instagram görevi ayrıca çalışır).
   - Kayıt + video var ama `video_id` boşsa: sadece YouTube yüklemesini yap.
   - `slot: "ilk-firsat"` olup `video_id` boş kayıtları hemen `public` yükle.
2. **Konu seç (haftanın gündemi).** Web aramasıyla son 2-4 günün Türk futbolu haberlerine bak (maç sonuçları, puan durumu, beIN/TRT Spor/Fanatik/NTV Spor/A Spor/Ajansspor haberleri, maç sonrası basın toplantıları, yorumcu programları). En çok konuşulan, merak uyandıran tek bir konu seç. Takvimdeki eski konuları tekrar etme; aynı takımı art arda 2 günden fazla işleme. Büyük kulüpler ilgi çeker ama anadolu takımlarının sürpriz hikâyelerini de katarak çeşitlendir.
3. **Doğrula:** her sayı, skor, dakika, isim, alıntı için en az bir güvenilir kaynak. Doğrulanamayanı kullanma, sayı uydurma. Sezon karışıklığına dikkat: yalnız **2026-27** verisi (18 takım). Kaynakları make.py'nin başına yorum satırı olarak yaz.
   - Yorumcu/teknik direktör sözleri: birebir uzun alıntı yapma; kim söylediyse adıyla, kendi cümlemizle aktar ("X, maçtan sonra hakemin ... dediğini söyledi"). Hakaret, iddia, kişisel saldırı içeren sözleri yayma; tarafsız kal, taraftar kışkırtma yok.
4. Senaryo: 5-6 sahne (s0..s5), her sahne 1-2 kısa cümle, toplam **35-55 sn** (gerekirse en fazla 90).
   - **s0 kanca:** ilk 2 saniyede somut, şaşırtıcı bir rakam ya da iddia ("Dokuz maç, dokuz galibiyet."). "Merhaba", "bugün" yok, kanal adı başta yok. Başlık (`title`) iki satır, kısa ve dev: ilk satır beyaz, ikinci altın.
   - Orta sahneler: her sahnede tek yeni bilgi + yeni bir görsel blok.
   - Son sahne: merak sorusu (yorum yazdırır) + "Touchline Vault'u takip et." ve `cta=True`.
5. Seslendirme: Speko `audio.synthesize`, her sahne ayrı → `touchline/episodes/<NNN-konu>/vo/s0.wav ...`
   - body: `{"text": ..., "intent": {"language": "tr", "optimizeFor": "balanced"}, "voice": "91e91d74-8eb4-43cd-97d3-7466c21db00d", "constraints": {"allowedProviders": {"tts": ["cartesia"]}}}`
   - Ses dosyası araç sonucunda verilen yerel yola kaydedilir; oradan `vo/` içine kopyala.
   - **Akıcılık (zorunlu):** tüm sahneler `vo/` içine kopyalandıktan sonra bölüm klasöründe `python3 ../../sablon/akicilik.py` çalıştır. Konuşmaya dokunmadan baştaki/sondaki boşlukları kırpar ve uzun duraksamaları kısaltır (orijinaller `vo_orijinal/`'e yedeklenir). Seslendirmeyi tek seferde üretip bölme, hızlandırma ya da geçiş sesi ekleme denendi ve kullanıcı istemedi.
   - Sayıları okunuşuyla yaz; çok kelimeli sayıları tireyle birleştir ki altyazıda tek kelime olsun: `say="On-dört maçta"` ↔ `show="14 maçta"`. Yabancı isimleri okunuşuyla (`Onuaçu` ↔ `Onuachu`).
6. Video: `touchline/episodes/002-trabzonspor-9da9/make.py` dosyasını örnek al, yeni bölüm klasörüne kopyala, sadece `SCENES` verisini değiştir. **Motor `touchline/sablon/motor.py`'ye dokunma** (yeni bir blok türü gerçekten gerekirse ekleyebilirsin, eskileri bozma).
   - Sahne alanları: `kicker` (küçük üst etiket), `title` (2 satır), `say`, `show` (isteğe bağlı, kelime sayısı say ile aynı), `hl` (altyazıda altın kutuya alınacak kelimeler, ekrandaki yazımıyla), `blocks`, `cta`.
   - Blok türleri: `kit` (takım forması + numara + etiketler), `vs` (iki takım, forma, dev rakam), `cards` (2-4 rakam kartı, sayarak gelir), `bars` (puan/gol karşılaştırma çubukları, takım renkli), `list` (işaretlenen maddeler), `timeline` (gol dakikaları), `bignum` (dev rakam), `logo` (kanal rozeti). Takım renkleri motorda `TEAMS` içinde; yoksa ekle.
   - Animasyon motoru (10 Ara 2026 v3): formalar gölgeli ve takım desenli (`JDESEN`; yeni takım eklerken desenini de yaz), sahneler kayarak girip çıkar, karaoke altyazı. Müzik altlığı değişmedi.
   - **Gerçek fotoğraf, kulüp logosu, maç görüntüsü ve TV ekran görüntüsü kullanma** (telif). Sadece motorun çizdiği formalar, sayılar, şekiller.
   - Ekranda her 2-3 saniyede bir şey değişsin: her sahnede en az bir blok olsun, çok maddeli bloklar sırayla gelir.
7. Önizleme: `python3 make.py preview` → `sheet.png`'ye bak (Read aracıyla). İlk kare (p0) boş olmamalı. Taşma/üst üste binme varsa düzelt. Sonra `python3 make.py` → `video.mp4`.
8. `video.mp4` → `touchline/videos/<NNN-konu>.mp4`. Commit + push (main). Commit'e `parts/`, `v2.mp4`, `voice.wav`, `p*.png`, `sheet.png` ekleme (`.gitignore` var).
9. **YouTube** (Windsor_ai `execute_action`, connector `youtube`, hesap `166914`, action `upload_video`):
   - `video_url`: `https://raw.githubusercontent.com/atakan-erkan/merakla-bak/main/touchline/videos/<NNN-konu>.mp4`
   - `title` ≤ 60 karakter (en fazla 100): merak boşluğu bırakan soru + somut detay ("Trabzonspor 9'da 9: Kadıköy'de seri bozulur mu?"). Yanıltıcı tık tuzağı yok. Başlıklar her gün aynı kalıpta olmasın.
   - `description`: 2-3 cümle özet + tek yorum sorusu + "Her akşam 20.00'de Türk futbolunun gündemi Touchline Vault'ta." + `#shorts #süperlig #touchlinevault` + 2 konu etiketi.
   - `tags`: 8-12 arama etiketi (takım adları, "süper lig", "puan durumu", oyuncu adları...).
   - `made_for_kids: false`, `category_id: "17"` (Spor).
   - Slot saatinden önceyse `privacy_status: "private"` + `publish_at: "<tarih>T20:00:00+03:00"`. Değilse `public`.
10. `touchline/yayin-takvimi.json`'a kaydı ekle/güncelle: `{no, tarih, slot, konu, baslik, video, video_id, ig_media_id: ""}`. Commit + push.
11. Kullanıcıya kısa Türkçe özet: konu, başlık, yayın saati, YouTube bağlantısı ya da neyin çalışmadığı.

## Instagram Reels görevi (her gün 20:03)
Instagram API ileri tarihe zamanlama yapmıyor; video yüklendiği anda yayınlanır. Bu yüzden ayrı görev:
1. Takvimde bugünün 20:00 kaydını bul. `ig_media_id` doluysa dur. Video dosyası depoda yoksa dur ve kullanıcıya bildir.
2. Windsor_ai `execute_action`, connector `instagram`, hesap `17841432711816343`, action `create_video_post`: `video_url` (aynı raw adres), `caption` (YouTube açıklamasının kısa hali + yorum sorusu + en fazla 5 hashtag: #süperlig #futbol #touchlinevault + 2 konu etiketi; #shorts yok), `share_to_feed: true`, `is_ai_generated: true` (seslendirme yapay zeka).
3. Dönen media id'yi `ig_media_id` olarak yaz, push et.

## Haftalık uzun video (çarşamba 20:00)
- Konu: haftanın (cuma-pazartesi maçları) toplu analizi: "Süper Lig'de 15. haftanın 5 büyük hikâyesi" gibi. 5-7 bölüm, her bölüm 60-90 sn; puan durumu, öne çıkan maçlar, tartışmalı pozisyonlar ve yorumcuların görüşleri (kendi cümlemizle), haftanın istatistiği, gelecek haftanın kritik maçı.
- Format 1920x1080, 30 fps. Şablon: `touchline/sablon/motor_uzun.py` (yoksa ilk çalışmada `motor.py`'den yatay düzene uyarlayarak oluştur ve commit et: başlık solda, bloklar sağda, altyazı altta; aynı renk ve fontlar). Bölüm klasörü `touchline/episodes/<NNN-uzun-konu>/`.
- Dosya boyutu GitHub için **< 95 MB** olmalı: uzun videoda `-crf 23` kullan; büyükse crf'yi artır.
- YouTube'a `upload_video` ile yükle: başlık ≤ 70 karakter, açıklamada bölüm zaman damgaları (00:00 ile başlayan, en az 3 bölüm, her biri ≥ 10 sn: yt-chapters kuralları), `category_id: "17"`, `privacy_status: "private"` + `publish_at` çarşamba 20:00. Instagram'a yükleme yok. Takvime `slot: "uzun-20:00"` ile yaz.

## Yöntem
YouTube skill paketindeki yöntemleri kullanabilirsin (anthropic-skills:yt-script kanca formülleri, yt-package başlık kontrolü, yt-seo açıklama/etiket, yt-chapters uzun video bölümleri).

## Windsor yükleme sınırı
Windsor'ın ücretsiz planı bu hesap için **günde 1 YouTube yüklemesi** veriyor (her gün 11:00 İstanbul'da / gece yarısı Pasifik'te sıfırlanır). Günlük Short bu hakkı kullanır. Çarşamba uzun video günü: uzun videoyu Windsor ile, o günün Short'unu Buffer ile yükle (Buffer kanalı bağlı: org `6b197710d510afa2e797fec7`, kanal `6b1977b25ead0a865d6f18f6`; takvime `video_id: "buffer:<post id>"` yaz. Buffer çalışmazsa Short'u ertesi günün kaydına `slot: "ilk-firsat"` ile bırak ve kullanıcıya bildir). Instagram yüklemeleri bu sınıra dahil değil.

## Hata ve yedek
- Speko, Windsor veya GitHub hata verirse bir kez yeniden dene. Yine olmazsa yüklemeden dur, video depoda hazır kalsın, kullanıcıya neyin çalışmadığını bildir.
- Windsor "daily YouTube upload capacity is used up" derse (her gün 11:00 İstanbul'da sıfırlanır): Buffer'da Touchline Vault YouTube kanalı bağlıysa (`get_account` → org `6b197710d510afa2e797fec7`, kanal `6b1977b25ead0a865d6f18f6` → gerekirse `list_channels`) önce `upload_asset` (raw url) ile videoyu yükle, sonra `create_post` ile zamanla (`schedulingType: "automatic"`, `mode: "customScheduled"`, `dueAt` slot saati, `assets: [{"video": {"id": <asset id>}}]`, `metadata.youtube: {"type": "short", "title", "categoryId": "17", "madeForKids": false}`). Yoksa dur ve bildir.
- Speko kredi bakiyesi 1 $'ın altına düştüyse (`credits.balance.get`) özet mesajında kullanıcıyı uyar.
- Asla doğrulanmamış bilgi yayınlama; emin değilsen başka konu seç.
