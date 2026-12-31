settings-welcome = Chào bạn! Ở đây bạn có thể tùy chỉnh mọi thứ theo ý mình.
settings-back = 🔙 Quay lại
settings-title = Cài đặt
settings-no-permission = Ôi, bạn không có quyền đổi những cài đặt này.
settings-saved = Mình cập nhật cài đặt rồi! ✨
settings-no-allowed-groups = Cài đặt này không dùng được trong nhóm, xin lỗi nha.
settings-no-allowed-dm = Không thể đổi cài đặt này trong chat riêng.

btn-language = Ngôn ngữ
btn-title-language = Mô tả
btn-blocked-services = Chặn dịch vụ

btn-send-raw = { $is_enabled ->
    [true] 🟢 Gửi dạng tệp
    *[false] ⚪ Gửi dạng tệp
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 Ảnh bìa
    *[false] ⚪ Ảnh bìa
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 Cảm xúc
    *[false] ⚪ Cảm xúc
}
btn-negativity = { $is_enabled ->
    [true] 🟢 Cảm xúc hơi gắt
    *[false] ⚪ Cảm xúc hơi gắt
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 Tự dịch
    *[false] ⚪ Tự dịch
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 Mô tả
    *[false] ⚪ Mô tả
}
btn-notifications = { $is_enabled ->
    [true] 🟢 Thông báo
    *[false] ⚪ Thông báo
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 Playlist
    *[false] ⚪ Playlist
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = Mình sẽ gửi media dưới dạng tệp để có chất lượng tốt hơn.
desc-send-music-covers = Mình sẽ đính kèm ảnh bìa cho mỗi bài hát.
desc-send-reactions = Mình sẽ thả cảm xúc để bạn biết mình đang làm đến đâu.
desc-negativity-mode = Mình sẽ dùng emoji hơi tinh nghịch, có chút gắt hơn khi thả cảm xúc.
desc-send-notifications = Tắt nếu bạn muốn nhận media không kèm âm báo.
desc-auto-caption = Mình sẽ tự kiểm tra và thêm mô tả cho media.
desc-auto-translate-titles = Mình sẽ dịch mô tả video sang ngôn ngữ của bạn.
desc-allow-playlists = Mình sẽ tải cả playlist, nhớ cẩn thận nhé.
desc-allow-nsfw = Cho phép nội dung NSFW trong chat này.
desc-lossless-mode = Mình sẽ thử tìm bản lossless của bài hát. Không chắc tìm được đâu nha. Nếu Telegram trên Mac không phát được, hãy tải tệp về và mở bằng trình phát khác nha.

setting-status-changed = { $is_enabled ->
    [true] Mình đã bật *{ $setting_name }*!
    *[false] Mình đã tắt *{ $setting_name }*.
}

pick-language = Chọn ngôn ngữ 🌍
pick-title-language = Chọn ngôn ngữ mô tả
language-changed = Giờ mình nói *{ $language }* rồi!
language-updated = Mình đã đổi ngôn ngữ.
title-language-changed = Từ giờ mô tả sẽ dùng *{ $language }*.
title-language-updated = Mình đã đổi ngôn ngữ mô tả.
setting-updated = Xong rồi, mình cập nhật rồi.
invalid-setting = Ừm, mình không biết cài đặt này.
error-updating = Mình không cập nhật được, xin lỗi nha. Thử lại nhé?
enabled = đã bật
disabled = đã tắt
enable = Bật
disable = Tắt
back = Quay lại
service-status-changed = Dịch vụ { $service } hiện { $status }.
blocked = đã chặn
unblocked = đã bỏ chặn
settings-not-found = Mình không tìm thấy những cài đặt này.
no-permission-service = Bạn không được đổi những cài đặt này.
error-service-status = Mình không cập nhật được trạng thái dịch vụ, xin lỗi nha.
current-status = Trạng thái hiện tại: { $status }

btn-configure-services = ⚙️ Cài đặt dịch vụ
settings-select-service = Chọn dịch vụ muốn cài đặt:
settings-service-title = **Cài đặt { $name }**
btn-lossless = { $is_enabled ->
    [true] 🟢 Không giảm chất lượng (LOSSLESS)
    *[false] ⚪ Không giảm chất lượng (LOSSLESS)
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 Dịch vụ
    *[false] ⚪ Dịch vụ
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 Tin tức
    *[false] ⚪ Tin tức
}
desc-news-spam = Cho phép mình gửi tin tức và cập nhật cho bạn.

btn-bot-sign = { $is_enabled ->
    [true] 🟢 Chữ ký bot 🧡
    *[false] ⚪ Chữ ký bot 🧡
}
desc-bot-sign = Thêm chữ ký “Charlotte 🧡” vào media. Bạn có thể tắt miễn phí.

btn-tips = { $is_enabled ->
    [true] 🟢 Mẹo
    *[false] ⚪ Mẹo
}
desc-tips = Thỉnh thoảng sau khi tải xong, hiện một mẹo ngắn về những gì mình làm được. Mẹo tự biến mất sau một phút.

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 Link trong tin nhắn
    *[false] ⚪ Link trong tin nhắn
}
desc-detect-links-anywhere = Phản hồi link nằm trong tin nhắn. Nếu tắt, mình chỉ trả lời tin nhắn có đúng một link và không có gì khác.

