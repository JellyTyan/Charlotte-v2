settings-welcome = Hai! Di sini kamu bisa mengatur semuanya sesukamu.
settings-back = 🔙 Kembali
settings-title = Pengaturan
settings-no-permission = Ups, kamu nggak punya izin untuk mengubah pengaturan ini.
settings-saved = Pengaturannya sudah kuperbarui! ✨
settings-no-allowed-groups = Pengaturan ini nggak tersedia di grup, maaf ya.
settings-no-allowed-dm = Pengaturan ini nggak bisa diubah di chat pribadi.

btn-language = Bahasa
btn-title-language = Deskripsi
btn-blocked-services = Blokir layanan

btn-send-raw = { $is_enabled ->
    [true] 🟢 Sebagai file
    *[false] ⚪ Sebagai file
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 Sampul
    *[false] ⚪ Sampul
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 Reaksi
    *[false] ⚪ Reaksi
}
btn-negativity = { $is_enabled ->
    [true] 🟢 Reaksi pedas
    *[false] ⚪ Reaksi pedas
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 Terjemahan otomatis
    *[false] ⚪ Terjemahan otomatis
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 Deskripsi
    *[false] ⚪ Deskripsi
}
btn-notifications = { $is_enabled ->
    [true] 🟢 Notifikasi
    *[false] ⚪ Notifikasi
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 Playlist
    *[false] ⚪ Playlist
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = Aku akan mengirim media sebagai file supaya kualitasnya lebih baik.
desc-send-music-covers = Aku akan menyertakan sampul di setiap lagu.
desc-send-reactions = Aku akan memberi reaksi emoji supaya kamu bisa melihat prosesnya.
desc-negativity-mode = Aku akan memakai emoji yang sedikit lebih pedas saat bereaksi.
desc-send-notifications = Matikan kalau kamu ingin menerima media tanpa bunyi notifikasi.
desc-auto-caption = Aku akan memeriksa dan menambahkan deskripsi media sendiri.
desc-auto-translate-titles = Aku akan menerjemahkan deskripsi video ke bahasamu.
desc-allow-playlists = Aku akan mengunduh seluruh playlist, hati-hati dengan ini ya.
desc-allow-nsfw = Izinkan konten NSFW di chat ini.
desc-lossless-mode = Aku akan mencoba mencari versi lossless lagunya. Nggak janji berhasil, ya. Kalau nggak bisa diputar di Telegram Mac, unduh filenya dan buka di pemutar lain, ya.

setting-status-changed = { $is_enabled ->
    [true] *{ $setting_name }* sudah kuaktifkan!
    *[false] *{ $setting_name }* sudah kumatikan.
}

pick-language = Pilih bahasa 🌍
pick-title-language = Pilih bahasa deskripsi
language-changed = Sekarang aku berbicara dalam *{ $language }*!
language-updated = Bahasanya sudah kuubah.
title-language-changed = Mulai sekarang deskripsinya dalam *{ $language }*.
title-language-updated = Bahasa deskripsi sudah kuubah.
setting-updated = Sudah selesai, sudah kuperbarui.
invalid-setting = Hmm, aku nggak mengenal pengaturan ini.
error-updating = Aku nggak berhasil memperbaruinya, maaf ya. Coba lagi?
enabled = aktif
disabled = nonaktif
enable = Aktifkan
disable = Nonaktifkan
back = Kembali
service-status-changed = Layanan { $service } sekarang { $status }.
blocked = diblokir
unblocked = tidak diblokir
settings-not-found = Aku nggak menemukan pengaturan ini.
no-permission-service = Kamu nggak boleh mengubah pengaturan ini.
error-service-status = Aku nggak berhasil memperbarui status layanan, maaf ya.
current-status = Status sekarang: { $status }

btn-configure-services = ⚙️ Pengaturan layanan
settings-select-service = Pilih layanan yang mau diatur:
settings-service-title = **Pengaturan { $name }**
btn-lossless = { $is_enabled ->
    [true] 🟢 Tanpa penurunan kualitas (LOSSLESS)
    *[false] ⚪ Tanpa penurunan kualitas (LOSSLESS)
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 Layanan
    *[false] ⚪ Layanan
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 Kabar terbaru
    *[false] ⚪ Kabar terbaru
}
desc-news-spam = Izinkan aku mengirim kabar dan pembaruan untukmu.

btn-bot-sign = { $is_enabled ->
    [true] 🟢 Tanda tangan bot 🧡
    *[false] ⚪ Tanda tangan bot 🧡
}
desc-bot-sign = Tambahkan tanda tangan “Charlotte 🧡” ke media. Bisa dimatikan secara gratis.

btn-tips = { $is_enabled ->
    [true] 🟢 Tips
    *[false] ⚪ Tips
}
desc-tips = Sesekali setelah unduhan, tampilkan tips singkat tentang apa yang bisa kulakukan. Tips hilang sendiri dalam satu menit.

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 Link dalam teks
    *[false] ⚪ Link dalam teks
}
desc-detect-links-anywhere = Tanggapi link di dalam pesan. Kalau dimatikan, aku hanya akan membalas pesan berisi satu link tanpa teks lain.

