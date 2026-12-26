# Mercekle Bak: günlük Shorts üretim kuralları

Bu depo "Mercekle Bak" YouTube kanalının videolarını üretir ve barındırır. Her zamanlanmış görev bu dosyayı okuyup aşağıdaki adımları izler.

## Kanal
- Ad: **Mercekle Bak** · Slogan: "Merak ettiğin her şey, yakından."
- Dil: Türkçe. Konu: genel bilgi (bilim, tarih, doğa, uzay, gündelik hayat, insan bedeni, hayvanlar...).
- Yayın: günde **1 video**, her gün 20:00 (Europe/Istanbul), aynı video hem YouTube Shorts hem Instagram Reels'te. (7 Aralık 2026'ya kadar YouTube'da 12:30 ve 20:00 olmak üzere günde 2 videoydu.)
- İki ayrı zamanlanmış görev var: **üretim görevi** (öğleden sonra; videoyu üretir, YouTube'a 20:00'ye zamanlar) ve **Instagram görevi** (20:00 civarı; aynı videoyu Reels olarak paylaşır, çünkü Instagram ileri tarihli gönderiye izin vermiyor). Her görev aşağıda kendi bölümünü uygular.
- Format: dikey 1080x1920, 30 fps, 25-45 saniye, yüzsüz animasyon + seslendirme.
- **23 Aralık 2026'dan itibaren her video "deneyim" (`deneyim`) formatında, 3B v4 motoruyla** (aşağıdaki "Deneyim formatı (v4)" bölümü). O bölüm, "Üretim görevi çalıştığında" 2., 4., 5., 6. ve 7. adımların ve "Hikâye döngüsü" bölümünün **yerine geçer**; çelişirse o bölüm geçerlidir. Bilgi doğrulama, yükleme, takvim ve Instagram adımları aynen sürer.
- 13-22 Aralık 2026 arasında `hikaye` formatı kullanıldı. Eski dönen formatlar (`neden`, `bilmiyordun`, `karsilastirma`, `tahmin`) artık kullanılmıyor; arşiv olarak duruyor.

## Deneyim formatı (v4) — 23 Aralık 2026'dan itibaren
Referans bölüm: `episodes/023-degisim-korlugu/v4/`. Kullanıcı bu videoyu beğendi; yeni videolar bu görünüm ve kalitede olmalı.

