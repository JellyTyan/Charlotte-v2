msg-hello =
    Selam, { $name }! Seni gördüğüme sevindim.
    Aklına takılan bir şey olursa _/help_ yaz.
    @charlottesbasement kanalına da uğra, orada haberler ve ufak tefek şeyler paylaşıyorum. 👋

msg-help =
    İşte yapabildiklerim:
      /start — Ana menü
      /help — Yardım
      /settings — Ayarlar
      /saves — Medya arşivim
      /copy — Medyayı panoya kopyala
      /support — Projeyi destekle
      /cancel — İndirmeyi iptal et
    
    <b>Desteklediğim platformlar</b> <i>(açmak için dokun)</i>:
    <blockquote expandable>
    <b>Müzik:</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>Şarkıyı, kapak görselini ve tüm etiketlerini bulurum.</i>
    
    <b>Video:</b>
      • YouTube (videolar, Shorts, ses dosyaları 100 MB'a kadar, ⭐ destekçiler için 1 GB)
      • TikTok (video ve fotoğraflar)
      • Douyin (video ve fotoğraflar)
      • Instagram (Reels ve gönderiler)
      • Twitter / X (video ve görseller)
      • Reddit (gönderilerdeki tüm medyalar)
      • BlueSky, Twitch, NicoVideo
    
    <b>Sanat:</b>
      • Pixiv
      • Pinterest
    </blockquote>
    
    🔍 <b>Satır içi mod (her sohbette çalışır):</b>
      • <code>@{ $bot_username } &lt;metin&gt;</code> — görsel ve meme ara (en yeniler için sadece <code>@{ $bot_username } </code> yaz)
      • <code>@{ $bot_username } #music &lt;şarkı&gt;</code> — müzik ara
      • <code>@{ $bot_username } #saved &lt;metin&gt;</code> — kendi kayıtlı medyalarında ara
      • <code>@{ $bot_username } paste</code> — kopyalanan medyayı yapıştır (panoda bir saat saklanır)
    <i>Gönderdiğim bir medyayı arşivine kaydetmek için ona <code>/save &lt;ad&gt;</code> komutuyla yanıt ver.</i>
    
    Bana bir bağlantı göndermen yeter, gerisini ben hallederim.

processing = Bir saniye, hemen ilgileniyorum... ⏳
added-to-queue = Seni sıraya aldım, önünde { $count } istek daha var.
starting-download = İndirmeye başlıyorum! 🚀
invalid-callback = Aa, bu düğme artık çalışmıyor, kusura bakma.
url-expired = Bağlantının süresi dolmuş. Yenisini gönderir misin?
setting-changed = Tamam! *{ $setting }* artık { $status }.
premium-granted = Yaşasın, ücretsiz premium erişimin var! İstediğin kadar indirebilirsin. 🎉


# System & Payment
service-disabled = Bu servis şimdilik kapalı, kusura bakma. Biraz sonra tekrar dene.
support-invoice-title = { $amount } ⭐ bağışla
support-invoice-desc = Charlotte'un gelişimine destek ol!
support-success = Desteğin için çok teşekkür ederim. 🧡
support-invalid-amount = Miktar 1 ile 100.000 Yıldız arasında olmalı. Tekrar dene:
support-invalid-number = 1 ile 100.000 arasında bir sayı yaz lütfen:
payment-invalid-data = Aa, ödeme bilgileri doğru değil gibi.
payment-invalid-format = Kusura bakma, verilerin biçimini anlayamadım.
payment-link-expired = Bağlantının süresi dolmuş, kusura bakma. Tekrar dene.
payment-success-download = Desteğin için teşekkür ederim! İndirmeye başlıyorum...
payment-error-refund = İsteğini yerine getiremedim, kusura bakma. Ödediğin tutarı iade ettim...
premium-expired = Destekçi Premium süren doldu. İstediğin zaman yenileyebilirsin. 🌟
bot-ad-disable-alert = Botun reklamını kapatmak için aktif destekçi üyeliğin olmalı (100 Yıldız).
download-failed-refund = İndiremedim, kusura bakma. Ödediğin tutarı iade ettim.
not-your-request = Bu istek senin değil.
action-cancelled = İptal ettim.
banned-global = Tüm sohbetlerde erişimin engellenmiş.
banned-chat = Bu sohbette erişimin engellenmiş.
too-many-requests = Arka arkaya çok fazla istek gönderdin, biraz bekle.
menu-not-yours = Bu menü senin değil, kusura bakma.
general-error = Aa, bir şeyler ters gitti. Biraz sonra tekrar dener misin?
btn-close = ✕ Kapat

# YouTube Trim
yt-trim-sponsor-only = Video kırpma özelliği sadece destekçilere açık.
yt-trim-ask-range = Kırpmak istediğin aralığı gönder, örneğin <code>1:20-2:45</code> veya <code>90-165</code>. Milisaniye hassasiyeti istersen virgülle ekle: <code>1:20,250-1:22,5</code>
yt-trim-processing = Videoyu kırpıyorum, biraz bekle...
yt-trim-out-of-bounds = Bu aralık videonun süresini ({ $duration }) aşıyor. Tekrar dener misin?
yt-btn-full = 🎬 Videonun tamamı
yt-btn-trim-locked = ★ Video kırp
yt-btn-cancel = İptal
yt-ask-quality = Kaliteyi seç:
yt-btn-video = Video indir
yt-btn-audio = Ses indir
yt-btn-continue = Devam et
yt-btn-advanced = Gelişmiş ayarlar
yt-btn-trim = Video kırp
yt-btn-trim-active = ✓ Video kırp
yt-btn-back = Geri
yt-label-channel = Kanal: { $uploader }
yt-label-duration = Süre: { $duration }

btn-add-group = ➕ Gruba ekle
btn-my-settings = ⚙️ Ayarlarım
already-downloading = Senin için zaten indiriyorum, azıcık bekle. 🐾


# Errors
error-invalid-url = Aa, bu bağlantıda bir sorun var gibi. 🥺
error-private-content = Kusura bakma, bu içerik gizli olduğu için erişemiyorum.
error-large-file = Ne kadar büyük bir dosya... Henüz bu kadar büyük dosyaları gönderemiyorum, kusura bakma. 😔
error-not-allowed = Kusura bakma, bu özellik sohbetin ayarlarında kapatılmış.
error-internal = Aa, içimde bir şeyler bozuldu galiba... Biraz sonra tekrar dener misin?
error-not-found = Her yere baktım ama bu bağlantıda bir şey bulamadım. Silinmiş olabilir mi?
error-region-restricted = Kusura bakma, bu içerik bulunduğum bölgede engellenmiş, alamıyorum.
error-age-restricted = Bu içerik 18 yaş ve üzeri için, ona erişemiyorum, kusura bakma. 🙈
error-download-canceled = Tamam, indirmeyi durdurdum.
error-generic = Aa, bir şeyler ters gitti, kusura bakma.
error-not-supported = Bu bağlantıdan henüz indirme yapamıyorum, kusura bakma. Dosyanın kendisi yerine bir sayfanın bağlantısı olabilir mi?
error-rate-limited = Servis biraz beklememi istedi. Bir dakika sonra tekrar dener misin?
error-queue-full = Sırada zaten çok fazla bağlantı var. Bunu biraz sonra tekrar gönderir misin?
error-preview-only = Şarkının tamamını değil, sadece 30 saniyelik önizlemesini indirebildim, kusura bakma.

download-cancel = İptal ettim! İndirmeyi durdurdum bile.
download-no-found = Hmm, iptal edilecek bir şey yok.
downloading-tracks = Şarkıları topluyorum...
download-stats = Tamam: { $success } tanesini indirdim, { $failed } tanesini indiremedim.
all-tracks-success = Tüm şarkıları indirdim, yaşasın! 🎉
total-tracks = Toplam şarkı: { $count }
release-date = Yayın tarihi: { $date }
year = Yıl: { $year }
playlist-stopped = Çalma listesini indirmeyi durdurdum.
skipped-track = Atladığım şarkı: { $title }
yt-btn-topich = TOPICH
yt-sponsor-only = Bu özellik sadece destekçilere açık, kusura bakma!

# Sponsor & Support
support-text =
    Charlotte, gönüllü emekle ayakta duran, kâr amacı gütmeyen bir proje. Medyaları reklam ve sınırlama olmadan kaydetmene ve indirmene yardımcı oluyorum.
    
    Sunucular aylık yaklaşık 12 € tutuyor ve bu masrafı geliştiricim kendi cebinden karşılıyor. Her zaman ücretsiz ve herkese açık kalacağım.
    
    <b>Destekçi olmanın avantajları:</b>
    • YouTube: 100 MB yerine 1 GB'a kadar video
    • YouTube: TOPICH, orijinal dosyada en yüksek kalite
    • YouTube: göndermeden önce video kırpma
    • Instagram ve TikTok'ta daha yüksek kalite
    • Twitter, Reddit ve Pixiv'den NSFW medya
    • 200 yerine 1000'e kadar kayıtlı medya
    
    <b>Yıldızlar nasıl birikiyor:</b>
    Gönderdiğin tüm Yıldızlar kumbaranda birikiyor, 10 ya da 50 tane göndersen bile. Her 100 ⭐ sana 30 günlük destekçi üyeliği kazandırıyor. Üyeliğin zaten aktifse günler mevcut sürene ekleniyor. Herhangi bir bağışla adın teşekkür panosunda yer alıyor.{ $status }
    
    Her destek çok değerli. Yanımda olduğun için teşekkür ederim. ⭐

support-status-lifetime =
    ⭐ <b>Durumun:</b> Destekçi (ömür boyu)

support-status-active =
    ⭐ <b>Durumun:</b> Destekçi ({ $date } tarihine kadar)
    Kumbaranda: sonraki yenileme için { $progress }/100 ⭐

support-status-progress =
    Kumbaranda: destekçi olmak için { $progress }/100 ⭐

support-btn-sponsor = ⭐ 30 günlük destekçi üyeliği (100 ⭐)
support-btn-coffee = ☕ Bir kahve ısmarla
support-btn-stars = ⭐ Yıldız gönder
support-btn-supporters = 🤍 Teşekkür panosu
support-btn-back = 🔙 Geri

support-wall-empty =
    <b>Teşekkür panosu</b>
    
    Burada henüz kimse yok. Bana destek olup bu listede yer alan ilk kişi sen olabilirsin. ⭐

support-wall-text =
    <b>Teşekkür panosu</b>
    
    Çalışmama ve gelişmeme yardımcı olan herkese teşekkür ederim:
    
    { $supporters }
    
    Desteğiniz benim için çok değerli. ⭐

support-choose-stars = Destek olmak için kaç Yıldız göndermek istediğini seç:
support-stars-ten = ⭐ 10 Yıldız
support-stars-fifty = ⭐ 50 Yıldız
support-stars-hundred = ⭐ 100 Yıldız
support-stars-custom = ✏️ Başka bir miktar

support-custom-prompt = Kaç Yıldız göndermek istediğini yaz (1 ile 100.000 arasında):

support-success-sponsor =
    { $stars } ⭐ için çok teşekkür ederim!
    Destekçi üyeliğin { $days } gün boyunca aktif ({ $date } tarihine kadar). Adını teşekkür panosuna ekledim.

support-success-tip =
    { $stars } ⭐ için çok teşekkür ederim!
    Desteğin çok değerli. Destekçi üyeliği için kumbaranda { $progress }/100 Yıldız birikti.

# Report command
report-reply-required = Sorun yaşadığın mesajıma <code>/report</code> komutuyla yanıt ver.
report-not-bot-message = Bu komut sadece benim mesajlarıma yanıt verdiğinde çalışıyor. 🐾
report-success = Haber verdiğin için teşekkür ederim! Her şeyi geliştiricime ilettim, yakında bakacağız. 🧡
error-send-failed = Aa, Telegram bu dosyayı kabul etmedi, sanırım dosya bozuk. Tekrar dener misin?
error-no-media-rights = Aa, burada medya göndermeme izin verilmiyor. Yöneticilerden bana izin vermelerini iste. O zamana kadar sana özelden gönderebilirim.
btn-get-in-dm = 📩 Özelden al
dm-expired = Aa, burada ne olduğunu artık hatırlamıyorum, çok zaman geçmiş. Bağlantıyı yeniden gönderir misin?
yt-trim-invalid-format = Bu biçimi anlayamadım. BAŞLANGIÇ-BİTİŞ şeklinde yaz, örneğin <code>1:30-2:45</code>. Milisaniyeleri virgülle ayır: <code>1:30,250-2:45</code>. Tekrar dener misin?

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = Sıradayım, birazdan bağlantına sıra gelecek...
status-retrying-1 = İlk seferde olmadı, yeniden deniyorum...
status-retrying-access-denied-1 = Servis beni içeri almıyor. Şikâyet edesim var ama şimdilik yeniden deneyeceğim...
status-retrying-access-denied-2 = Erişimimi engellediler, başka bir yol arıyorum...
status-retrying-rate-limited-1 = Servis beklememi istedi, biraz sessiz kalıp tekrar deneyeceğim...
status-downloading-1 = İndiriyorum, biraz sürecek...
status-processing-1 = İndirdim, geriye sadece dosyayı birleştirmek kaldı...
