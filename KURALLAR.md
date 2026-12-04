# Mercekle Bak: günlük Shorts üretim kuralları

Bu depo "Mercekle Bak" YouTube kanalının videolarını üretir ve barındırır. Her zamanlanmış görev bu dosyayı okuyup aşağıdaki adımları izler.

## Kanal
- Ad: **Mercekle Bak** · Slogan: "Merak ettiğin her şey, yakından."
- Dil: Türkçe. Konu: genel bilgi (bilim, tarih, doğa, uzay, gündelik hayat, insan bedeni, hayvanlar...).
- Yayın: her gün 12:30 ve 20:00 (Europe/Istanbul).
- Format: dikey 1080x1920, 30 fps, 25-45 saniye, yüzsüz animasyon + seslendirme.

## Bir görev çalıştığında
1. `yayin-takvimi.json` dosyasını oku.
   - Bu slot (tarih + saat) için `video_id` dolu bir kayıt varsa hiçbir şey yapma ve dur.
   - Bu slot için kayıt var, video dosyası var ama `video_id` boşsa: yeni video üretme, sadece 9. adımdaki yüklemeyi yap.
   - `slot` değeri `"ilk-firsat"` olan ve `video_id` boş kayıtları da bu çalışmada hemen `public` olarak yükle.
2. Konu seç. `yayin-takvimi.json` içindeki eski konuları tekrar etme. Kanal açıklamasında vaat edilen konular önce: "Gökyüzü neden mavi?", "Kediler neden mırlar?".
3. **Bilgiyi doğrula:** her sayı ve iddia için web araması yap, en az bir güvenilir kaynakla doğrula. Doğrulanamayan iddiayı kullanma. Sayı uydurma.
4. Senaryo: 5 sahne. Sahne 1 bir merak sorusu ile başlar (hook), sahne 2-4 cevap, sahne 5 kısa kapanış + "Her gün yeni bir bilgi için Mercekle Bak'ı takip et." Her sahne 1-2 kısa cümle.
5. Seslendirme: Speko `audio.synthesize`, her sahne ayrı dosya →
   `episodes/<NNN-konu>/vo/s0.wav ... s4.wav`
   - body: `{"text": ..., "intent": {"language": "tr", "optimizeFor": "balanced"}, "voice": "39f753ef-b0eb-41cd-aa53-2f3c284f948f", "constraints": {"allowedProviders": {"tts": ["cartesia"]}}}` (ses: Emre)
   - Sayıları ve kısaltmaları okunduğu gibi yaz ("pH" → "pe ha", "%17" → "yüzde on yedi").
6. Video: `episodes/002-bal-neden-bozulmaz/make.py` örneğini kopyala ve konuya göre değiştir. Görsel kimlik sabit: koyu zemin (#15131C civarı), amber vurgu (#FFB300), Inter yazı tipi, üstte ilerleme çubuğu. Her sahneye konuya uygun animasyon çiz (konuyu anlatan basit şekiller, sayaçlar, grafikler). Sahne süresi = ses süresi + 0.65 sn. Çalıştır: `python3 episodes/<NNN-konu>/make.py`.
7. Önizleme karelerini (`make.py preview`) görüp yazı taşması / üst üste binme var mı kontrol et; varsa düzelt.
8. `episodes/<NNN-konu>/video.mp4` → `videos/<NNN-konu>.mp4` kopyala. Commit + push (main).
9. YouTube'a yükle: Windsor.ai `execute_action`, connector `youtube`, hesap `154556` (merceklebak@gmail.com), action `upload_video`:
   - `video_url`: `https://raw.githubusercontent.com/atakan-erkan/merakla-bak/main/videos/<NNN-konu>.mp4`
   - `title`: ≤ 60 karakter, merak uyandıran soru + somut detay. `#shorts` ekleme (açıklamaya koy).
   - `description`: 2-3 cümle özet + `#shorts #mercekle_bak` + 2-3 konu etiketi.
   - `made_for_kids`: false, `category_id`: "27" (Eğitim)
   - Slot saatinden önce çalışıyorsan: `privacy_status: "private"`, `publish_at`: slot saati (ör. `2026-12-06T12:30:00+03:00`). Değilse `public`.
10. `yayin-takvimi.json` içine kaydı ekle (tarih, slot, konu, başlık, video_id), commit + push.
11. Kullanıcıya kısa bir mesaj: hangi video, hangi saatte, YouTube bağlantısı.

## İzlenme için kalite kuralları
- **Konu seçimi:** İnsanların gerçekten merak edip arattığı "Neden...?" / "Nasıl...?" soruları. Şaşırtıcı bir gerçeği olan konuları seç (ör. "Ahtapotun 3 kalbi var"). Sıkıcı ansiklopedi bilgisi değil.
- **İlk 2 saniye:** İlk cümle şaşırtıcı bir iddia veya soru olmalı. "Merhaba", "bugün" gibi girişler yasak. Kanal adı başta söylenmez.
- **Ritim:** Ekranda her 2-3 saniyede bir şey değişsin (yeni şekil, sayaç, büyüme, hareket). Statik ekran yok.
- **Süre:** 25-40 saniye. Kısa olan sonuna kadar izlenir.
- **Kapanış:** Son cümle merakı kapatır, ardından tek bir çağrı: "Mercekle Bak'ı takip et."
- **Başlık:** Merak boşluğu bırakan soru + somut detay ("Ahtapotun neden 3 kalbi var?"). Abartılı tık tuzağı ve doğru olmayan vaat yok.
- Kanal açıklamasında vaat edilen konular önce gelsin: "Gökyüzü neden mavi?", "Kediler neden mırlar?".

## Yükleme yedeği
Windsor "daily YouTube upload capacity is used up" derse (kapasite her gün 11:00 İstanbul'da sıfırlanır): Buffer'da YouTube kanalı bağlıysa (`get_account` → org `6b130e3915956bd262172674` → `list_channels`) `create_post` ile yükle: `schedulingType: "automatic"`, `mode: "customScheduled"`, `dueAt`: slot saati, `assets: [{"video": {"url": <raw url>}}]`, `metadata.youtube`: `{"type": "short", "title": ..., "categoryId": "27", "madeForKids": false}`. Buffer da yoksa dur ve kullanıcıya bildir; video depoda hazır kalır.

## Hata olursa
- Speko, Windsor veya GitHub hata verirse bir kez yeniden dene. Yine olmazsa videoyu yüklemeden dur ve kullanıcıya neyin çalışmadığını bildir.
- Asla doğrulanmamış bilgi yayınlama; emin değilsen başka konu seç.
