msg-hello =
    Hai, { $name }! Senang ketemu kamu 👋
    Ketik _/help_ kalau ada yang belum jelas.
    Mampir ke @charlottesbasement, di sana aku berbagi kabar dan hal-hal kecil.

msg-help =
    Ini yang bisa kulakukan:
      /start — Menu utama
      /help — Bantuan
      /settings — Pengaturan
      /saves — Perpustakaan mediaku
      /playlists — Playlist yang kuikuti
      /copy — Salin media ke papan klip
      /support — Dukung proyek
      /cancel — Batalkan unduhan

    <b>Platform yang didukung</b> <i>(ketuk untuk membuka)</i>:
    <blockquote expandable>
    <b>Musik:</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>Aku akan mencari lagu, sampul, dan semua tagnya.</i>

    <b>Video:</b>
      • YouTube (video, Shorts, audio hingga 100 MB, ⭐ 1 GB untuk Sponsor)
      • TikTok (video dan foto)
      • Douyin (video dan foto)
      • Instagram (Reels dan postingan)
      • Twitter / X (video dan gambar)
      • Reddit (semua media dalam postingan)

    <b>Seni:</b>
      • Pixiv
      • Pinterest
    </blockquote>

    🔍 <b>Langsung di chat mana saja:</b>
    { inline-rules }
    <i>Untuk menyimpan media dariku ke perpustakaan, balas dengan <code>/save &lt;nama&gt;</code>.</i>

    Kirim saja link-nya, sisanya biar aku yang urus.

processing = Sebentar, lagi kukerjakan... ⏳
added-to-queue = Kamu sudah kumasukkan ke antrean, masih ada { $count } di depan.
starting-download = Aku mulai mengunduh! 🚀
invalid-callback = Ups, tombol ini sudah nggak berfungsi, maaf ya.
url-expired = Link-nya sudah kedaluwarsa. Kirim yang baru, ya?
setting-changed = Sudah! *{ $setting }*: { $status }
premium-granted = Hore, kamu jadi Sponsor gratis! Unduh sepuasnya 🎉


# System & Payment
service-disabled = Layanan ini sedang dinonaktifkan sementara, maaf ya. Coba lagi nanti.
support-invoice-title = Donasi { $amount } ⭐
support-invoice-desc = Dukung pengembangan Charlotte!
support-success = Makasih banyak sudah mendukungku 🧡
support-invalid-amount = Jumlahnya harus antara 1 dan 100.000 Bintang. Coba lagi:
support-invalid-number = Masukkan angka antara 1 dan 100.000, ya:
payment-invalid-data = Ups, data pembayarannya nggak benar.
payment-invalid-format = Ups, format datanya nggak sesuai.
payment-link-expired = Link-nya sudah kedaluwarsa. Coba lagi, ya.
payment-success-download = Makasih sudah mendukungku! Aku mulai mengunduh...
payment-error-refund = Aku nggak berhasil memproses permintaanmu, maaf ya. Dananya sudah kukembalikan...
premium-expired = Masa Sponsor-mu sudah berakhir. Kamu bisa memperpanjangnya kapan saja 🌟
bot-ad-disable-alert = Untuk mematikan iklan bot, kamu perlu status Sponsor yang aktif (100 Bintang).
download-failed-refund = Aku nggak berhasil mengunduh, maaf ya. Bintangmu sudah kukembalikan.
not-your-request = Ini bukan permintaanmu.
action-cancelled = Dibatalkan.
banned-global = Kamu diblokir di semua chat.
banned-chat = Kamu diblokir di chat ini.
too-many-requests = Terlalu banyak permintaan berturut-turut, tunggu sebentar ya.
menu-not-yours = Menu ini bukan untukmu, maaf ya.
general-error = Ups, ada yang nggak beres. Coba lagi nanti, ya?
btn-close = ✕ Tutup

# YouTube Trim
yt-trim-sponsor-only = Potong video hanya tersedia untuk Sponsor.
yt-trim-ask-range = Kirim rentang waktu yang mau dipotong, misalnya <code>1:20-2:45</code> atau <code>90-165</code>. Kalau butuh ketepatan milidetik, tambahkan setelah koma: <code>1:20,250-1:22,5</code>
yt-trim-processing = Aku lagi memotong klipnya, tunggu sebentar ya...
yt-trim-out-of-bounds = Rentang ini melebihi durasi video ({ $duration }). Mau coba lagi?
yt-btn-full = 🎬 Video lengkap
yt-btn-trim-locked = ★ Potong video
yt-btn-cancel = Batal
yt-ask-quality = Pilih kualitas:
yt-btn-video = Unduh video
yt-btn-audio = Unduh audio
yt-btn-continue = Lanjut
yt-btn-advanced = Pengaturan lanjutan
yt-btn-trim = Potong video
yt-btn-trim-active = ✓ Potong video
yt-btn-back = Kembali
yt-label-channel = Channel: { $uploader }
yt-label-duration = Durasi: { $duration }