**Fikir: hikâyenin kahramanı izleyicidir.** Video bir bilgiyi anlatmakla kalmaz, onu izleyiciye videonun içinde yaşatır.
1. **Neden başlar:** ilk cümle izleyiciye "sen" diye seslenir ve yarı emin olduğu bir şeyi sorar ("fark ederdin, değil mi?") ya da tek kişinin tek tuhaf hareketini gösterir. İlk saniyede ekranda beklenmedik bir hareket olur. "Bir grup mahsur kaldı, kurtulacaklar mı?" kalıbı kullanılmaz (Reels'te en çok geçilen kalıp).
2. **Neden sonuna kadar izler:** cevap baştan tahmin edilemez; ortada gerçek bir deney/olay, sonra dönüp "peki ya sen?" sürprizi gelir.
3. **Neden tekrar izler:** sonda dürüst bir sebep kalır (saklı bir ayrıntı, kaçırılan bir şey, yeniden denenecek bir test). Vaat edilen şey videoda gerçekten ve görünür biçimde bulunmalı; ekranda olmayan bir şey için "bul" denmez.
4. **Tek çağrı:** yalnızca hikâyeye özel yorum çağrısı; "takip et, beğen" sesli söylenmez.

**Konu sırası (her gün farklı tür, art arda aynı numara yok; 023'teki "5 şey değişti" numarasını en az iki hafta tekrar etme):**
- Hafıza yanılması: gösterilen listede hiç olmayan bir kelimeyi hatırlatma (DRM deneyi).
- Hangisi uzun/büyük/koyu: izleyici seçer, sonra ölçü gelir, yanılsama bozulur.
- Say bakalım: izleyici bir şeyi sayarken arkadan tuhaf bir şey geçer.
- Tek kişi, tek tuhaf karar: gerçek, doğrulanmış olay.
- Bedenin/beynin şu anda yaptığı bir şeyi fark ettirme, tahmin ve olasılık oyunları.
Yanılsama ve testler videoda gerçekten çalışmalı: ölçüleri koddan hesapla, önizlemede kontrol et.

**Gizli öğe kuralı (026'dan ders: izleyiciler ayı için "çok belli" yazdı):** gizli öğe izleyiciyi gerçekten şaşırtmalı.
- Öğe, izleyiciye boş vermesi söylenen grupla aynı renk tonunda olsun; ortada durmasın, oyuncuların arkasından geçsin ve izleyicinin en meşgul olduğu anda görünsün. Yine de başa dönüp bakınca açıkça bulunabilmeli.
- Göreni de kazan: "görmedin" varsayımıyla konuşma; fark edeni öven kısa bir satır ekle (ör. "Gördüysen tebrikler, gerçek deneyde yaklaşık yarısı kaçırdı."). Oran yalnızca doğrulanmış kaynaktan gelsin.
- Sondaki tek kelimeyle cevaplanabilen yorum sorusunu koru ("elinde ne vardı?" çok yorum getirdi).

**Senaryo:** 30-36 sn, 80-95 kelime, 6-7 kısa sahne, sahne başına en fazla 2 cümle. "Akıcı anlatım" maddeleri aynen geçerli. Açıklama, başlık ve Instagram metni saklı cevabı vermez.

**Seslendirme:** tek parça.
- Önce ElevenLabs dene: `{"text": ..., "intent": {"language": "tr", "optimizeFor": "balanced"}, "voice": "reysXkJLMibjniIpXDCq", "constraints": {"allowedProviders": {"tts": ["elevenlabs"]}}}` (ses: Ercüment, Turkish Storyteller).
- 402 dönerse (Speko hesabına ilk yükleme yapılmamış) yeniden deneme; cartesia/Emre ile seslendir ("Üretim görevi çalıştığında" 5. adımındaki gövde) ve kullanıcı özetinde "ElevenLabs hâlâ kapalı" de.
- Ses `vo_raw.wav`, yazıya dökme yanıtı (`words` dizisiyle) `transcript.json` olarak kaydedilir. Kelime sayısı `prep.py` içindeki `SHOW` ile aynı olmalı.

**Video:** `sablon/v4/` içeriğini `episodes/<NNN-konu>/v4/` içine kopyala.
- `engine.js` (WebGL2 motoru: gölge, SSAO, alan derinliği), `kit.js` (`person`, `map3`, `conifer`, `bike`, `lamp`, `bench`, `pet`, altyazı, `txt`, `pill`, `ring`), `render.js`, `mix.sh`: dokunma. Yeni eşya gerekiyorsa `scene.js`'e yaz; genel işe yarıyorsa kite de ekle.
- `scene.js`: bölüme özel dünya, karakterler, `K` (zaman noktaları), `shot(t)` (çekimler ve kamera), `overlay(t)`. Baştan yaz; 023'teki kampüsü her gün aynen kullanma, mekân, renk ve karakterler değişsin. Her zaman `at('kelime', sahne)` ile sese bağla.
- `prep.py`: `SHOW` metni, `q0/q1/q2` müzik anları ve efekt satırlarını konuya göre değiştir.
- Çekimler: 3-6 saniyede bir yeni kamera açısı, konuşan/tepki veren karakterler, her an hareket. Altyazı y=1405; önemli şeyler y 200-1330 arasında kalsın.
- Döngü: son kare ilk karenin dünyasına döner. Süreyle biriken hareket (saat ibresi, bulut) başta ve sonda aynı yerde olmalı.
- Çalıştır: `python3 prep.py` → `node render.js preview <klasör> 0.1 2 4 ...` (en az 15 kare; ilk kare, her çekim, çekim geçişleri) → kusurları düzelt → `node render.js 0 2` ve `node render.js 1 2` arka planda birlikte (toplam ~17 dk; komutlar 10 dakikada kesildiği için bekleyerek kontrol et) → `sh mix.sh` → `video_v4.mp4`. Bitmiş videodan kare dizisi çıkarıp bir kez daha bak.
- Video `videos/<NNN-konu>.mp4` olarak kopyalanır (95 MB altında).

**Zaman payı:** görev 15:10'da başlar. 18:30'a kadar v4 videosu bitmiyorsa sahneyi sadeleştir; yarım ya da hatalı video yükleme, kullanıcıya bildir.

## Üretim görevi çalıştığında
1. `yayin-takvimi.json` dosyasını oku.
   - Bu slot (tarih + saat) için `video_id` dolu bir kayıt varsa hiçbir şey yapma ve dur.
   - Bu slot için kayıt var, video dosyası var ama `video_id` boşsa: yeni video üretme, sadece 9. adımdaki yüklemeyi yap.
   - `slot` değeri `"ilk-firsat"` olan ve `video_id` boş kayıtları da bu çalışmada hemen `public` olarak yükle.
   - Kayıtta `aciklama` alanı varsa YouTube açıklaması olarak onu aynen kullan (başlık için `baslik`).
2. **Format ve konu seç.**
   - Format her gün `hikaye` (aşağıdaki "Hikâye döngüsü" bölümü). Kayda `format: "hikaye"` yaz.
   - Konu: **gerçek, doğrulanabilir bir hikâye**; tutulacak bir karakteri, kaybedilecek bir şeyi ve şaşırtıcı bir dönüşü olan olay (hayatta kalma, keşif, bilim buluşu, tarih, doğa, hayvanlar, uzay...). Takvimdeki eski konuları tekrar etme; alanı her gün değiştir (dün tarih/keşif ise bugün bilim ya da hayvanlar gibi).
3. **Bilgiyi doğrula:** her sayı ve iddia için web araması yap, en az bir güvenilir kaynakla doğrula. Doğrulanamayan iddiayı kullanma. Sayı uydurma.
4. Senaryo: 5 sahne (s0-s4), toplam 28-40 sn, "Hikâye döngüsü" bölümündeki 4 adımı izler:
   - **s0 (risk kancası):** Karakter + tehlike ilk cümlede ("28 adam, Antarktika'da buzların ortasında mahsur kaldı."). İlk virgüle/noktaya kadar olan ilk 2-4 kelime tek başına merak uyandırmalı, çünkü ilk karede altyazı olarak yalnız onlar görünür. "Merhaba", "bugün", kanal adı yok. Ekranın üstünde sabit duracak `hook` = hikâyenin büyük sorusu (en fazla 2 satır, ör. "28 kişi\nkurtulabilecek mi?").
   - **s1 (aciliyet):** Ne kadar kötü olduğunu somut bir sayı/zaman/mesafeyle göster (yıl, km, gün).
   - **s2 (büyük soru):** Karakterin tek umudu / hamlesi, sonunda açık soru ("Başaracak mı?"). Ekranda bir merak göstergesi (titreşen ibre, geri sayım vb.).
   - **s3 (ters köşe):** İzleyiciyi A'ya hazırla, B'yi göster ("adaya vardılar ama yanlış taraftaydılar"). Sahnenin sonunda ekranda sessiz bir beğeni hatırlatması (kalp + "Beğen") çıksın; sesli söylenmez.
   - **s4 (kapanış + yeniden kanca + çağrı):** (1) merakı kapatan sonuç, (2) hemen yeni bir merak açan kısa "Peki ya ...?" sorusu ve cevabı (şaşırtıcı bir son bilgi), (3) çağrı: "Takip et, beğen ve yorumlara yaz: <hikâyeye özel kısa soru>?" (ör. "sen o filikaya biner miydin?"). Son kare açılış karesine döner; video başa döndüğünde hikâye yeniden başlıyormuş gibi akmalı.
   - Yorum çağrısında "şu kelimeyi yaz, sana mesaj gelsin" gibi otomatik mesaj vaadi YOK (böyle bir otomasyonumuz yok).
   - **Akıcı anlatım (14 Aralık 2026'dan itibaren zorunlu):** Metin, birine hikâye anlatır gibi akmalı; başlık/telgraf dili yok.
     - Yarım cümle ve tek başına duran parça YOK: "Yıl 1970." ya da "Çözüm: poşet, karton ve bant." gibi kopuk parçalar yerine bağlaçla bağla ("Yıl 1970'ti ve...", "Mühendisler poşet, karton ve bantla çözüm buldu.").
     - Her cümlenin öznesi ve neden-sonuç bağı açık olsun: kim, neyi, neden yaptı. "Küçük araç", "o filtreler" gibi belirsiz göndermeler yerine adını koy ("Ay iniş aracı", "ana gemiden aldıkları filtreler").
     - Sahneler arası çelişki yok (bir sahnede "oksijen azalıyordu", sonrakinde açıklamasız "oksijen yetti" deme; geçişi açıkla).
     - "Peki ya ...?" yeniden kancası, hikâyede daha önce kurulmuş ya da kendi içinde anlaşılır bir şeyi sormalı ("Peki ya bilmediğin detay?"); havada kalan "Peki ya rekor?" gibi sorular yok.
     - Nokta sayısını azalt: her nokta, motorun kırptığı bir duraksama demek. Kısa cümleleri virgül/"ve"/"ama" ile birleştir; bir sahnede en fazla 2 cümle.
     - Hız dengeli olsun: her sahne yaklaşık 2,5-2,9 kelime/sn; kapanış sahnesini sıkıştırma. Toplam say metni yaklaşık 90-100 kelime (~36-38 sn).
     - Seslendirmeden önce metni sesli okur gibi kontrol et; birleşik sayıların yazımını doğrula ("ellialtı", "elliatlı" değil).
     - Transkripsiyonda kelimeler doğru ama cümle kulağa anlamsız geliyorsa yine yeniden yaz ve yeniden seslendir.
5. Seslendirme (v3, **tek parça**): 5 sahnenin `say` metinlerini boşlukla birleştirip Speko `audio.synthesize` ile **tek seferde** seslendir (sahne başına ayrı dosya YOK; ayrı dosyalar sesi kesik kesik yapar). Sonuç dosyasındaki base64 sesi `episodes/<NNN-konu>/v3/vo_raw.wav` olarak kaydet.
   - body: `{"text": ..., "intent": {"language": "tr", "optimizeFor": "balanced"}, "voice": "39f753ef-b0eb-41cd-aa53-2f3c284f948f", "constraints": {"allowedProviders": {"tts": ["cartesia"]}}}` (ses: Emre)
   - Sayıları ve kısaltmaları okunduğu gibi yaz ("pH" → "pe ha", "%17" → "yüzde on yedi"). Bitişik yazılan sayılar ("dörtyüz") tek kelime sayılır, `show`'daki "400" ile eşleşir.
   - Kelime zamanları: sonucun indirme bağlantısını Speko `audio.transcribe` (`language: "tr"`, `word_timestamps: true`) ile yazıya dök ve `v3/transcript.json` olarak `{"words": [{"text", "start_ms", "end_ms"}, ...]}` biçiminde kaydet. Kelime sayısı `say` metinlerinin toplamıyla **birebir** aynı olmalı: transkripsiyon iki kelimeyi birleştirmişse ("milyar ile" → "milyarla") süreyi bölerek ayır, saçma zaman varsa (başlangıcı önceki kelimeden geride) düzelt. Seste yanlış okunan kelime varsa o metni düzeltip yeniden seslendir.
6. Video (v3 motoru, tarayıcıda canvas render): `sablon/v3/` içindeki `prep.py`, `scene.html`, `render.js` dosyalarını `episodes/<NNN-konu>/v3/` içine kopyala. Örnek bölüm: `episodes/013-shackleton-hikaye/v3/` (hikâye formatının referansı). Yalnızca şu yerleri değiştir:
   - Döngü: `prep.py` baştaki ve sondaki sessizliği kırpar (LEAD = TAIL = 0); video son kelimeden hemen sonra biter ve başa dönünce ilk kelime hemen başlar. Bunları büyütme.
   - `prep.py` → `SCENES` (art, tag, hook, say, show, cta; kurallar aynı: `show` ile `say` kelime sayısı eşit, s0'a `hook`, s4'e `cta=True`) ve dosya sonundaki `pop(...)` efekt anlarını (önemli sayının/rozetin söylendiği kelimeler) konuya göre ayarla.
   - `scene.html` → "bu bölüme özel" yardımcı çizimler ve `const ART = {...}` içindeki sahne fonksiyonları (adları `SCENES`'teki `art` ile aynı). Zamanlamayı `wordT('kelime', sahne, 't0'|'t1')` ile sese bağla: sayaç, rozet, geçiş tam o kelime söylenirken olsun. Çizim alanı y 960-1800. Gradyan, ışıma (`shadowBlur`), `back()` ile yaylanan giriş, sürekli hafif hareket kullan; statik kare yok. Son sahnenin sonunda açılış karesini geri getiren döngü köprüsü olsun.
   - Arka plan, altyazı, ilerleme çubuğu, etiket/hook çizimi, `render()` ve `render.js` motorudur; dokunma (konu uzay dışıysa yalnızca `background()` renkleri değişebilir).
   - Çalıştır: `python3 v3/prep.py` (sessizlikleri kısaltır → `vo.wav`, `data.json`, müzik + efekt → `bed.wav`), sonra `node v3/render.js` (→ `frames.mp4`), sonra `sh sablon/v3/mix.sh episodes/<NNN-konu>/v3` (→ `video_v3.mp4`).
   - Eski `sablon/make.py` (v2) yalnızca v3 motoru çalışmazsa yedek olarak kullanılır.
7. Önizleme: `node v3/render.js preview 0 2 5 8 ...` (saniyeler) → `pv_<t>.png` karelerine bak. **İlk kare (t=0)** boş olmamalı: hook sorusu + görsel + ilk altyazı görünmeli. Yazı taşması / üst üste binme / sayacın gerçek olmayan bir değerde durması varsa düzelt.
8. `episodes/<NNN-konu>/v3/video_v3.mp4` → `videos/<NNN-konu>.mp4` kopyala. Commit + push (main). Windsor ücretsiz planı **günde 1 YouTube yüklemesine** izin verir: videoyu yüklemeden önce bitmiş ve kontrol edilmiş olmalı, aynı gün düzeltilmiş ikinci bir yükleme yapılamaz.
9. YouTube'a yükle: Windsor.ai `execute_action`, connector `youtube`, hesap `154556` (merceklebak@gmail.com), action `upload_video`:
   - `video_url`: `https://raw.githubusercontent.com/atakan-erkan/merakla-bak/main/videos/<NNN-konu>.mp4`
   - `title`: ≤ 60 karakter, risk + büyük soru ("28 kişi buzda mahsur kaldı: Kurtulabilecekler mi?"). Sonucu başlıkta verme. `#shorts` ekleme (açıklamaya koy).
   - `description`: 2-3 cümle özet + videodaki yorum sorusu (ör. "Sen o filikaya biner miydin? Yorumlara yaz.") + `#shorts #mercekle_bak` + 2-3 konu etiketi.
   - `made_for_kids`: false, `category_id`: "27" (Eğitim)
   - Slot saatinden önce çalışıyorsan: `privacy_status: "private"`, `publish_at`: slot saati (ör. `2026-12-08T20:00:00+03:00`). Değilse `public`.
10. `yayin-takvimi.json` içine kaydı ekle (no, tarih, slot, konu, format, baslik, video, video_id, instagram_aciklama, instagram_media_id: ""), commit + push. Dosyanın mevcut biçimini koru (1 boşluk girinti, Türkçe karakterler kaçışsız); diff yalnız yeni kaydı göstermeli. `instagram_aciklama`yı Instagram bölümündeki kurala göre şimdi yaz; Instagram görevi onu kullanır.
11. Kullanıcıya kısa bir mesaj: hangi video, hangi saatte, YouTube bağlantısı.

## Instagram görevi çalıştığında
1. Depoyu çek, `yayin-takvimi.json`'u oku. Bugünün tarihli, `video_id`'si dolu ve `instagram_media_id`'si boş kaydı bul.
   - Yoksa (üretim başarısız olduysa ya da zaten paylaşıldıysa) hiçbir şey paylaşma; üretim başarısızsa kullanıcıya bildir.
2. Windsor.ai **for Social Media** `execute_action`: connector `instagram`, hesap `17841409775315135` (merceklebak), action `create_video_post`:
   - `video_url`: kaydın `video` dosyasının raw URL'si (`https://raw.githubusercontent.com/atakan-erkan/merakla-bak/main/<video>`)
   - `caption`: kaydın `instagram_aciklama`sı
   - `share_to_feed`: true
   - Instagram hemen yayınlar; aynı kaydı iki kez paylaşma.
3. Dönen media id'yi kaydın `instagram_media_id` alanına yaz, commit + push (main).
4. Kullanıcıya kısa bir mesaj: hangi video Instagram'da paylaşıldı.

**`instagram_aciklama` kuralı:** 1. satır başlık sorusu (+ en fazla 1 emoji); boş satır; videodaki bilginin 2-3 cümlelik özeti; boş satır; yorum sorusu ("... Yorumlara yaz 👇"); "Her gün yeni bir hikâye için takip et."; boş satır; en fazla 5 hashtag (Instagram sınırı), her zaman `#merceklebak` dahil. `#shorts` yok. En fazla 2.200 karakter.

## Hikâye döngüsü (`hikaye`, arşiv: 13-22 Aralık 2026)
Beyin, sonucu belirsiz olana takılır; video sonucu sona kadar saklayarak izletir. Her video şu 4 adımla kurulur:
1. **Risk:** tutulacak bir karakter, kaybedilecek bir şey ve aciliyet.
2. **Büyük soru:** izleyicinin kafasına tek bir soru bırak ("Başaracak mı?"); `hook` olarak ekranda sabit durur.
3. **Ters köşe:** A'yı beklet, B'yi göster.
4. **Yeniden kanca:** bir merak kapanırken yenisini aç ("Peki ya batan gemi?"). İyi hikâye tek döngü kurar; harika hikâye döngüleri art arda dizer.
Görsel: sahneler arasında süreklilik olsun (aynı dünya: harita, rota, karakterler); sayılar sayaçla, ölçüler göstergeyle (km, saat, derinlik) sese bağlı ilerlesin. Bilgi doğrulama kuralı aynen geçerli: hikâyedeki her sayı, tarih ve olay en az bir güvenilir kaynakla doğrulanır; kaynaklar arasında çelişen sayıyı yuvarlak ve güvenli söyle ("iki haftadan fazla").

## Eski formatlar (arşiv, 12 Aralık 2026'ya kadar sırayla dönüyordu)

| `format` | Kanca kalıbı (s0) | Başlık kalıbı | Örnek |
|---|---|---|---|
| `neden` | Şaşırtıcı gerçek + soru | "X neden Y? + somut detay" | "Soğan neden ağlatır? Kesene kadar o gaz yok" |
| `bilmiyordun` | Yaygın inanışı çürüten ya da şaşırtan doğrulanmış iddia ("X aslında Y.") | İddia + merak boşluğu | "Arılar dans ederek yol tarif ediyor" |
| `karsilastirma` | "X mi, Y mi?" iki seçenek ekranda; cevap s3'te | "X mi Y mi? + detay" | "Fil mi daha ağır, mavi balina mı?" |
| `tahmin` | "3 saniyede tahmin et: ...?" 2-3 seçenek ekranda, s1'de geri sayım; cevap s2'de | "Tahmin et: ...?" | "Tahmin et: Bir arının kaç gözü var?" |

(Örnek başlıklar yalnızca kalıbı gösterir; içerik yine web aramasıyla doğrulanmalı.)

## İzlenme için kalite kuralları
- **Konu seçimi:** İnsanların gerçekten merak edip arattığı sorular. Şaşırtıcı bir gerçeği olan konuları seç (ör. "Ahtapotun 3 kalbi var"). Sıkıcı ansiklopedi bilgisi değil.
- **İlk kare ve ilk 2 saniye:** Kaydırma kararı ilk saniyede verilir. İlk kare hareketli bir görsel, `hook` sorusu ve ilk altyazıyla açılır; boş ekran, fade-in veya başlık kartı yok. İlk cümle şaşırtıcı bir iddia veya soru olmalı. "Merhaba", "bugün" gibi girişler yasak. Kanal adı başta söylenmez.
- **Altyazı:** Ekrandaki ana yazı, sesle eşzamanlı ilerleyen büyük altyazıdır (şablon otomatik yapar). İzleyici sesi beklemeden okuyup geçmesin diye paragraf metin yok.
- **Ritim:** Ekranda her 2-3 saniyede bir şey değişsin (yeni şekil, sayaç, büyüme, hareket). Statik ekran yok.
- **Süre:** 25-40 saniye. Kısa olan sonuna kadar izlenir.
- **Kapanış ve döngü:** Merakı kapat, yeni bir merak aç, sonra çağrı ("Takip et, beğen ve yorumlara yaz: ...?"); son kare açılış karesine döner. Sonda müzik kısılmaz, son kare beklemez: video başa döndüğünde kesintisiz hissettirmeli (tekrar izlenme güçlü bir sinyal).
- **Başlık:** Merak boşluğu bırakan soru + somut detay ("Ahtapotun neden 3 kalbi var?"). Abartılı tık tuzağı ve doğru olmayan vaat yok.
- Başlıklar art arda aynı kalıpta olmasın; risk ve soru hikâyeye özel olsun.

## Yükleme yedeği
Windsor "daily YouTube upload capacity is used up" derse (kapasite her gün 11:00 İstanbul'da sıfırlanır): Buffer'da YouTube kanalı bağlıysa (`get_account` → org `6b130e3915956bd262172674` → `list_channels`) `create_post` ile yükle: `schedulingType: "automatic"`, `mode: "customScheduled"`, `dueAt`: slot saati, `assets: [{"video": {"url": <raw url>}}]`, `metadata.youtube`: `{"type": "short", "title": ..., "categoryId": "27", "madeForKids": false}`. Buffer da yoksa dur ve kullanıcıya bildir; video depoda hazır kalır.

## Hata olursa
- Speko, Windsor veya GitHub hata verirse bir kez yeniden dene. Yine olmazsa videoyu yüklemeden dur ve kullanıcıya neyin çalışmadığını bildir.
- Asla doğrulanmamış bilgi yayınlama; emin değilsen başka konu seç.
