msg-hello =
    Chào { $name }, rất vui được gặp bạn! 👋
    Gõ _/help_ nếu có gì chưa rõ nhé.
    Ghé @charlottesbasement, mình hay chia sẻ tin tức và mấy chuyện linh tinh ở đó.

msg-help =
    Đây là những gì mình làm được:
      /start — Menu chính
      /help — Trợ giúp
      /settings — Cài đặt
      /saves — Thư viện của mình
      /playlists — Playlist mình đang theo dõi
      /copy — Sao chép media vào bộ nhớ tạm
      /support — Ủng hộ dự án
      /cancel — Hủy tải xuống

    <b>Nền tảng hỗ trợ</b> <i>(bấm để mở rộng)</i>:
    <blockquote expandable>
    <b>Nhạc:</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>Mình sẽ tìm bài hát, ảnh bìa và đầy đủ thẻ thông tin.</i>

    <b>Video:</b>
      • YouTube (video, Shorts, âm thanh tối đa 100 MB, ⭐ 1 GB cho người tài trợ)
      • TikTok (video và ảnh)
      • Douyin (video và ảnh)
      • Instagram (Reels và bài đăng)
      • Twitter / X (video và ảnh)
      • Reddit (tất cả media trong bài đăng)

    <b>Nghệ thuật:</b>
      • Pixiv
      • Pinterest
    </blockquote>

    🔍 <b>Ngay trong mọi chat:</b>
    { inline-rules }
    <i>Để lưu media mình gửi vào thư viện, hãy trả lời bằng <code>/save &lt;tên&gt;</code>.</i>

    Cứ gửi link cho mình, mình lo phần còn lại.

processing = Một chút thôi, mình đang làm rồi... ⏳
added-to-queue = Mình đã xếp bạn vào hàng đợi, còn { $count } lượt phía trước.
starting-download = Mình bắt đầu tải nhé! 🚀
invalid-callback = Ôi, nút này không còn dùng được nữa, xin lỗi nha.
url-expired = Link hết hạn mất rồi, gửi mình link mới nhé?
setting-changed = Xong rồi! *{ $setting }*: { $status }
premium-granted = Hay quá, bạn được tặng gói tài trợ miễn phí rồi! Tải bao nhiêu tùy thích 🎉


# System & Payment
service-disabled = Dịch vụ này đang tạm tắt, xin lỗi nha. Thử lại sau một chút nhé.
support-invoice-title = Ủng hộ { $amount } ⭐
support-invoice-desc = Ủng hộ việc phát triển Charlotte nhé!
support-success = Cảm ơn bạn nhiều vì đã ủng hộ mình 🧡
support-invalid-amount = Số Sao phải từ 1 đến 100.000. Thử lại nhé:
support-invalid-number = Nhập một số từ 1 đến 100.000 nhé:
payment-invalid-data = Ôi, thông tin thanh toán không đúng rồi.
payment-invalid-format = Ôi, dữ liệu sai định dạng rồi.
payment-link-expired = Link hết hạn rồi, thử lại nhé.
payment-success-download = Cảm ơn bạn đã ủng hộ! Mình bắt đầu tải đây...
payment-error-refund = Mình không xử lý được yêu cầu, xin lỗi nha. Mình hoàn tiền rồi...
premium-expired = Gói tài trợ của bạn đã hết hạn. Bạn có thể gia hạn bất cứ lúc nào 🌟
bot-ad-disable-alert = Để tắt quảng cáo bot, bạn cần gói tài trợ đang hoạt động (100 Sao).
download-failed-refund = Mình không tải được, xin lỗi nha. Mình hoàn lại Sao rồi.
not-your-request = Đây không phải yêu cầu của bạn.
action-cancelled = Đã hủy.
banned-global = Bạn đã bị chặn ở mọi nơi.
banned-chat = Bạn đã bị chặn trong chat này.
too-many-requests = Nhiều yêu cầu liên tiếp quá, đợi một chút nhé.
menu-not-yours = Menu này không dành cho bạn, xin lỗi nha.
general-error = Ôi, có gì đó không ổn. Bạn thử lại sau nhé?
btn-close = ✕ Đóng