btn-simple-mode = { $is_enabled ->
    [true] 🟢 Mode sederhana
    *[false] ⚪ Mode sederhana
}
desc-simple =
    Antarmuka YouTube sederhana:
    Aktif — hanya dua tombol (Video atau Audio), unduh kualitas tertinggi hingga 100 MB (1 GB untuk Sponsor).
    Nonaktif — pilih resolusi, potong video (untuk Sponsor).

btn-youtube-ui-mode = Antarmuka YouTube
yt-ui-mode-simple = Sederhana
yt-ui-mode-balance = Seimbang
yt-ui-mode-advanced = Lanjutan
desc-youtube-ui-mode =
    Pilih gaya antarmuka untuk mengunduh dari YouTube:

    • Sederhana — 2 tombol (Video / Audio), unduh sekali ketuk.
    • Seimbang — tombol kualitas terbaik sekali ketuk dan akses ke pengaturan lanjutan.
    • Lanjutan — pilih kualitas apa saja, trek audio, dan potong video (Trim).

btn-experimental = 🧪 Fitur baru
desc-experimental-features =
    Fitur eksperimental hanya bekerja di aplikasi resmi Telegram versi baru dan mungkin nggak stabil di versi lama atau aplikasi pihak ketiga.

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 Hanya terlihat olehmu
    *[false] ⚪ Hanya terlihat olehmu
}
desc-ephemeral-messages = Kirim pesan sistem di grup sebagai pesan sementara yang hanya terlihat olehmu. Kalau dimatikan, aku mengirim pesan biasa yang terhapus otomatis.

btn-chat-banned-users = 🚫 Daftar blokir chat
desc-chat-banned-users = Kelola pengguna yang diblokir di chat ini.
cban-usage = Masukkan ID pengguna atau balas pesannya: <code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = Kamu nggak bisa memblokir diri sendiri.
cban-cannot-ban-admin = Kamu nggak bisa memblokir admin chat.
cban-cannot-ban-bot = Kamu nggak bisa memblokir bot.
cban-success = Pengguna <code>{ $user_id }</code> diblokir di chat ini.
cban-already-banned = Pengguna <code>{ $user_id }</code> sudah diblokir di chat ini sebelumnya.
cunban-usage = Masukkan ID pengguna atau balas pesannya: <code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = Pengguna <code>{ $user_id }</code> nggak diblokir di chat ini.
cunban-success = Blokir pengguna <code>{ $user_id }</code> di chat ini sudah dibuka.
cbanlist-empty = Nggak ada pengguna yang diblokir di chat ini.
cbanlist-title = <b>Daftar blokir chat:</b>
btn-unban-user = ❌ Buka blokir { $user_id }

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 Playlist
watch-btn-on = 🔔 Ikuti playlist ini
watch-btn-off = 🔕 Berhenti mengikuti
watch-btn-all = ⬇️ Unduh semua
watch-on = Aku ikuti! Kalau ada lagu baru, langsung kukirim ke sini. Aku mengeceknya beberapa kali sehari.
watch-off = Aku sudah nggak mengikuti playlist ini.
watch-limit = Kamu sudah mengikuti { $limit } playlist, itu batasnya. Kamu bisa menghapus sebagian di /settings
watch-limit-free = Kamu sudah mengikuti { $limit } playlist. Sponsor bisa mengikuti { $sponsor }. Kamu bisa menghapus sebagian di /settings
watch-expired = Tombol ini sudah kedaluwarsa. Kirim lagi tautan playlistnya, ya.
watch-new = 🔔 Ada yang baru di playlist { $title }
watch-many = 🔔 Lagu baru di playlist { $title }: { $count }. Mau diunduh?
watch-gone = Playlist { $title } sudah nggak bisa dibuka: dihapus atau dijadikan privat. Aku berhenti mengikutinya.
watch-nothing = Lagu-lagu ini sudah diunduh atau sudah nggak ada di playlist.
watch-list =
    🔔 Playlist yang kuikuti: { $count } dari { $limit }. Lagu baru kukirim ke sini.

    Ketuk playlist untuk berhenti mengikutinya.
watch-list-empty =
    🔔 Aku belum mengikuti playlist apa pun.

    Tambahkan lewat tombol di bawah: playlistnya nggak kuunduh, cuma lagu barunya yang kukirim. Kamu bisa memilih sampai { $limit } playlist.
watch-btn-add = ➕ Tambah playlist
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ Balas pesan ini dengan tautan playlist.
watch-added = 🔔 Aku mengikuti playlist { $title }! Jumlah lagu sekarang: { $count }.
watch-not-playlist = Ini bukan tautan playlist. Aku bisa mengikuti playlist dari Spotify, Apple Music, Deezer, YouTube Music, SoundCloud.
