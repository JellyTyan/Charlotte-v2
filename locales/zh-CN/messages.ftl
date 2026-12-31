msg-hello =
    嗨，{ $name }，见到你真开心 👋
    有不明白的地方就输入 _/help_ 吧。
    也可以来 @charlottesbasement 看看，我会在那里分享新消息和一些小日常。

msg-help =
    这些是我能做的事：
      /start — 主菜单
      /help — 帮助
      /settings — 设置
      /saves — 我的媒体库
      /playlists — 我关注的歌单
      /copy — 将媒体复制到剪贴板
      /support — 支持项目
      /cancel — 取消下载

    <b>支持的平台</b> <i>（点击展开）</i>：
    <blockquote expandable>
    <b>音乐：</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>我会找到歌曲、封面和所有标签信息。</i>

    <b>视频：</b>
      • YouTube（视频、Shorts、音频，最大 100 MB，⭐ 赞助者可达 1 GB）
      • TikTok（视频和照片）
      • Douyin（视频和照片）
      • Instagram（Reels 和帖子）
      • Twitter / X（视频和图片）
      • Reddit（帖子中的所有媒体）

    <b>艺术：</b>
      • Pixiv
      • Pinterest
    </blockquote>

    🔍 <b>直接在任意聊天里用：</b>
    { inline-rules }
    <i>想把我发的媒体加入收藏，只要用 <code>/save &lt;名称&gt;</code> 回复它。</i>

    把链接发给我就好，剩下的交给我吧。

processing = 稍等一下，我已经在处理了…… ⏳
added-to-queue = 已经帮你排好队啦，前面还有 { $count } 个请求。
starting-download = 开始下载啦！ 🚀
invalid-callback = 哎呀，这个按钮已经不能用了，对不起。
url-expired = 链接过期啦，能发个新的给我吗？
setting-changed = 好啦！*{ $setting }*：{ $status }
premium-granted = 太好啦，你获得了免费的赞助资格！想下载多少都可以 🎉


# System & Payment
service-disabled = 这个服务暂时关闭了，对不起。晚点再试试吧。
support-invoice-title = 捐赠 { $amount } ⭐
support-invoice-desc = 支持 Charlotte 的开发吧！
support-success = 谢谢你支持我 🧡
support-invalid-amount = 数量要在 1 到 100,000 颗星星之间，再试试吧：
support-invalid-number = 请输入 1 到 100,000 之间的数字：
payment-invalid-data = 哎呀，付款信息不对呢。
payment-invalid-format = 哎呀，数据格式不对呢。
payment-link-expired = 链接过期了，再试试吧。
payment-success-download = 谢谢你的支持！我开始下载啦……
payment-error-refund = 没能处理好这个请求，对不起。钱已经退给你了……
premium-expired = 你的赞助资格到期啦，随时都可以续期 🌟
bot-ad-disable-alert = 要关闭机器人的广告，需要有效的赞助资格（100 颗星星）。
download-failed-refund = 没能下载成功，对不起。星星已经退给你了。
not-your-request = 这不是你的请求哦。
action-cancelled = 已取消。
banned-global = 你已被全局封禁。
banned-chat = 你在这个聊天中被封禁了。
too-many-requests = 连续的请求太多啦，稍等一下吧。
menu-not-yours = 这个菜单不是给你的，对不起。
general-error = 哎呀，好像出了点问题。晚点再试试好吗？
btn-close = ✕ 关闭

# YouTube Trim
yt-trim-sponsor-only = 只有赞助者才能裁剪视频。
yt-trim-ask-range = 把想裁剪的时间范围发给我，比如 <code>1:20-2:45</code> 或 <code>90-165</code>。需要精确到毫秒的话，用逗号分隔：<code>1:20,250-1:22,5</code>
yt-trim-processing = 我在裁剪视频，稍等一下……
yt-trim-out-of-bounds = 这个范围超出了视频时长（{ $duration }）。再试试好吗？
yt-btn-full = 🎬 完整视频
yt-btn-trim-locked = ★ 裁剪
yt-btn-cancel = 取消
yt-ask-quality = 选择画质或音质：
yt-btn-video = 下载视频
yt-btn-audio = 下载音频
yt-btn-continue = 下一步
yt-btn-advanced = 高级设置
yt-btn-trim = 裁剪
yt-btn-trim-active = ✓ 裁剪
yt-btn-back = 返回
yt-label-channel = 频道：{ $uploader }
yt-label-duration = 时长：{ $duration }