# YouTube Trim
yt-trim-sponsor-only = Chỉ người tài trợ mới có thể cắt video.
yt-trim-ask-range = Gửi mình khoảng thời gian muốn cắt, ví dụ <code>1:20-2:45</code> hoặc <code>90-165</code>. Nếu cần chính xác đến mili giây, thêm sau dấu phẩy: <code>1:20,250-1:22,5</code>
yt-trim-processing = Mình đang cắt clip, đợi một chút nhé...
yt-trim-out-of-bounds = Khoảng này vượt quá thời lượng video ({ $duration }). Thử lại nhé?
yt-btn-full = 🎬 Toàn bộ video
yt-btn-trim-locked = ★ Cắt video
yt-btn-cancel = Hủy
yt-ask-quality = Chọn chất lượng:
yt-btn-video = Tải video
yt-btn-audio = Tải âm thanh
yt-btn-continue = Tiếp tục
yt-btn-advanced = Cài đặt nâng cao
yt-btn-trim = Cắt video
yt-btn-trim-active = ✓ Cắt video
yt-btn-back = Quay lại
yt-label-channel = Kênh: { $uploader }
yt-label-duration = Thời lượng: { $duration }

btn-add-group = ➕ Thêm vào nhóm
btn-my-settings = ⚙️ Cài đặt của mình
already-downloading = Mình đang tải cho bạn rồi, đợi xíu nhé 🐾


# Errors
error-invalid-url = Ôi, link này có gì đó không ổn 🥺
error-private-content = Xin lỗi nha, nội dung này để riêng tư nên mình không vào được.
error-login-required = Phải đăng nhập mới xem được nội dung này, mà mình thì không dùng tài khoản, xin lỗi nha.
error-nsfw-sponsor-only = Đây là nội dung 18+, mình chỉ gửi cho người tài trợ thôi.
error-nsfw-disabled = Chat này đang tắt nội dung 18+. Có thể bật trong /settings.
error-large-file = Tệp lớn quá: mình gửi được tối đa 100 MB, hoặc 1 GB cho người tài trợ 😔
error-not-allowed = Xin lỗi nha, tính năng này đã bị tắt trong chat này.
error-internal = Ôi, mình gặp trục trặc rồi... Thử lại sau một chút nhé?
error-not-found = Mình tìm khắp nơi mà không thấy gì từ link này. Có khi nào nội dung bị xóa rồi không?
error-track-not-found = Mình tìm thấy bài hát rồi, nhưng không có chỗ nào để tải về, xin lỗi nha 🥺
error-region-restricted = Xin lỗi nha, nội dung này bị chặn ở khu vực của mình nên mình không lấy được.
error-age-restricted = Đây là nội dung 18+ và mình không truy cập được, xin lỗi nha 🙈
error-download-canceled = Được rồi, mình đã dừng tải.
error-generic = Ôi, có gì đó không ổn, xin lỗi nha.
error-not-supported = Mình chưa biết cách tải từ link này, xin lỗi nha. Có khi đây là trang web chứ không phải tệp?
error-rate-limited = Dịch vụ bảo mình đợi một chút. Bạn thử lại sau một phút nhé?
error-queue-full = Mình đang có quá nhiều link chờ rồi. Lát nữa bạn gửi lại link này nhé?
error-preview-only = Mình chỉ tải được đoạn nghe thử 30 giây, không phải cả bài, xin lỗi nha.

