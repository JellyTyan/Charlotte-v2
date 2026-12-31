settings-welcome = Selam! Burada her şeyi kendine göre ayarlayabilirsin, çekinme.
settings-back = 🔙 Geri
settings-title = Ayarlar
settings-no-permission = Aa, bu ayarları değiştirme yetkin yokmuş.
settings-saved = Ayarlarını güncelledim! ✨
settings-no-allowed-groups = Bu ayar gruplarda kullanılamıyor, kusura bakma.
settings-no-allowed-dm = Bu ayarı özel sohbette değiştiremezsin.

btn-language = Dil
btn-title-language = Açıklamalar
btn-blocked-services = Servisleri engelle

btn-send-raw = { $is_enabled ->
    [true] 🟢 Dosya olarak gönder
    *[false] ⚪ Dosya olarak gönder
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 Kapak görselleri
    *[false] ⚪ Kapak görselleri
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 Tepkiler
    *[false] ⚪ Tepkiler
}
btn-negativity = { $is_enabled ->
    [true] 🟢 Yaramaz mod
    *[false] ⚪ Yaramaz mod
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 Otomatik çeviri
    *[false] ⚪ Otomatik çeviri
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 Açıklama
    *[false] ⚪ Açıklama
}
btn-notifications = { $is_enabled ->
    [true] 🟢 Bildirimler
    *[false] ⚪ Bildirimler
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 Çalma listeleri
    *[false] ⚪ Çalma listeleri
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = Medyaları dosya olarak göndereceğim, böylece kalitesi daha iyi olur.
desc-send-music-covers = Her şarkıya kapak görselini ekleyeceğim.
desc-send-reactions = Nasıl ilerlediğimi görebilmen için emoji tepkileri bırakacağım.
desc-negativity-mode = Tepkilerimde biraz daha cüretkâr emojiler kullanacağım.
desc-send-notifications = Medyaları sessizce almak istiyorsan bu ayarı kapat.
desc-auto-caption = Medyayı kendim kontrol edip açıklama ekleyeceğim.
desc-auto-translate-titles = Videoların açıklamalarını senin diline çevireceğim.
desc-allow-playlists = Çalma listelerinin tamamını indireceğim. Abartmamaya dikkat et.
desc-allow-nsfw = Bu sohbette NSFW içeriğe izin ver.
desc-lossless-mode = Şarkının kayıpsız sürümünü bulmaya çalışacağım. Bulabileceğime söz veremem. Mac'teki Telegram'da çalmazsa dosyayı indirip başka bir oynatıcıda aç.

setting-status-changed = { $is_enabled ->
        [true] *{ $setting_name }* ayarını açtım!
        *[false] *{ $setting_name }* ayarını kapattım.
}

pick-language = Dilini seç 🌍
pick-title-language = Açıklamaların dilini seç
language-changed = Artık *{ $language }* dilinde konuşuyorum!
language-updated = Dili güncelledim.
title-language-changed = Artık açıklamalar *{ $language }* dilinde olacak.
title-language-updated = Açıklamaların dilini güncelledim.
setting-updated = Tamam, güncelledim.
invalid-setting = Hmm, böyle bir ayar bilmiyorum.
error-updating = Güncelleyemedim, kusura bakma. Bir daha deneyelim mi?
enabled = açık
disabled = kapalı
enable = Aç
disable = Kapat
back = Geri
service-status-changed = { $service } servisi artık { $status }.
blocked = engelli
unblocked = engelsiz
settings-not-found = Bu ayarları bulamıyorum.
no-permission-service = Bu ayarları değiştiremezsin.
error-service-status = Servisin durumunu güncelleyemedim, kusura bakma.
current-status = Şu anki durum: { $status }

btn-configure-services = ⚙️ Servis ayarları
settings-select-service = Ayarlamak istediğin servisi seç:
settings-service-title = **{ $name } ayarları**
btn-lossless = { $is_enabled ->
    [true] 🟢 Kayıpsız (LOSSLESS)
    *[false] ⚪ Kayıpsız (LOSSLESS)
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 Servis
    *[false] ⚪ Servis
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 Duyurular
    *[false] ⚪ Duyurular
}
desc-news-spam = Sana haberleri ve yenilikleri gönderebileyim.

btn-bot-sign = { $is_enabled ->
    [true] 🟢 Bot imzası 🧡
    *[false] ⚪ Bot imzası 🧡
}
desc-bot-sign = Medyalara «Charlotte 🧡» imzasını ekleyeceğim. Ücretsiz olarak kapatabilirsin.

btn-tips = { $is_enabled ->
    [true] 🟢 İpuçları
    *[false] ⚪ İpuçları
}
desc-tips = Bazen bir indirmeden sonra neler yapabildiğime dair kısa bir ipucu göster. Bir dakika sonra kendiliğinden kaybolur.

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 Metindeki bağlantılar
    *[false] ⚪ Metindeki bağlantılar
}
desc-detect-links-anywhere = Mesajın içindeki bağlantılara da yanıt vereceğim. Kapatırsan sadece tek bir bağlantıdan oluşan mesajlara yanıt veririm.

