saves-usage = Medya arşivine kaydetmek için:
    Video, fotoğraf, GIF veya müzik içeren bir mesaja <code>/save &lt;ad&gt;</code> komutuyla yanıt ver.

saves-no-name = Kaydetmek istediğin medyaya bir ad ver. Örneğin <code>/save kediler</code>.

saves-name-too-long = Ad biraz fazla uzun olmuş. En fazla 128 karakter olabilir.

saves-no-media = Bu mesajda kaydedebileceğim bir medya (video, fotoğraf, ses veya GIF) bulamadım.

saves-bot-only = Sadece benimle indirdiğin medyaları kaydedebilirsin. Mesajıma <code>/save &lt;ad&gt;</code> komutuyla yanıt ver.

saves-limit-reached = Kayıtlı medya sınırın doldu (<b>{ $current }/{ $limit }</b>). /saves ile birkaçını siler misin?

saves-saved = { $emoji } «<b>{ $label }</b>» adıyla kaydettim!
    
    { $status }
    
    İstediğin sohbette gönderebilirsin:
    <code>@{ $bot_username } { $label }</code>
    
    Tüm kayıtlı medyaların: /saves

saves-status-private = 🔒 <i>Özel, sadece sen görebilirsin</i>
saves-status-public = 🌐 <i>Herkese açık, aramada herkes görebilir</i>
saves-status-pending = ⏳ <i>Herkese açık arşiv için incelemeye gönderildi</i>

saves-btn-make-public = 🌐 Herkese aç
saves-btn-make-private = 🔒 Özel yap
saves-toast-public = Artık herkes bu memeyi aramada bulabilir!
saves-toast-pending = İncelemeye gönderdim. Onaylanınca herkese açık aramada görünecek.
saves-toast-private = Gizledim, artık sadece sen görebilirsin.

saves-empty = Medya arşivin henüz boş.
    
    Medya eklemek için indirdiğin bir video, fotoğraf veya müziğe <code>/save &lt;ad&gt;</code> komutuyla yanıt ver.

saves-header = <b>Medya arşivin</b> ({ $count }):

saves-deleted-toast = Kayıtlı medyalarından sildim.
saves-missing-toast = Bu medyayı bulamadım. Acaba daha önce silindi mi?

saves-mod-approved =
    <b>Kaydettiğin medya onaylandı!</b>
    
    «<b>{ $label }</b>» adlı meme incelemeden geçti, artık herkes aramada bulabilir. 🎉

saves-mod-rejected =
    <b>Yayımlama isteğin kabul edilmedi</b>
    
    «<b>{ $label }</b>» adlı meme incelemeden geçemedi ama özel kayıtlarında duruyor. 🔒

copy-usage = Medyayı panoya kopyalamak için:
    Video, fotoğraf, GIF veya müzik içeren mesaja <code>/copy</code> komutuyla yanıt ver.

copy-bot-only = Sadece benim gönderdiğim medyaları kopyalayabilirsin. Mesajıma <code>/copy</code> komutuyla yanıt ver.

copy-no-media = Bu mesajda kopyalayabileceğim bir medya (video, fotoğraf, ses veya GIF) bulamadım.

copy-copied = <b>Panoya kopyaladım!</b>
    
    İstediğin sohbette yapıştırmak için şunu yaz:
    <code>@{ $bot_username } paste</code>
    
    <i>Panodaki medya bir saat saklanır</i>

saves-banned-alert = Artık topluluğun arşivinde meme yayımlayamıyorsun.
saves-mod-banned =
    <b>Erişimin kısıtlandı</b>
    
    Yönetici, herkese açık arşive meme önermeni engelledi. Özel kayıtların sende kalacak. 🔒

saves-label-reserved = «<b>{ $label }</b>» adını kendi komutlarım için kullanıyorum. Başka bir ad seç!
saves-label-trash = Ad fazla kısa ya da sadece sembollerden oluşuyor. Anlaşılır bir ad seç.
saves-dupe-media = Bu dosya kayıtlı medyalarında «<b>{ $existing_label }</b>» adıyla zaten var.
saves-dupe-public = Bu dosya herkese açık meme arşivinde zaten var!
saves-rename-remoderation = Adını değiştirdim. Herkese açık aramada yeniden görünmeden önce memeyi tekrar incelemeye gönderdim.

saves-list-hint = Görüntülemek veya düzenlemek için kayıtlı bir medya seç:
saves-card =
    { $emoji } <b>{ $label }</b>
    
    { $status }
    👁 Kullanım sayısı: <b>{ $uses }</b>
    📅 Eklenme tarihi: <b>{ $date }</b>
    
    <i>İstediğin sohbette gönder:</i>
    <code>@{ $bot_username } { $label }</code>
saves-btn-preview = 👁 Önizleme
saves-btn-send = 🚀 Sohbete gönder
saves-btn-rename = ✏️ Adını değiştir
saves-btn-delete = 🗑 Sil
saves-btn-back = ◀️ Listeye dön
saves-btn-close = ❌ Kapat
saves-btn-cancel = ◀️ İptal
saves-foreign-library = Bu medya arşivi senin değil. ❌
saves-preview-failed = Önizlemeyi gönderemedim, kusura bakma.
saves-rename-prompt =
    ✏️ <b>Adını değiştir</b> «{ $label }»
    
    Yeni adı mesaj olarak gönder (en fazla { $max } karakter):
saves-renamed = Adını «<b>{ $label }</b>» olarak değiştirdim. ✅
saves-label-word-too-long = Addaki kelimelerden biri fazla uzun. Daha kısa bir ad seç.
