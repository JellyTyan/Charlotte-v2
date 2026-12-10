saves-usage = 添加到媒体库的方法：
    用命令 <code>/save &lt;名称&gt;</code> 回复包含视频、照片、GIF 或音乐的消息

saves-no-name = 给收藏起个名字吧，比如 <code>/save 猫猫</code>。

saves-name-too-long = 名字太长啦，最多 128 个字符。

saves-no-media = 我没在这条消息里找到合适的媒体（视频、照片、音频或 GIF）。

saves-bot-only = 只能收藏通过我下载的媒体哦。用 <code>/save &lt;名称&gt;</code> 回复我的消息就好。

saves-limit-reached = 你的收藏已经满啦（<b>{ $current }/{ $limit }</b>）。用 /saves 删掉一些不用的好吗？

saves-saved = { $emoji } 已经收藏为「<b>{ $label }</b>」啦！

    { $status }

    可以在任意聊天中发送它：
    <code>@{ $bot_username } { $label }</code>

    查看所有收藏：/saves

saves-status-private = 🔒 <i>私人收藏，只有你能看到</i>
saves-status-public = 🌐 <i>公开收藏，所有人都能搜索到</i>
saves-status-pending = ⏳ <i>已提交审核，等待加入公共媒体库</i>

saves-btn-make-public = 🌐 设为公开
saves-btn-make-private = 🔒 设为私人收藏
saves-toast-public = 现在大家都能搜索到这个表情包啦！
saves-toast-pending = 已经送去审核啦，通过后就会出现在公开搜索中。
saves-toast-private = 已经藏好啦，现在只有你能看到。

saves-empty = 你的媒体库还空着呢。

    想添加媒体的话，用 <code>/save &lt;名称&gt;</code> 回复下载好的视频、照片或音乐。

saves-header = <b>你的媒体库</b>（{ $count }）：

saves-deleted-toast = 已经从收藏里删掉啦。
saves-missing-toast = 我没找到这条收藏，是不是已经删掉了？

saves-mod-approved =
    <b>你的收藏通过审核啦！</b> 🎉

    表情包「<b>{ $label }</b>」已通过审核，现在大家都能在公开搜索中找到它。

saves-mod-rejected =
    <b>公开申请未通过</b>

    表情包「<b>{ $label }</b>」没能通过审核，不过它还在你的私人收藏里 🔒

copy-usage = 把媒体复制到剪贴板的方法：
    用命令 <code>/copy</code> 回复包含视频、照片、GIF 或音乐的消息

copy-bot-only = 只能复制我发的媒体哦。用 <code>/copy</code> 回复我的消息就好。

copy-no-media = 我没在这条消息里找到合适的媒体（视频、照片、音频或 GIF）。

copy-copied = <b>已经复制到剪贴板啦！</b>

    想在任意聊天中粘贴它，只要输入：
    <code>@{ $bot_username } paste</code>

    <i>剪贴板内容保留一小时</i>

saves-banned-alert = 你向公共媒体库发布表情包的权限受到了限制。
saves-mod-banned =
    <b>权限受限</b>

    管理员禁止你向公共媒体库提交表情包，不过你的私人收藏还在哦 🔒

saves-label-reserved = 「<b>{ $label }</b>」这个名字是机器人命令专用的，换个名字吧！
saves-label-trash = 名字太短了，或者只有符号。起个容易理解的名字吧。
saves-dupe-media = 这个文件已经在你的收藏里了，名字是「<b>{ $existing_label }</b>」。
saves-dupe-public = 这个文件已经在公共表情包库里啦！
saves-rename-remoderation = 名字已经改好啦，表情包需要重新审核，才能出现在公开搜索中。

saves-list-hint = 选一条收藏来查看或管理吧：
saves-card =
    { $emoji } <b>{ $label }</b>

    { $status }
    👁 使用次数：<b>{ $uses }</b>
    📅 添加日期：<b>{ $date }</b>

    <i>在任意聊天中发送：</i>
    <code>@{ $bot_username } { $label }</code>
saves-btn-preview = 👁 预览
saves-btn-send = 🚀 发送到聊天
saves-btn-rename = ✏️ 重命名
saves-btn-delete = 🗑 删除
saves-btn-back = ◀️ 返回列表
saves-btn-close = ❌ 关闭
saves-btn-cancel = ◀️ 取消
saves-foreign-library = ❌ 这不是你的媒体库
saves-preview-failed = 没能发出预览。
saves-rename-prompt =
    ✏️ <b>重命名</b>「{ $label }」

    把新名字发给我吧（最多 { $max } 个字符）：
saves-renamed = ✅ 名字已更新：「<b>{ $label }</b>」
saves-label-word-too-long = 名字里的某个词太长啦，换个短一点的名字吧。
