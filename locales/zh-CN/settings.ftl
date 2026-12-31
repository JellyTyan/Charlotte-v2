settings-welcome = 嗨！这里的设置都可以按你的喜好调整哦。
settings-back = 🔙 返回
settings-title = 设置
settings-no-permission = 哎呀，你没有修改这些设置的权限。
settings-saved = 设置已经更新啦！ ✨
settings-no-allowed-groups = 这个设置不能在群组里用，对不起。
settings-no-allowed-dm = 这个设置不能在私聊中修改。

btn-language = 语言
btn-title-language = 描述
btn-blocked-services = 服务屏蔽

btn-send-raw = { $is_enabled ->
    [true] 🟢 以文件发送
    *[false] ⚪ 以文件发送
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 封面
    *[false] ⚪ 封面
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 表情回应
    *[false] ⚪ 表情回应
}
btn-negativity = { $is_enabled ->
    [true] 🟢 调皮回应
    *[false] ⚪ 调皮回应
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 自动翻译
    *[false] ⚪ 自动翻译
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 描述
    *[false] ⚪ 描述
}
btn-notifications = { $is_enabled ->
    [true] 🟢 通知
    *[false] ⚪ 通知
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 歌单
    *[false] ⚪ 歌单
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = 我会把媒体作为文件发送，这样质量更好。
desc-send-music-covers = 我会给每首歌附上封面。
desc-send-reactions = 我会用表情回应，让你知道处理进度。
desc-negativity-mode = 我会在回应时用一些更调皮、犀利的表情。
desc-send-notifications = 想静音接收媒体的话，就把它关掉吧。
desc-auto-caption = 我会自己检查并添加媒体描述。
desc-auto-translate-titles = 我会把视频描述翻译成你的语言。
desc-allow-playlists = 我会下载整个歌单，用的时候小心一点哦。
desc-allow-nsfw = 允许这个聊天中的 NSFW 内容。
desc-lossless-mode = 我会试着找歌曲的无损版本，不过不保证能找到哦。如果在 Mac 版 Telegram 里放不出来，就把文件下载下来，用别的播放器打开吧。

setting-status-changed = { $is_enabled ->
    [true] 已经打开 *{ $setting_name }* 啦！
    *[false] 已经关闭 *{ $setting_name }* 啦。
}

pick-language = 选择语言 🌍
pick-title-language = 选择描述的语言
language-changed = 我现在会说 *{ $language }* 啦！
language-updated = 语言已经更新啦。
title-language-changed = 之后的描述会使用 *{ $language }*。
title-language-updated = 描述的语言已经更新啦。
setting-updated = 好啦，已经更新了。
invalid-setting = 嗯，我不认识这个设置呢。
error-updating = 没能更新成功，对不起。再试试好吗？
enabled = 已开启
disabled = 已关闭
enable = 开启
disable = 关闭
back = 返回
service-status-changed = { $service } 服务现在是{ $status }状态。
blocked = 已屏蔽
unblocked = 已解除屏蔽
settings-not-found = 我找不到这些设置呢。
no-permission-service = 你不能修改这些设置哦。
error-service-status = 没能更新服务状态，对不起。
current-status = 当前状态：{ $status }

btn-configure-services = ⚙️ 服务设置
settings-select-service = 选择想要设置的服务：
settings-service-title = **{ $name } 设置**
btn-lossless = { $is_enabled ->
    [true] 🟢 无损音质（LOSSLESS）
    *[false] ⚪ 无损音质（LOSSLESS）
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 服务
    *[false] ⚪ 服务
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 消息推送
    *[false] ⚪ 消息推送
}
desc-news-spam = 允许我给你发送新闻和更新消息。

btn-bot-sign = { $is_enabled ->
    [true] 🟢 机器人署名 🧡
    *[false] ⚪ 机器人署名 🧡
}
desc-bot-sign = 在媒体上加上「Charlotte 🧡」署名，可以免费关闭。

btn-tips = { $is_enabled ->
    [true] 🟢 小提示
    *[false] ⚪ 小提示
}
desc-tips = 下载完成后偶尔显示一条简短的功能提示，一分钟后自动消失。

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 文本中的链接
    *[false] ⚪ 文本中的链接
}
desc-detect-links-anywhere = 对消息里的链接作出回应。关掉后，我只会回复仅包含一个链接、没有其他内容的消息。

