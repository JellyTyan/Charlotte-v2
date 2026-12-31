settings-welcome = سلام! اینجا می‌تونی همه‌چیز رو مطابق سلیقه‌ت تنظیم کنی، راحت باش.
settings-back = 🔙 بازگشت
settings-title = تنظیمات
settings-no-permission = ای وای، دسترسی لازم برای تغییر این تنظیمات رو نداری.
settings-saved = تنظیمات به‌روز شد! ✨
settings-no-allowed-groups = این تنظیم در گروه‌ها در دسترس نیست، ببخشید.
settings-no-allowed-dm = این تنظیم در پیام خصوصی قابل تغییر نیست.

btn-language = زبان
btn-title-language = توضیحات
btn-blocked-services = مسدودسازی سرویس‌ها

btn-send-raw = { $is_enabled ->
    [true] 🟢 به صورت فایل
    *[false] ⚪ به صورت فایل
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 کاورها
    *[false] ⚪ کاورها
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 واکنش‌ها
    *[false] ⚪ واکنش‌ها
}
btn-negativity = { $is_enabled ->
    [true] 🟢 حالت شوخ
    *[false] ⚪ حالت شوخ
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 ترجمه
    *[false] ⚪ ترجمه
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 توضیحات
    *[false] ⚪ توضیحات
}
btn-notifications = { $is_enabled ->
    [true] 🟢 اعلان‌ها
    *[false] ⚪ اعلان‌ها
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 پلی‌لیست‌ها
    *[false] ⚪ پلی‌لیست‌ها
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = رسانه‌ها رو به صورت فایل می‌فرستم — این‌طوری کیفیتشون عالی می‌مونه.
desc-send-music-covers = به هر آهنگ، کاور آلبوم رو اضافه می‌کنم.
desc-send-reactions = ایموجی واکنش می‌ذارم تا بتونی روند پیشرفت رو ببینی.
desc-negativity-mode = از ایموجی‌های کمی شیطنت‌آمیزتر در واکنش‌ها استفاده می‌کنم.
desc-send-notifications = اگر می‌خوای رسانه‌ها بی‌صدا برات ارسال بشن، این رو خاموش کن.
desc-auto-caption = خودم بررسی می‌کنم و به رسانه‌ها توضیحات اضافه می‌کنم.
desc-auto-translate-titles = توضیحات ویدیوها رو به زبان تو ترجمه می‌کنم.
desc-allow-playlists = دانلود کل پلی‌لیست — فقط حواست به حجمش باشه.
desc-allow-nsfw = اجازه ارسال محتوای NSFW در این چت.
desc-lossless-mode = سعی می‌کنم نسخه lossless آهنگ رو پیدا کنم. البته تضمین نمی‌کنم بشه. اگه توی تلگرام مک پخش نشد، فایل رو دانلود کن و با یه پخش‌کننده دیگه بازش کن.

setting-status-changed = { $is_enabled ->
    [true] *{ $setting_name }* فعال شد!
    *[false] *{ $setting_name }* غیرفعال شد.
}

pick-language = زبان رو انتخاب کن 🌍
pick-title-language = زبان توضیحات رو انتخاب کن
language-changed = از حالا به زبان *{ $language }* صحبت می‌کنم!
language-updated = زبان به‌روز شد.
title-language-changed = از حالا توضیحات به زبان *{ $language }* خواهد بود.
title-language-updated = زبان توضیحات به‌روز شد.
setting-updated = انجام شد، به‌روزرسانی کردم.
invalid-setting = اوم، من این تنظیم رو نمی‌شناسم.
error-updating = نتونستم به‌روزرسانی کنم، ببخشید. دوباره امتحان کنیم؟
enabled = فعال
disabled = غیرفعال
enable = فعال کردن
disable = غیرفعال کردن
back = بازگشت
service-status-changed = سرویس { $service } اکنون { $status } شد.
blocked = مسدود شد
unblocked = رفع مسدودیت شد
settings-not-found = این تنظیمات رو پیدا نکردم.
no-permission-service = تو اجازه تغییر این تنظیمات رو نداری.
error-service-status = تغییر وضعیت سرویس ناموفق بود، ببخشید.
current-status = وضعیت کنونی: { $status }

btn-configure-services = ⚙️ تنظیمات سرویس‌ها
settings-select-service = سرویس مورد نظرت رو برای تنظیم انتخاب کن:
settings-service-title = **تنظیمات { $name }**
btn-lossless = { $is_enabled ->
    [true] 🟢 بدون افت کیفیت (LOSSLESS)
    *[false] ⚪ بدون افت کیفیت (LOSSLESS)
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 سرویس
    *[false] ⚪ سرویس
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 خبرنامه
    *[false] ⚪ خبرنامه
}
desc-news-spam = اجازه بده اخبار و به‌روزرسانی‌ها رو برات بفرستم.

btn-bot-sign = { $is_enabled ->
    [true] 🟢 امضای بات 🧡
    *[false] ⚪ امضای بات 🧡
}
desc-bot-sign = افزودن امضای «Charlotte 🧡» به رسانه‌ها. غیرفعال کردنش کاملاً رایگانه.

btn-tips = { $is_enabled ->
    [true] 🟢 نکته‌ها
    *[false] ⚪ نکته‌ها
}
desc-tips = گاهی بعد از دانلود، یک نکتهٔ کوتاه دربارهٔ کارهایی که بلدم نشان بده. بعد از یک دقیقه خودش ناپدید می‌شود.

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 لینک در متن
    *[false] ⚪ لینک در متن
}
desc-detect-links-anywhere = به لینک‌های داخل پیام واکنش نشون بده. اگه خاموشش کنی، فقط به پیام‌هایی جواب می‌دم که فقط یک لینک باشن.