btn-add-group = ➕ 添加到群组
btn-my-settings = ⚙️ 我的设置
already-downloading = 已经在帮你下载啦，稍等一下 🐾


# Errors
error-invalid-url = 哎呀，这个链接好像有点问题 🥺
error-private-content = 对不起，这个内容设置了隐私权限，我访问不到。
error-login-required = 这个内容登录后才能看到，而我没有登录账号，对不起。
error-nsfw-sponsor-only = 这是 18+ 内容，我只发给赞助者。
error-nsfw-disabled = 这个聊天关闭了 18+ 内容，可以在 /settings 里打开。
error-large-file = 文件太大了：我最多能发 100 MB，赞助者最多 1 GB 😔
error-not-allowed = 对不起，这个聊天的设置关闭了这项功能。
error-internal = 哎呀，我这边好像出了点故障……晚点再试试好吗？
error-not-found = 我到处找过了，可是这个链接什么也找不到。是不是已经被删掉了？
error-track-not-found = 歌找到了，可是没有地方可以下载，对不起 🥺
error-region-restricted = 对不起，这个内容在我所在的地区被限制了，我拿不到。
error-age-restricted = 这是 18+ 内容，我访问不到，对不起 🙈
error-download-canceled = 好啦，我已经停止下载了。
error-generic = 哎呀，出了点问题，对不起。
error-not-supported = 我还不会从这个链接下载，对不起。它是不是一个网页，而不是文件本身？
error-rate-limited = 服务让我稍微等一下。一分钟后再试试好吗？
error-queue-full = 排队的链接已经太多啦。这个过一会儿再发给我好吗？
error-preview-only = 我只能下载到 30 秒的试听片段，没能拿到完整歌曲，对不起。

download-cancel = 取消啦！已经停下来了。
download-no-found = 嗯，这里没有可以取消的任务呢。
downloading-tracks = 正在收集歌曲……
download-stats = 好啦，下载成功 { $success } 首，失败 { $failed } 首。
all-tracks-success = 所有歌曲都下载成功啦，太好啦！ 🎉
total-tracks = 歌曲总数：{ $count }
release-date = 发行日期：{ $date }
year = 年份：{ $year }
playlist-stopped = 歌单下载已经停下来了。
skipped-track = 我跳过了这首歌：{ $title }
yt-btn-topich = TOPICH
yt-sponsor-only = 这项功能只有赞助者才能用，对不起！

# Sponsor & Support
support-text =
    Charlotte 是一个靠热情维持的非营利项目。我会帮你保存和下载媒体，没有广告和限制。

    服务器每月大约需要 12 欧元，这些费用都是自掏腰包支付的。机器人会一直免费向所有人开放。

    <b>赞助者权益：</b>
    • YouTube：视频上限从 100 MB 提高到 1 GB
    • YouTube：TOPICH，以最高画质发送原始文件
    • YouTube：发送前裁剪视频
    • 更高质量的 Instagram 和 TikTok 内容
    • Twitter、Reddit 和 Pixiv 的 NSFW 媒体
    • 收藏上限从 200 提高到 1000

    <b>星星如何累计：</b>
    你送的每一颗星星都会存起来，哪怕一次只送 10 或 50 颗。每累计 100 ⭐ 就能获得 30 天赞助资格。如果已经是赞助者，就会在当前有效期上增加天数。无论捐赠多少，你的名字都会出现在感谢名单上。{ $status }

    每一份支持都很重要，谢谢你陪着我 ⭐

support-status-lifetime =
    ⭐ <b>你的状态：</b>赞助者（永久）

support-status-active =
    ⭐ <b>你的状态：</b>赞助者（有效至 { $date }）
    已累计：{ $progress }/100 ⭐，用于下次续期

support-status-progress =
    已累计：{ $progress }/100 ⭐，攒够就能成为赞助者

support-btn-sponsor = ⭐ 赞助资格 30 天（100 ⭐）
support-btn-coffee = ☕ 请我喝杯咖啡
support-btn-stars = ⭐ 送星星
support-btn-supporters = 🤍 感谢名单
support-btn-back = 🔙 返回