download-cancel = Mình hủy nhé! Đã dừng rồi.
download-no-found = Ừm, ở đây chẳng có gì để hủy cả.
downloading-tracks = Mình đang gom các bài hát...
download-stats = Xong rồi: tải được { $success }, chưa được { $failed }.
all-tracks-success = Tải được tất cả bài hát rồi, hay quá! 🎉
total-tracks = Tổng số bài hát: { $count }
release-date = Phát hành: { $date }
year = Năm: { $year }
playlist-stopped = Mình đã dừng tải playlist.
skipped-track = Mình bỏ qua bài hát: { $title }
yt-btn-topich = TOPICH
yt-sponsor-only = Tính năng này chỉ dành cho người tài trợ, xin lỗi nha!

# Sponsor & Support
support-text =
    Charlotte là dự án phi lợi nhuận được duy trì bằng đam mê. Mình giúp bạn lưu và tải media không quảng cáo hay giới hạn.

    Máy chủ tốn khoảng 12€ mỗi tháng, chi phí do đội ngũ tự bỏ tiền túi. Bot sẽ luôn miễn phí và mở cho mọi người.

    <b>Quyền lợi tài trợ:</b>
    • YouTube: video tối đa 1 GB thay vì 100 MB
    • YouTube: TOPICH, tệp gốc với chất lượng cao nhất
    • YouTube: cắt video trước khi gửi
    • Instagram và TikTok với chất lượng tốt hơn
    • Media NSFW từ Twitter, Reddit và Pixiv
    • Lưu tối đa 1.000 mục thay vì 200

    <b>Cách tích lũy Sao:</b>
    Mọi Sao bạn gửi đều được cộng vào quỹ, kể cả 10 hay 50 Sao. Mỗi 100 ⭐ cho bạn 30 ngày tài trợ; nếu gói đang hoạt động, số ngày sẽ được cộng thêm vào thời hạn hiện tại. Chỉ cần ủng hộ một lần, tên bạn sẽ xuất hiện trên bảng tri ân.{ $status }

    Mọi sự ủng hộ đều quý giá, cảm ơn bạn đã ở bên mình ⭐

support-status-lifetime =
    ⭐ <b>Trạng thái của bạn:</b> Người tài trợ (vĩnh viễn)

support-status-active =
    ⭐ <b>Trạng thái của bạn:</b> Người tài trợ (đến { $date })
    Đã tích lũy: { $progress }/100 ⭐ để gia hạn tiếp

support-status-progress =
    Đã tích lũy: { $progress }/100 ⭐ để trở thành người tài trợ

support-btn-sponsor = ⭐ Tài trợ 30 ngày (100 ⭐)
support-btn-coffee = ☕ Mời mình cà phê
support-btn-stars = ⭐ Gửi Sao
support-btn-supporters = 🤍 Bảng tri ân
support-btn-back = 🔙 Quay lại

support-wall-empty =
    <b>Bảng tri ân</b>

    Chưa có ai ở đây. Nhưng bạn có thể là người đầu tiên ủng hộ mình và xuất hiện trong danh sách này ⭐

support-wall-text =
    <b>Bảng tri ân</b>

    Cảm ơn tất cả những ai giúp mình tiếp tục hoạt động và phát triển:

    { $supporters }

    Sự ủng hộ của mọi người có ý nghĩa rất lớn ⭐

support-choose-stars = Chọn số Sao bạn muốn gửi để ủng hộ mình:
support-stars-ten = ⭐ 10 Sao
support-stars-fifty = ⭐ 50 Sao
support-stars-hundred = ⭐ 100 Sao
support-stars-custom = ✏️ Số khác

support-custom-prompt = Nhập số Sao bạn muốn gửi (từ 1 đến 100.000):

support-success-sponsor =
    Cảm ơn bạn thật nhiều vì { $stars } ⭐!
    Gói tài trợ đã được bật trong { $days } ngày (đến { $date }). Tên bạn đã có trên bảng tri ân.

support-success-tip =
    Cảm ơn bạn thật nhiều vì { $stars } ⭐!
    Sự ủng hộ của bạn rất quý giá. Đã tích lũy { $progress }/100 ⭐ để trở thành người tài trợ.

