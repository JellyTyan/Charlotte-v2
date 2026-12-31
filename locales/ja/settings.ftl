settings-welcome = こんにちは！ここで好きなように設定できるよ。
settings-back = 🔙 戻る
settings-title = 設定
settings-no-permission = あれ、この設定を変える権限がないみたい。
settings-saved = 設定を変えたよ！✨
settings-no-allowed-groups = ごめん、この設定はグループでは使えないよ。
settings-no-allowed-dm = この設定は個別チャットでは変えられないよ。

btn-language = 言語
btn-title-language = 説明文
btn-blocked-services = サービスのブロック

btn-send-raw = { $is_enabled ->
    [true] 🟢 ファイルで送信
    *[false] ⚪ ファイルで送信
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 ジャケット画像
    *[false] ⚪ ジャケット画像
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 リアクション
    *[false] ⚪ リアクション
}
btn-negativity = { $is_enabled ->
    [true] 🟢 辛口モード
    *[false] ⚪ 辛口モード
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 自動翻訳
    *[false] ⚪ 自動翻訳
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 説明文
    *[false] ⚪ 説明文
}
btn-notifications = { $is_enabled ->
    [true] 🟢 通知
    *[false] ⚪ 通知
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 プレイリスト
    *[false] ⚪ プレイリスト
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = メディアをファイルとして送るね。その方が画質や音質がいいよ。
desc-send-music-covers = 曲ごとにジャケット画像をつけるね。
desc-send-reactions = 進み具合がわかるように絵文字でリアクションするね。
desc-negativity-mode = リアクションにちょっと辛口な絵文字を使うね。
desc-send-notifications = 音を鳴らさずにメディアを受け取りたいならオフにしてね。
desc-auto-caption = メディアを確認して、自分で説明文をつけるね。
desc-auto-translate-titles = 動画の説明文を選んだ言語に翻訳するね。
desc-allow-playlists = プレイリストを丸ごとダウンロードするよ。使いすぎには気をつけてね。
desc-allow-nsfw = このチャットでNSFWコンテンツを許可するよ。
desc-lossless-mode = 曲のロスレス版を探してみるね。見つかるとは限らないけど。Mac版Telegramで再生できないときは、ファイルをダウンロードして別のプレーヤーで開いてね。

setting-status-changed = { $is_enabled ->
        [true] *{ $setting_name }* をオンにしたよ！
        *[false] *{ $setting_name }* をオフにしたよ。
}

pick-language = 言語を選んでね 🌍
pick-title-language = 説明文の言語を選んでね
language-changed = これからは *{ $language }* で話すね！
language-updated = 言語を変えたよ。
title-language-changed = これから説明文は *{ $language }* で送るね。
title-language-updated = 説明文の言語を変えたよ。
setting-updated = 設定を変えたよ。
invalid-setting = うーん、その設定は知らないな。
error-updating = ごめん、設定を変えられなかったよ。もう一度試してみる？
enabled = オン
disabled = オフ
enable = オンにする
disable = オフにする
back = 戻る
service-status-changed = { $service } は { $status } になったよ。
blocked = ブロック中
unblocked = ブロック解除済み
settings-not-found = その設定が見つからないよ。
no-permission-service = この設定は変えられないよ。
error-service-status = ごめん、サービスの状態を変えられなかったよ。
current-status = 現在の状態：{ $status }

btn-configure-services = ⚙️ サービス設定
settings-select-service = 設定したいサービスを選んでね：
settings-service-title = **{ $name } の設定**
btn-lossless = { $is_enabled ->
    [true] 🟢 音質そのまま（LOSSLESS）
    *[false] ⚪ 音質そのまま（LOSSLESS）
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 サービス
    *[false] ⚪ サービス
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 お知らせ
    *[false] ⚪ お知らせ
}
desc-news-spam = ニュースや更新情報を送ってもいい？

btn-bot-sign = { $is_enabled ->
    [true] 🟢 ボットの署名 🧡
    *[false] ⚪ ボットの署名 🧡
}
desc-bot-sign = メディアに「Charlotte 🧡」と署名するよ。無料でオフにできるよ。

btn-tips = { $is_enabled ->
    [true] 🟢 ヒント
    *[false] ⚪ ヒント
}
desc-tips = ダウンロードのあと、ときどき私にできることを短く紹介します。1分で自動的に消えます。

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 文中のリンク
    *[false] ⚪ 文中のリンク
}
desc-detect-links-anywhere = メッセージの中にあるリンクにも反応するよ。オフにすると、リンクだけが送られてきたときに返信するね。