btn-simple-mode = { $is_enabled ->
    [true] 🟢 حالت ساده
    *[false] ⚪ حالت ساده
}
desc-simple =
    رابط کاربری ساده یوتیوب:
    روشن — فقط دو دکمه (ویدیو یا صوت)، دانلود با بالاترین کیفیت تا ۱۰۰ مگابایت (تا ۱ گیگابایت برای حامیان).
    خاموش — انتخاب رزولوشن، برش ویدیو (مخصوص حامیان).

btn-youtube-ui-mode = رابط کاربری یوتیوب
yt-ui-mode-simple = ساده
yt-ui-mode-balance = متعادل
yt-ui-mode-advanced = پیشرفته
desc-youtube-ui-mode =
    سبک رابط کاربری را برای دانلود از یوتیوب انتخاب کن:

    • ساده — ۲ دکمه (ویدیو / صوت)، دانلود با یک کلیک.
    • متعادل — دکمه‌های بهترین کیفیت با یک کلیک + دسترسی به تنظیمات پیشرفته.
    • پیشرفته — انتخاب هر کیفیتی، ترک صوتی و برش ویدیو (Trim).

btn-experimental = 🧪 قابلیت‌های جدید
desc-experimental-features =
    قابلیت‌های آزمایشی فقط در نسخه‌های جدید و رسمی تلگرام کار می‌کنن و ممکنه در نسخه‌های قدیمی یا غیررسمی درست کار نکنن.

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 فقط برای تو دیده می‌شه
    *[false] ⚪ فقط برای تو دیده می‌شه
}
desc-ephemeral-messages = ارسال پیام‌های سیستمی در گروه‌ها به صورت پیام موقت که فقط برای خودت قابل دیدنه. اگر خاموش باشه، پیام‌های عادی با حذف خودکار می‌فرستم.
btn-chat-banned-users = 🚫 لیست مسدودشده‌ها
desc-chat-banned-users = مدیریت کاربران مسدودشده در این گفتگو.
cban-usage = شناسه کاربر رو بنویس یا به پیامش پاسخ بده: <code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = نمی‌تونی خودت رو مسدود کنی.
cban-cannot-ban-admin = نمی‌تونی مدیرهای گروه رو مسدود کنی.
cban-cannot-ban-bot = نمی‌تونی ربات رو مسدود کنی.
cban-success = کاربر <code>{ $user_id }</code> در این گفتگو مسدود شد.
cban-already-banned = کاربر <code>{ $user_id }</code> از قبل در این گفتگو مسدوده.
cunban-usage = شناسه کاربر رو بنویس یا به پیامش پاسخ بده: <code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = کاربر <code>{ $user_id }</code> در این گفتگو مسدود نیست.
cunban-success = کاربر <code>{ $user_id }</code> در این گفتگو رفع مسدودیت شد.
cbanlist-empty = هیچ کاربر مسدودشده‌ای در این گفتگو نیست.
cbanlist-title = <b>لیست مسدودشده‌های گفتگو:</b>
btn-unban-user = ❌ رفع مسدودیت { $user_id }

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 پلی‌لیست‌ها
watch-btn-on = 🔔 دنبال کردن پلی‌لیست
watch-btn-off = 🔕 دنبال نکن
watch-btn-all = ⬇️ دانلود همه
watch-on = حواسم بهش هست! هر وقت آهنگ جدیدی اضافه بشه، همین‌جا می‌فرستمش. روزی چند بار سر می‌زنم.
watch-off = دیگه این پلی‌لیست رو دنبال نمی‌کنم.
watch-limit = الان { $limit } پلی‌لیست رو دنبال می‌کنی و این حداکثره. از /settings می‌تونی چندتا رو حذف کنی
watch-limit-free = الان { $limit } پلی‌لیست رو دنبال می‌کنی. حامی‌ها می‌تونن { $sponsor } تا داشته باشن. از /settings می‌تونی چندتا رو حذف کنی
watch-expired = این دکمه قدیمی شده. لینک پلی‌لیست رو دوباره بفرست.
watch-new = 🔔 تازه‌های پلی‌لیست { $title }
watch-many = 🔔 آهنگ‌های جدید پلی‌لیست { $title }: { $count }. دانلودشون کنم؟
watch-gone = پلی‌لیست { $title } دیگه باز نمی‌شه: حذف یا خصوصی شده. دیگه دنبالش نمی‌کنم.
watch-nothing = این آهنگ‌ها قبلاً دانلود شدن یا دیگه توی پلی‌لیست نیستن.
watch-list =
    🔔 پلی‌لیست‌هایی که دنبال می‌کنم: { $count } از { $limit }. آهنگ‌های جدید رو همین‌جا می‌فرستم.

    برای دنبال نکردن، روی پلی‌لیست بزن.
watch-list-empty =
    🔔 هنوز هیچ پلی‌لیستی رو دنبال نمی‌کنم.

    با دکمهٔ پایین یکی اضافه کن: دانلودش نمی‌کنم، فقط آهنگ‌های جدیدش رو می‌فرستم. حداکثر { $limit } پلی‌لیست.
watch-btn-add = ➕ افزودن پلی‌لیست
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ لینک پلی‌لیست رو در جواب همین پیام بفرست.
watch-added = 🔔 دارم پلی‌لیست { $title } رو دنبال می‌کنم! تعداد آهنگ‌های فعلی: { $count }.
watch-not-playlist = این لینک پلی‌لیست نیست. می‌تونم پلی‌لیست‌های این سرویس‌ها رو دنبال کنم: Spotify, Apple Music, Deezer, YouTube Music, SoundCloud.