btn-simple-mode = { $is_enabled ->
    [true] 🟢 Basit mod
    *[false] ⚪ Basit mod
}
desc-simple =
    Basit YouTube arayüzü:
    Açık — sadece iki düğme (Video veya Ses), 100 MB'a kadar (destekçiler için 1 GB) en yüksek kalitede indirme.
    Kapalı — çözünürlük seçimi ve video kırpma (destekçiler için).

btn-youtube-ui-mode = YouTube arayüzü
yt-ui-mode-simple = Basit
yt-ui-mode-balance = Dengeli
yt-ui-mode-advanced = Gelişmiş
desc-youtube-ui-mode =
    YouTube'dan indirmek için arayüzünü seç:
    
    • Basit — 2 düğme (Video / Ses), tek dokunuşla indirme.
    • Dengeli — en iyi kalite seçeneklerinden tek dokunuşla indirme ve gelişmiş ayarlara erişim.
    • Gelişmiş — istediğin kaliteyi, ses parçasını ve video kırpma (Trim) seçeneğini belirleme.

btn-experimental = 🧪 Yeni özellikler
desc-experimental-features =
    Deneysel özellikler sadece güncel resmî Telegram uygulamalarında çalışır. Eski ya da üçüncü taraf uygulamalarda düzgün çalışmayabilir.

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 Sadece sana görünür
    *[false] ⚪ Sadece sana görünür
}
desc-ephemeral-messages = Gruplarda sadece senin görebildiğin geçici bilgilendirme mesajları göndereceğim. Kapatırsan kendiliğinden silinen normal mesajlar gönderirim.

btn-chat-banned-users = 🚫 Sohbetin engel listesi
desc-chat-banned-users = Bu sohbette engellenen kişileri yönet.
cban-usage = Kullanıcının kimliğini (ID) yaz ya da mesajına yanıt ver: <code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = Kendini engelleyemezsin.
cban-cannot-ban-admin = Sohbet yöneticisini engelleyemezsin.
cban-cannot-ban-bot = Botu engelleyemezsin.
cban-success = <code>{ $user_id }</code> kullanıcısını bu sohbette engelledim.
cban-already-banned = <code>{ $user_id }</code> kullanıcısı bu sohbette zaten engelli.
cunban-usage = Kullanıcının kimliğini (ID) yaz ya da mesajına yanıt ver: <code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = <code>{ $user_id }</code> kullanıcısı bu sohbette engelli değil.
cunban-success = <code>{ $user_id }</code> kullanıcısının bu sohbetteki engelini kaldırdım.
cbanlist-empty = Bu sohbette engellenen kimse yok.
cbanlist-title = <b>Sohbetin engel listesi:</b>
btn-unban-user = ❌ { $user_id } engelini kaldır

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 Çalma listeleri
watch-btn-on = 🔔 Listeyi takip et
watch-btn-off = 🔕 Takibi bırak
watch-btn-all = ⬇️ Hepsini indir
watch-on = Takipteyim! Yeni bir şarkı eklenince buraya göndereceğim. Günde birkaç kez bakıyorum.
watch-off = Bu listeyi artık takip etmiyorum.
watch-limit = Zaten { $limit } liste takip ediyorsun, en fazla bu kadar. /settings bölümünden bazılarını kaldırabilirsin
watch-limit-free = Zaten { $limit } liste takip ediyorsun. Destekçiler { $sponsor } liste takip edebilir. /settings bölümünden bazılarını kaldırabilirsin
watch-expired = Bu düğmenin süresi doldu. Liste bağlantısını tekrar gönder.
watch-new = 🔔 Listede yenilik var: { $title }
watch-many = 🔔 { $title } listesindeki yeni şarkılar: { $count }. İndireyim mi?
watch-gone = { $title } listesi artık açılmıyor: silinmiş ya da gizlenmiş. Takibi bıraktım.
watch-nothing = Bu şarkılar zaten indirildi ya da artık listede yok.
watch-list =
    🔔 Takip ettiğim listeler: { $count }/{ $limit }. Yeni şarkıları buraya gönderiyorum.

    Takibi bırakmak için listeye dokun.
watch-list-empty =
    🔔 Şu an hiçbir listeyi takip etmiyorum.

    Aşağıdaki düğmeyle bir liste ekle: listeyi indirmeyeceğim, sadece yeni şarkıları göndereceğim. En fazla { $limit } liste seçebilirsin.
watch-btn-add = ➕ Liste ekle
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ Bu mesajı bir çalma listesi bağlantısıyla yanıtla.
watch-added = 🔔 { $title } listesini takip ediyorum! Şu anki şarkı sayısı: { $count }.
watch-not-playlist = Bu bir çalma listesi bağlantısı değil. Şu servislerdeki listeleri takip edebilirim: Spotify, Apple Music, Deezer, YouTube Music, SoundCloud.