support-wall-empty =
    <b>感谢名单</b>

    这里暂时还没有人。不过你可以成为第一个支持我并出现在名单上的人 ⭐

support-wall-text =
    <b>感谢名单</b>

    谢谢每一位帮助我继续工作和成长的人：

    { $supporters }

    大家的支持对我来说很重要 ⭐

support-choose-stars = 选一下想送多少颗星星来支持我吧：
support-stars-ten = ⭐ 10 颗星星
support-stars-fifty = ⭐ 50 颗星星
support-stars-hundred = ⭐ 100 颗星星
support-stars-custom = ✏️ 自定义数量

support-custom-prompt = 输入想送的星星数量（1 到 100,000）：

support-success-sponsor =
    真的很谢谢你送的 { $stars } ⭐！
    你已获得 { $days } 天赞助资格（有效至 { $date }）。你的名字也已经加入感谢名单啦。

support-success-tip =
    真的很谢谢你送的 { $stars } ⭐！
    你的支持很重要。目前已累计 { $progress }/100 ⭐，攒够就能成为赞助者。

# Report command
report-reply-required = 用命令 <code>/report</code> 回复我那条出问题的消息吧。
report-not-bot-message = 这个命令只能用来回复我发的消息哦 🐾
report-success = 谢谢你告诉我问题！我已经转告开发者啦，我们会尽快看看 🧡
error-send-failed = 哎呀，Telegram 没有接收这个文件。再试试好吗？
error-no-media-rights = 哎呀，我在这里没有发送媒体的权限。请管理员给我开一下权限吧，在这之前我可以私聊发给你。
btn-get-in-dm = 📩 私聊领取
dm-expired = 哎呀，时间过太久了，我已经不记得这里是什么了。能再发一次链接吗？
yt-trim-invalid-format = 我看不懂这个格式。请按开始-结束的格式输入，比如 <code>1:30-2:45</code>，毫秒用逗号分隔：<code>1:30,250-2:45</code>。再试试好吗？

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = 我正在排队，很快就轮到你的链接啦……
status-retrying-1 = 第一次没成功，我再试试……
status-retrying-access-denied-1 = 服务不让我进去，我去抱怨一下，同时再试一次……
status-retrying-access-denied-2 = 访问被拦住了，我正在找别的办法……
status-retrying-rate-limited-1 = 服务让我等一下，我安静一会儿再试试……
status-downloading-1 = 正在下载，会花一点时间……
status-processing-1 = 下载好啦，只剩下合成文件了……

# Tips after a download, see utils/tips.py
tip-share = 我最近发给你的图片和视频可以发到任何聊天：在消息开头输入 <code>@{ $bot_username }</code>，然后选择文件。
tip-save = 想把文件留在手边？用 <code>/save 名称</code> 回复它，之后在 /saves 里就能找到。
tip-groups = 可以把我加进群组：在群里发链接，我会把文件发给大家。
tip-playlist = 不只是单曲，整张专辑或整个歌单的链接也可以发给我。
tip-caption = 我可以为帖子附上作者的文字，还能翻译。可在 /settings 中按服务开启。
tip-raw = X、Pinterest 和 Pixiv 的图片可以不压缩、以文件形式发送。可在 /settings 中开启。
tip-yt-audio = YouTube 也可以只下载声音：在链接下方的菜单中选择音频。
tip-yt-quality = 想自己选择 YouTube 视频的画质？在 /settings 的 YouTube 部分更改菜单样式。
tip-yt-trim = 作为赞助者，你可以裁剪 YouTube 视频。在 /settings 中开启高级菜单样式。
tip-lossless = 我可以尝试查找歌曲的无损版本。可在 /settings 中开启，但不一定每次都能找到。
tip-covers = 我可以把歌曲封面作为单独的文件发送。可在 /settings 中开启。
tip-cancel = 歌单太长了？<code>/cancel</code> 可以停止下载。
tip-report = 文件有问题？用 <code>/report</code> 回复它，我会转告开发者。
tip-silent = 我可以静音发送文件。在 /settings 中关闭通知即可。
tips-btn-share = 📤 发送到其他聊天
tips-btn-off = 🔕 不再显示
tips-off = 提示已关闭，可在 /settings 中重新开启