# Report command
report-reply-required = Trả lời tin nhắn bị lỗi của mình bằng lệnh <code>/report</code> nhé.
report-not-bot-message = Lệnh này chỉ dùng khi trả lời tin nhắn của mình 🐾
report-success = Cảm ơn bạn đã báo lỗi! Mình đã gửi mọi thứ cho nhà phát triển, sẽ sớm xem xét nhé 🧡
error-send-failed = Ôi, Telegram không nhận tệp này. Thử lại nhé?
error-no-media-rights = Ôi, mình không được phép gửi media ở đây. Nhờ quản trị viên cấp quyền cho mình nhé, còn giờ mình có thể gửi riêng cho bạn.
btn-get-in-dm = 📩 Nhận qua chat riêng
dm-expired = Ôi, lâu quá nên mình không nhớ ở đây có gì nữa. Gửi lại link cho mình nhé?
yt-trim-invalid-format = Mình không đọc được định dạng này. Nhập BẮT ĐẦU-KẾT THÚC, ví dụ <code>1:30-2:45</code>, và thêm mili giây sau dấu phẩy: <code>1:30,250-2:45</code>. Thử lại nhé?

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = Mình đang xếp hàng, sắp đến lượt link của bạn rồi...
status-retrying-1 = Lần đầu chưa được, mình thử lại đây...
status-retrying-access-denied-1 = Dịch vụ không cho mình vào. Mình đi than phiền chút, nhưng vẫn thử lại nhé...
status-retrying-access-denied-2 = Bị chặn truy cập rồi, mình đang tìm đường khác...
status-retrying-rate-limited-1 = Dịch vụ bảo đợi, mình im lặng một chút rồi thử lại nhé...
status-downloading-1 = Mình đang tải, sẽ mất một chút thời gian...
status-processing-1 = Tải xong rồi, mình chỉ còn ghép tệp lại thôi...

# Tips after a download, see utils/tips.py
tip-share = Bạn có thể gửi ảnh và video gần đây của mình vào bất kỳ chat nào: bắt đầu tin nhắn bằng <code>@{ $bot_username }</code> rồi chọn tệp.
tip-save = Muốn giữ một tệp để dùng lại? Trả lời tệp đó bằng <code>/save tên</code>, rồi tìm lại trong /saves.
tip-groups = Bạn có thể thêm mình vào nhóm: gửi link vào đó và mình sẽ gửi tệp cho mọi người.
tip-playlist = Bạn có thể gửi link của cả album hoặc playlist, không chỉ một bài.
tip-caption = Mình có thể thêm chú thích của tác giả vào bài đăng và cả dịch nó. Bật cho từng dịch vụ trong /settings.
tip-raw = Mình có thể gửi ảnh từ X, Pinterest và Pixiv dưới dạng tệp, không nén. Bật trong /settings.
tip-yt-audio = Với YouTube, bạn có thể chỉ lấy âm thanh: chọn audio trong menu dưới link.
tip-yt-quality = Muốn tự chọn chất lượng video YouTube? Đổi kiểu menu trong /settings, mục YouTube.
tip-yt-trim = Là nhà tài trợ, bạn có thể cắt video YouTube. Bật kiểu menu nâng cao trong /settings.
tip-lossless = Mình có thể tìm bản lossless của bài hát. Bật trong /settings, nhưng không phải lúc nào cũng tìm được.
tip-covers = Mình có thể gửi ảnh bìa bài hát thành tệp riêng. Bật trong /settings.
tip-cancel = Playlist quá dài? <code>/cancel</code> sẽ dừng tải.
tip-report = Tệp có vấn đề? Trả lời tệp đó bằng <code>/report</code>, mình sẽ báo cho nhà phát triển.
tip-silent = Mình có thể gửi tệp không kèm âm báo. Tắt thông báo trong /settings.
tips-btn-share = 📤 Gửi sang chat khác
tips-btn-off = 🔕 Không hiện nữa
tips-off = Đã tắt mẹo. Bạn có thể bật lại trong /settings