btn-simple-mode = { $is_enabled ->
    [true] 🟢 シンプルモード
    *[false] ⚪ シンプルモード
}
desc-simple =
    YouTubeのシンプルな画面：
    オン — 動画か音声の2ボタンだけ。100MBまで（スポンサーは1GBまで）の最高画質・音質でダウンロードするよ。
    オフ — 解像度の選択と動画の切り抜き（スポンサー向け）ができるよ。

btn-youtube-ui-mode = YouTubeの画面
yt-ui-mode-simple = シンプル
yt-ui-mode-balance = バランス
yt-ui-mode-advanced = 詳細設定
desc-youtube-ui-mode =
    YouTubeからダウンロードするときの画面を選んでね：
    
    • シンプル — 動画／音声の2ボタンでワンタップダウンロード。
    • バランス — おすすめの画質・音質でワンタップダウンロード、詳細設定も使えるよ。
    • 詳細設定 — 画質、音声トラック、動画の切り抜き（Trim）を選べるよ。

btn-experimental = 🧪 新機能
desc-experimental-features =
    実験中の機能は新しい公式Telegramアプリだけで使えるよ。古いアプリや非公式アプリではうまく動かないことがあるよ。

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 自分だけに表示
    *[false] ⚪ 自分だけに表示
}
desc-ephemeral-messages = グループで案内メッセージを自分だけに見える一時メッセージとして送るよ。オフにすると、自動で消える普通のメッセージを送るね。

btn-chat-banned-users = 🚫 チャットのブロック一覧
desc-chat-banned-users = このチャットでブロックした人を管理するよ。
cban-usage = ユーザーIDを指定するか、その人のメッセージに <code>/cban &lt;user_id&gt;</code> と返信してね。
cban-cannot-ban-self = 自分自身はブロックできないよ。
cban-cannot-ban-admin = チャットの管理者はブロックできないよ。
cban-cannot-ban-bot = ボットはブロックできないよ。
cban-success = ユーザー <code>{ $user_id }</code> をこのチャットでブロックしたよ。
cban-already-banned = ユーザー <code>{ $user_id }</code> はこのチャットですでにブロックされているよ。
cunban-usage = ユーザーIDを指定するか、その人のメッセージに <code>/cunban &lt;user_id&gt;</code> と返信してね。
cunban-not-banned = ユーザー <code>{ $user_id }</code> はこのチャットでブロックされていないよ。
cunban-success = ユーザー <code>{ $user_id }</code> のこのチャットでのブロックを解除したよ。
cbanlist-empty = このチャットにはブロックされている人はいないよ。
cbanlist-title = <b>チャットのブロック一覧：</b>
btn-unban-user = ❌ { $user_id } のブロックを解除

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 プレイリスト
watch-btn-on = 🔔 プレイリストをフォロー
watch-btn-off = 🔕 フォローをやめる
watch-btn-all = ⬇️ 全部ダウンロード
watch-on = フォローしたよ！新しい曲が増えたらここに送るね。1日に何回かチェックしてるよ。
watch-off = このプレイリストのフォローをやめたよ。
watch-limit = もう { $limit } 個のプレイリストをフォローしていて、これが上限だよ。/settings で減らせるよ
watch-limit-free = もう { $limit } 個のプレイリストをフォローしているよ。スポンサーは { $sponsor } 個までOK。/settings で減らせるよ
watch-expired = このボタンは期限切れだよ。プレイリストのリンクをもう一度送ってね。
watch-new = 🔔 プレイリスト { $title } に新しい曲が入ったよ
watch-many = 🔔 プレイリスト { $title } の新しい曲：{ $count } 曲。ダウンロードする？
watch-gone = プレイリスト { $title } が開けなくなったよ。削除されたか、非公開になったみたい。フォローをやめたね。
watch-nothing = この曲はもうダウンロード済みか、プレイリストから消えているよ。
watch-list =
    🔔 フォロー中のプレイリスト：{ $count } / { $limit }。新しい曲はここに送るよ。

    プレイリストをタップするとフォローをやめるよ。
watch-list-empty =
    🔔 まだどのプレイリストもフォローしていないよ。

    下のボタンで追加してね。ダウンロードはしないで、新しい曲だけ送るよ。{ $limit } 個まで選べるよ。
watch-btn-add = ➕ プレイリストを追加
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ このメッセージにプレイリストのリンクで返信してね。
watch-added = 🔔 プレイリスト { $title } をフォローしたよ！今の曲数：{ $count }。
watch-not-playlist = これはプレイリストのリンクじゃないよ。フォローできるのは Spotify, Apple Music, Deezer, YouTube Music, SoundCloud のプレイリストだよ。