btn-add-group = ➕ Tambahkan ke grup
btn-my-settings = ⚙️ Pengaturanku
already-downloading = Aku lagi mengunduh sesuatu untukmu, tunggu sebentar ya 🐾


# Errors
error-invalid-url = Ups, ada yang nggak beres dengan link ini 🥺
error-private-content = Maaf ya, konten ini privat jadi aku nggak bisa mengaksesnya.
error-login-required = Ini cuma terlihat setelah masuk akun, sedangkan aku nggak pakai akun, maaf ya.
error-nsfw-sponsor-only = Ini konten 18+, aku cuma mengirimnya ke Sponsor.
error-nsfw-disabled = Konten 18+ dimatikan di chat ini. Bisa dinyalakan di /settings.
error-large-file = Filenya terlalu besar: aku bisa sampai 100 MB, atau 1 GB untuk Sponsor 😔
error-not-allowed = Maaf ya, fitur ini dimatikan di pengaturan chat ini.
error-internal = Ups, ada yang rusak di sisiku... Mau coba lagi nanti?
error-not-found = Aku sudah mencari ke mana-mana, tapi nggak menemukan apa pun dari link ini. Jangan-jangan sudah dihapus?
error-track-not-found = Lagunya ketemu, tapi nggak ada tempat untuk mengunduhnya, maaf ya 🥺
error-region-restricted = Maaf ya, konten ini diblokir di wilayahku, jadi aku nggak bisa mengambilnya.
error-age-restricted = Ini konten 18+ dan aku nggak bisa mengaksesnya, maaf ya 🙈
error-download-canceled = Oke, unduhannya sudah kuhentikan.
error-generic = Ups, ada yang nggak beres, maaf ya.
error-not-supported = Aku belum bisa mengunduh dari link ini, maaf ya. Mungkin ini halaman web, bukan filenya?
error-rate-limited = Layanannya memintaku menunggu sebentar. Mau coba lagi satu menit lagi?
error-queue-full = Sudah terlalu banyak link di antreanku. Kirim yang ini lagi nanti, ya?
error-preview-only = Aku cuma berhasil mengunduh cuplikan 30 detik, bukan lagu lengkapnya, maaf ya.

download-cancel = Aku batalkan! Sudah berhenti.
download-no-found = Hmm, nggak ada yang bisa dibatalkan di sini.
downloading-tracks = Aku sedang mengumpulkan lagu-lagunya...
download-stats = Sudah selesai: { $success } berhasil diunduh, { $failed } gagal.
all-tracks-success = Semua lagu berhasil diunduh, hore! 🎉
total-tracks = Total lagu: { $count }
release-date = Dirilis: { $date }
year = Tahun: { $year }
playlist-stopped = Unduhan playlist sudah kuhentikan.
skipped-track = Aku melewati lagu: { $title }
yt-btn-topich = TOPICH
yt-sponsor-only = Fitur ini khusus Sponsor, maaf ya!

# Sponsor & Support
support-text =
    Charlotte adalah proyek nirlaba yang berjalan berkat semangat. Aku membantu menyimpan dan mengunduh media tanpa iklan dan batasan.

    Biaya server sekitar 12€ per bulan dan dibayar dari kantong sendiri. Bot ini akan selalu gratis dan terbuka untuk semua orang.

    <b>Keuntungan menjadi Sponsor:</b>
    • YouTube: video hingga 1 GB, bukan 100 MB
    • YouTube: TOPICH, kualitas tertinggi dalam file asli
    • YouTube: potong video sebelum dikirim
    • Instagram dan TikTok dengan kualitas lebih baik
    • Media NSFW dari Twitter, Reddit, dan Pixiv
    • Hingga 1.000 media tersimpan, bukan 200

    <b>Cara mengumpulkan Bintang:</b>
    Semua Bintang yang kamu kirim masuk ke tabungan, bahkan 10 atau 50. Setiap 100 ⭐ memberi 30 hari status Sponsor. Kalau masih aktif, hari-harinya ditambahkan ke masa aktif sekarang. Berapa pun donasimu, namamu akan muncul di papan apresiasi.{ $status }

    Setiap dukungan sangat berarti, makasih sudah menemaniku ⭐

support-status-lifetime =
    ⭐ <b>Statusmu:</b> Sponsor (selamanya)

support-status-active =
    ⭐ <b>Statusmu:</b> Sponsor (hingga { $date })
    Tabungan: { $progress }/100 ⭐ menuju perpanjangan berikutnya

support-status-progress =
    Tabungan: { $progress }/100 ⭐ menuju status Sponsor

support-btn-sponsor = ⭐ Sponsor 30 hari (100 ⭐)
support-btn-coffee = ☕ Traktir kopi
support-btn-stars = ⭐ Kirim Bintang
support-btn-supporters = 🤍 Papan apresiasi
support-btn-back = 🔙 Kembali