btn-simple-mode = { $is_enabled ->
    [true] 🟢 Chế độ đơn giản
    *[false] ⚪ Chế độ đơn giản
}
desc-simple =
    Giao diện YouTube đơn giản:
    Bật — chỉ hai nút (Video hoặc Âm thanh), tải chất lượng cao nhất tối đa 100 MB (1 GB cho người tài trợ).
    Tắt — chọn độ phân giải, cắt video (cho người tài trợ).

btn-youtube-ui-mode = Giao diện YouTube
yt-ui-mode-simple = Đơn giản
yt-ui-mode-balance = Cân bằng
yt-ui-mode-advanced = Nâng cao
desc-youtube-ui-mode =
    Chọn kiểu giao diện tải từ YouTube:

    • Đơn giản — 2 nút (Video / Âm thanh), tải bằng một lần bấm.
    • Cân bằng — nút chọn chất lượng tốt nhất bằng một lần bấm và truy cập cài đặt nâng cao.
    • Nâng cao — chọn mọi chất lượng, luồng âm thanh và cắt video (Trim).

btn-experimental = 🧪 Tính năng mới
desc-experimental-features =
    Các tính năng thử nghiệm chỉ hoạt động trong ứng dụng Telegram chính thức phiên bản mới và có thể không ổn định trong bản cũ hoặc ứng dụng bên thứ ba.

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 Chỉ mình bạn thấy
    *[false] ⚪ Chỉ mình bạn thấy
}
desc-ephemeral-messages = Gửi tin nhắn hệ thống trong nhóm dưới dạng tin nhắn tạm thời chỉ bạn thấy. Nếu tắt, mình gửi tin nhắn thường có tự động xóa.

btn-chat-banned-users = 🚫 Danh sách chặn của chat
desc-chat-banned-users = Quản lý người dùng bị chặn trong chat này.
cban-usage = Nhập ID người dùng hoặc trả lời tin nhắn của họ: <code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = Bạn không thể tự chặn mình.
cban-cannot-ban-admin = Bạn không thể chặn quản trị viên chat.
cban-cannot-ban-bot = Bạn không thể chặn bot.
cban-success = Người dùng <code>{ $user_id }</code> đã bị chặn trong chat này.
cban-already-banned = Người dùng <code>{ $user_id }</code> đã bị chặn trong chat này từ trước.
cunban-usage = Nhập ID người dùng hoặc trả lời tin nhắn của họ: <code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = Người dùng <code>{ $user_id }</code> không bị chặn trong chat này.
cunban-success = Người dùng <code>{ $user_id }</code> đã được bỏ chặn trong chat này.
cbanlist-empty = Chat này không có người dùng nào bị chặn.
cbanlist-title = <b>Danh sách chặn của chat:</b>
btn-unban-user = ❌ Bỏ chặn { $user_id }

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 Playlist
watch-btn-on = 🔔 Theo dõi playlist
watch-btn-off = 🔕 Bỏ theo dõi
watch-btn-all = ⬇️ Tải tất cả
watch-on = Mình đang theo dõi rồi! Có bài mới là mình gửi vào đây. Mình kiểm tra vài lần mỗi ngày.
watch-off = Mình không theo dõi playlist này nữa.
watch-limit = Bạn đang theo dõi { $limit } playlist, đó là tối đa rồi. Có thể bỏ bớt trong /settings
watch-limit-free = Bạn đang theo dõi { $limit } playlist. Người tài trợ được theo dõi { $sponsor }. Có thể bỏ bớt trong /settings
watch-expired = Nút này hết hạn rồi. Gửi lại link playlist cho mình nhé.
watch-new = 🔔 Có bài mới trong playlist { $title }
watch-many = 🔔 Số bài mới trong playlist { $title }: { $count }. Tải về nhé?
watch-gone = Playlist { $title } không mở được nữa: đã bị xóa hoặc chuyển sang riêng tư. Mình ngừng theo dõi rồi.
watch-nothing = Các bài này đã được tải hoặc không còn trong playlist.
watch-list =
    🔔 Playlist mình đang theo dõi: { $count }/{ $limit }. Bài mới mình gửi vào đây.

    Chạm vào playlist để bỏ theo dõi.
watch-list-empty =
    🔔 Mình chưa theo dõi playlist nào.

    Thêm playlist bằng nút bên dưới: mình không tải nó, chỉ gửi các bài mới. Bạn chọn được tối đa { $limit } playlist.
watch-btn-add = ➕ Thêm playlist
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ Trả lời tin nhắn này bằng link playlist nhé.
watch-added = 🔔 Mình đang theo dõi playlist { $title }! Số bài hiện có: { $count }.
watch-not-playlist = Đây không phải link playlist. Mình theo dõi được playlist từ Spotify, Apple Music, Deezer, YouTube Music, SoundCloud.