btn-simple-mode = { $is_enabled ->
    [true] 🟢 简单模式
    *[false] ⚪ 简单模式
}
desc-simple =
    简单的 YouTube 界面：
    开启 — 只有两个按钮（视频或音频），以最高质量下载，最大 100 MB（赞助者为 1 GB）。
    关闭 — 可选择分辨率、裁剪视频（仅限赞助者）。

btn-youtube-ui-mode = YouTube 界面
yt-ui-mode-simple = 简单
yt-ui-mode-balance = 均衡
yt-ui-mode-advanced = 高级
desc-youtube-ui-mode =
    选择 YouTube 下载界面的样式：

    • 简单 — 两个按钮（视频 / 音频），一键下载。
    • 均衡 — 一键选择最佳质量，也能进入高级设置。
    • 高级 — 可选择任意质量、音轨和裁剪视频（Trim）。

btn-experimental = 🧪 新功能
desc-experimental-features =
    实验性功能只在新版官方 Telegram 客户端中可用，在旧版或第三方客户端中可能不太稳定。

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 仅你可见
    *[false] ⚪ 仅你可见
}
desc-ephemeral-messages = 在群组中发送只有你能看到的临时提示消息。关掉后，我会发送自动删除的普通消息。

btn-chat-banned-users = 🚫 聊天封禁名单
desc-chat-banned-users = 管理这个聊天中被封禁的用户。
cban-usage = 输入用户 ID，或者回复对方的消息：<code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = 不能封禁自己哦。
cban-cannot-ban-admin = 不能封禁聊天管理员哦。
cban-cannot-ban-bot = 不能封禁机器人哦。
cban-success = 用户 <code>{ $user_id }</code> 已在这个聊天中被封禁。
cban-already-banned = 用户 <code>{ $user_id }</code> 已经在这个聊天中被封禁了。
cunban-usage = 输入用户 ID，或者回复对方的消息：<code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = 用户 <code>{ $user_id }</code> 没有在这个聊天中被封禁。
cunban-success = 用户 <code>{ $user_id }</code> 已在这个聊天中解除封禁。
cbanlist-empty = 这个聊天里没有被封禁的用户。
cbanlist-title = <b>聊天封禁名单：</b>
btn-unban-user = ❌ 解除封禁 { $user_id }

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 歌单
watch-btn-on = 🔔 关注这个歌单
watch-btn-off = 🔕 取消关注
watch-btn-all = ⬇️ 全部下载
watch-on = 已经关注啦！有新歌我就发到这里。我每天会检查几次。
watch-off = 我不再关注这个歌单了。
watch-limit = 你已经关注了 { $limit } 个歌单，这是上限。可以在 /settings 里移除一些
watch-limit-free = 你已经关注了 { $limit } 个歌单。赞助者可以关注 { $sponsor } 个。可以在 /settings 里移除一些
watch-expired = 这个按钮已经过期了，请再发一次歌单链接。
watch-new = 🔔 歌单 { $title } 有新歌
watch-many = 🔔 歌单 { $title } 的新歌：{ $count } 首。要下载吗？
watch-gone = 歌单 { $title } 打不开了：可能被删除或设为私密。我已经取消关注。
watch-nothing = 这些歌已经下载过，或者已经不在歌单里了。
watch-list =
    🔔 我关注的歌单：{ $count } / { $limit }。新歌会发到这里。

    点一下歌单即可取消关注。
watch-list-empty =
    🔔 我还没有关注任何歌单。

    点下面的按钮添加歌单：我不会下载它，只会发送新歌。最多可以关注 { $limit } 个。
watch-btn-add = ➕ 添加歌单
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ 请用歌单链接回复这条消息。
watch-added = 🔔 我开始关注歌单 { $title } 啦！现在有 { $count } 首歌。
watch-not-playlist = 这不是歌单链接。我可以关注这些平台的歌单：Spotify, Apple Music, Deezer, YouTube Music, SoundCloud。