support-wall-empty =
    <b>Papan apresiasi</b>

    Belum ada siapa-siapa di sini. Tapi kamu bisa jadi orang pertama yang mendukungku dan muncul di daftar ini ⭐

support-wall-text =
    <b>Papan apresiasi</b>

    Makasih untuk semua yang membantuku terus bekerja dan berkembang:

    { $supporters }

    Dukungan kalian sangat berarti ⭐

support-choose-stars = Pilih berapa Bintang yang mau kamu kirim untuk mendukungku:
support-stars-ten = ⭐ 10 Bintang
support-stars-fifty = ⭐ 50 Bintang
support-stars-hundred = ⭐ 100 Bintang
support-stars-custom = ✏️ Jumlah lain

support-custom-prompt = Ketik jumlah Bintang yang mau kamu kirim (1 hingga 100.000):

support-success-sponsor =
    Makasih banyak untuk { $stars } ⭐!
    Status Sponsor aktif selama { $days } hari (hingga { $date }). Namamu sudah ditambahkan ke papan apresiasi.

support-success-tip =
    Makasih banyak untuk { $stars } ⭐!
    Dukunganmu sangat berarti. Tabungan: { $progress }/100 ⭐ menuju status Sponsor.

# Report command
report-reply-required = Balas pesanku yang bermasalah dengan perintah <code>/report</code>.
report-not-bot-message = Perintah ini hanya berfungsi saat membalas pesanku 🐾
report-success = Makasih sudah melapor! Sudah kusampaikan semuanya ke pengembang, nanti kami cek 🧡
error-send-failed = Ups, Telegram menolak file ini. Mau coba lagi?
error-no-media-rights = Ups, aku nggak diizinkan mengirim media di sini. Minta admin memberiku izin, sementara itu aku bisa kirim lewat chat pribadi.
btn-get-in-dm = 📩 Terima di chat pribadi
dm-expired = Ups, aku sudah lupa apa yang ada di sini, sudah terlalu lama. Kirim link-nya lagi, ya?
yt-trim-invalid-format = Aku nggak bisa membaca format ini. Masukkan AWAL-AKHIR, misalnya <code>1:30-2:45</code>, dan milidetik setelah koma: <code>1:30,250-2:45</code>. Mau coba lagi?

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = Aku sedang mengantre, sebentar lagi giliran link-mu...
status-retrying-1 = Percobaan pertama belum berhasil, aku coba lagi...
status-retrying-access-denied-1 = Layanannya nggak mengizinkanku masuk. Aku mau mengadu dulu, sambil coba lagi...
status-retrying-access-denied-2 = Aksesnya ditutup, aku cari jalan lain...
status-retrying-rate-limited-1 = Layanannya memintaku menunggu, aku diam sebentar lalu coba lagi...
status-downloading-1 = Aku sedang mengunduh, butuh sedikit waktu...
status-processing-1 = Sudah kuunduh, tinggal merakit filenya...

# Tips after a download, see utils/tips.py
tip-share = Foto dan video terbaru dariku bisa kamu kirim ke chat mana pun: awali pesan dengan <code>@{ $bot_username }</code> lalu pilih file.
tip-save = Mau menyimpan file agar mudah dicari? Balas file itu dengan <code>/save nama</code>, lalu temukan di /saves.
tip-groups = Kamu bisa menambahkanku ke grup: kirim link di sana dan aku akan mengirim filenya ke semua orang.
tip-playlist = Kamu bisa mengirim link satu album atau playlist penuh, bukan cuma satu lagu.
tip-caption = Aku bisa menambahkan keterangan dari pembuat postingan, bahkan menerjemahkannya. Aktifkan per layanan di /settings.
tip-raw = Gambar dari X, Pinterest, dan Pixiv bisa kukirim sebagai file tanpa kompresi. Aktifkan di /settings.
tip-yt-audio = Dari YouTube kamu bisa ambil suaranya saja: pilih audio di menu bawah link.
tip-yt-quality = Mau memilih sendiri kualitas video YouTube? Ubah tampilan menu di /settings, bagian YouTube.
tip-yt-trim = Sebagai sponsor, kamu bisa memotong video YouTube. Aktifkan tampilan menu lanjutan di /settings.
tip-lossless = Aku bisa mencari versi lossless sebuah lagu. Aktifkan di /settings, tapi tidak selalu ketemu.
tip-covers = Aku bisa mengirim sampul lagu sebagai file terpisah. Aktifkan di /settings.
tip-cancel = Playlist ternyata terlalu panjang? <code>/cancel</code> menghentikan unduhan.
tip-report = Ada masalah dengan file? Balas dengan <code>/report</code> dan akan kusampaikan ke pengembang.
tip-silent = Aku bisa mengirim file tanpa suara notifikasi. Matikan notifikasi di /settings.
tips-btn-share = 📤 Kirim ke chat lain
tips-btn-off = 🔕 Jangan tampilkan
tips-off = Tips dimatikan. Kamu bisa menyalakannya lagi di /settings
