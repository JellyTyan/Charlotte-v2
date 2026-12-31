msg-hello =
    こんにちは、{ $name }。会えてうれしいな！
    わからないことがあったら _/help_ って送ってね。
    @charlottesbasement ものぞいてみてね。お知らせやちょっとしたことを載せているよ。👋

msg-help =
    私にできることはこんな感じだよ：
      /start — メインメニュー
      /help — ヘルプ
      /settings — 設定
      /saves — マイライブラリ
      /playlists — フォロー中のプレイリスト
      /copy — メディアをクリップボードにコピー
      /support — プロジェクトを応援
      /cancel — ダウンロードを中止
    
    <b>対応プラットフォーム</b> <i>（タップして表示）</i>：
    <blockquote expandable>
    <b>音楽：</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>曲とジャケット画像、タグを全部探してくるね。</i>
    
    <b>動画：</b>
      • YouTube（動画、ショート、音声は100MBまで、⭐ スポンサーは1GBまで）
      • TikTok（動画と写真）
      • Douyin（動画と写真）
      • Instagram（リールと投稿）
      • Twitter / X（動画と画像）
      • Reddit（投稿内のすべてのメディア）
    
    <b>イラスト：</b>
      • Pixiv
      • Pinterest
    </blockquote>
    
    🔍 <b>どのチャットでもそのまま：</b>
    { inline-rules }
    <i>私が送ったメディアをライブラリに保存するには、<code>/save &lt;名前&gt;</code> と返信してね。</i>
    
    リンクを送ってくれれば、あとは私に任せてね。

processing = ちょっと待ってね、もう取りかかってるよ… ⏳
added-to-queue = 順番待ちに入れたよ。前にあと { $count } 件あるよ。
starting-download = ダウンロードを始めるね！🚀
invalid-callback = あれ、このボタンはもう使えないみたい。ごめんね。
url-expired = リンクの期限が切れちゃった。新しいのを送ってくれる？
setting-changed = できたよ！ *{ $setting }*：{ $status }
premium-granted = やった、無料でスポンサーになったよ！ 好きなだけダウンロードしてね。🎉


# System & Payment
service-disabled = ごめん、このサービスは今お休み中だよ。少し経ってから試してね。
support-invoice-title = { $amount } ⭐ を寄付
support-invoice-desc = シャルロットの開発を応援してね！
support-success = 応援してくれて本当にありがとう。🧡
support-invalid-amount = 1〜100,000スターの間で選んでね。もう一度入力してみて：
support-invalid-number = 1〜100,000の数字を入力してね：
payment-invalid-data = あれ、支払い情報が正しくないみたい。
payment-invalid-format = ごめん、データの形式が合っていないみたい。
payment-link-expired = リンクの期限が切れちゃった。もう一度試してね。
payment-success-download = 応援ありがとう！ ダウンロードを始めるね…
payment-error-refund = うまく処理できなかったよ。ごめん、返金したね。
premium-expired = スポンサーの期限が切れたよ。いつでも延長できるよ。🌟
bot-ad-disable-alert = ボットの広告を消すには、有効なスポンサー特典（100スター）が必要だよ。
download-failed-refund = ダウンロードできなかったよ。ごめん、スターは返したね。
not-your-request = このリクエストは君のものじゃないよ。
action-cancelled = キャンセルしたよ。
banned-global = すべてのチャットで利用が制限されているよ。
banned-chat = このチャットで利用が制限されているよ。
too-many-requests = リクエストが続きすぎたみたい。少し待ってね。
menu-not-yours = ごめん、このメニューは君のものじゃないよ。
general-error = あれ、うまくいかなかったみたい。あとでもう一度試してくれる？
btn-close = ✕ 閉じる

# YouTube Trim
yt-trim-sponsor-only = 動画の切り抜きはスポンサーだけが使えるよ。
yt-trim-ask-range = 切り抜きたい範囲を送ってね。たとえば <code>1:20-2:45</code> や <code>90-165</code>。ミリ秒まで指定するなら、カンマで区切ってね：<code>1:20,250-1:22,5</code>
yt-trim-processing = 動画を切り抜いてるよ。ちょっと待ってね…
yt-trim-out-of-bounds = 指定した範囲が動画の長さ（{ $duration }）を超えているよ。もう一度試してみる？
yt-btn-full = 🎬 動画全体
yt-btn-trim-locked = ★ 切り抜き
yt-btn-cancel = キャンセル
yt-ask-quality = 画質・音質を選んでね：
yt-btn-video = 動画をダウンロード
yt-btn-audio = 音声をダウンロード
yt-btn-continue = 次へ
yt-btn-advanced = 詳細設定
yt-btn-trim = 切り抜き
yt-btn-trim-active = ✓ 切り抜き
yt-btn-back = 戻る
yt-label-channel = チャンネル：{ $uploader }
yt-label-duration = 長さ：{ $duration }

btn-add-group = ➕ グループに追加
btn-my-settings = ⚙️ 自分の設定
already-downloading = もうダウンロードしてるよ。ちょっと待ってね。🐾


# Errors
error-invalid-url = あれ、このリンクがおかしいみたい。🥺
error-private-content = ごめん、非公開のコンテンツだからアクセスできないよ。
error-login-required = これはログインしないと見られないんだ。私はアカウントなしで見ているから、ごめんね。
error-nsfw-sponsor-only = これは18+のコンテンツだよ。スポンサーにだけ送っているんだ。
error-nsfw-disabled = このチャットでは18+がオフになっているよ。/settings でオンにできるよ。
error-large-file = ファイルが大きすぎるよ。送れるのは100 MBまで、スポンサーなら1 GBまでだよ。😔
error-not-allowed = ごめん、このチャットではこの機能がオフになっているよ。
error-internal = あれ、私の中で何か壊れちゃったみたい… 少し経ってから試してくれる？
error-not-found = あちこち探したけど、このリンクには何も見つからなかったよ。削除されてないかな？
error-track-not-found = 曲は見つけたけど、ダウンロードできる場所がなかったよ、ごめんね 🥺
error-region-restricted = ごめん、私のいる地域ではこのコンテンツが制限されていて、取ってこられないよ。
error-age-restricted = 18歳以上向けのコンテンツだね。私にはアクセスできないよ、ごめんね。🙈
error-download-canceled = わかった、ダウンロードを止めたよ。
error-generic = あれ、うまくいかなかったよ。ごめんね。
error-not-supported = このリンクはまだダウンロードできないんだ。ごめんね。ファイルじゃなくてページのリンクかな？
error-rate-limited = サービスに少し待ってって言われちゃった。1分くらい経ってから試してみる？
error-queue-full = 順番待ちのリンクがもういっぱいなの。これは少し後でもう一度送ってくれる？
error-preview-only = ごめん、曲全体じゃなくて30秒の試聴版しかダウンロードできなかったよ。

download-cancel = キャンセルしたよ！ もう止めてあるよ。
download-no-found = うーん、キャンセルするものがないみたい。
downloading-tracks = 曲を集めてるよ…
download-stats = できたよ：ダウンロード成功 { $success } 件、失敗 { $failed } 件。
all-tracks-success = 全部の曲をダウンロードできたよ！🎉
total-tracks = 曲数：{ $count }
release-date = リリース日：{ $date }
year = 年：{ $year }
playlist-stopped = プレイリストのダウンロードを止めたよ。
skipped-track = この曲は飛ばしたよ：{ $title }
yt-btn-topich = TOPICH
yt-sponsor-only = ごめん、この機能はスポンサーだけが使えるよ！

# Sponsor & Support
support-text =
    シャルロットは、みんなの熱意に支えられている非営利プロジェクトだよ。広告や制限なしでメディアを保存したりダウンロードしたりできるようにお手伝いしているよ。
    
    サーバー代は月に約12ユーロで、開発者が自分で払っているよ。私はこれからもずっと無料で、誰でも使えるよ。
    
    <b>スポンサー特典：</b>
    • YouTube：動画の上限が100MBから1GBに
    • YouTube：TOPICH、最高品質のオリジナルファイル
    • YouTube：送信前に動画を切り抜き
    • InstagramとTikTokをより高品質で
    • Twitter、Reddit、PixivのNSFWメディア
    • メディアを200件ではなく1000件まで保存
    
    <b>スターの貯め方：</b>
    送ってくれたスターは10個でも50個でも、全部貯金に足されるよ。100 ⭐ 貯まるごとにスポンサー特典が30日分もらえて、すでに有効ならその分だけ期限が延びるよ。寄付してくれた人の名前はお礼のボードに載せるね。{ $status }
    
    どんな応援も大切だよ。そばにいてくれてありがとう。⭐

support-status-lifetime =
    ⭐ <b>今のステータス：</b> スポンサー（永久）

support-status-active =
    ⭐ <b>今のステータス：</b> スポンサー（{ $date } まで）
    次の延長まで：{ $progress }/100 ⭐

support-status-progress =
    スポンサー特典まで：{ $progress }/100 ⭐

support-btn-sponsor = ⭐ スポンサー30日分（100 ⭐）
support-btn-coffee = ☕ コーヒーをおごる
support-btn-stars = ⭐ スターを送る
support-btn-supporters = 🤍 お礼のボード
support-btn-back = 🔙 戻る

support-wall-empty =
    <b>お礼のボード</b>
    
    まだ誰もいないよ。最初に応援して、ここに名前を載せることもできるよ。⭐

support-wall-text =
    <b>お礼のボード</b>
    
    私の活動や成長を支えてくれているみんな、ありがとう：
    
    { $supporters }
    
    みんなの応援がとても大切だよ。⭐

support-choose-stars = 応援に送るスターの数を選んでね：
support-stars-ten = ⭐ 10スター
support-stars-fifty = ⭐ 50スター
support-stars-hundred = ⭐ 100スター
support-stars-custom = ✏️ 好きな数

support-custom-prompt = 送りたいスターの数を入力してね（1〜100,000）：

support-success-sponsor =
    { $stars } ⭐ 本当にありがとう！
    スポンサー特典が { $days } 日間有効になったよ（{ $date } まで）。お礼のボードに名前を載せたよ。

support-success-tip =
    { $stars } ⭐ 本当にありがとう！
    応援してくれてうれしいよ。スポンサー特典まで { $progress }/100 貯まったよ。

# Report command
report-reply-required = 何かうまくいかなかった私のメッセージに <code>/report</code> と返信してね。
report-not-bot-message = このコマンドは私のメッセージに返信したときだけ使えるよ。🐾
report-success = 報告ありがとう！ 開発者に伝えたから、もうすぐ調べるね。🧡
error-send-failed = あれ、Telegramがファイルを受け付けてくれなかったよ。もう一度試してみる？
error-no-media-rights = あれ、ここではメディアを送る権限がないみたい。管理者に許可をお願いしてね。それまでは個別チャットで送れるよ。
btn-get-in-dm = 📩 個別チャットで受け取る
dm-expired = ごめん、時間が経ちすぎて何だったか忘れちゃった。リンクをもう一度送ってくれる？
yt-trim-invalid-format = この形式は読み取れなかったよ。開始-終了の形で指定してね。例：<code>1:30-2:45</code>。ミリ秒はカンマで区切ってね：<code>1:30,250-2:45</code>。もう一度試してみる？

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = 順番待ち中だよ。もうすぐリンクを確認するね…
status-retrying-1 = 一度ではうまくいかなかったから、もう一度試してるよ…
status-retrying-access-denied-1 = サービスに入れないみたい。文句を言いたいな、でももう一度試してみるね…
status-retrying-access-denied-2 = アクセスを止められちゃった。別の方法を探してるよ…
status-retrying-rate-limited-1 = サービスに待ってって言われたから、少しおとなしくしてもう一度試すね…
status-downloading-1 = ダウンロード中だよ。ちょっと時間がかかるよ…
status-processing-1 = ダウンロードできたよ。あとはファイルをまとめるだけ…

# Tips after a download, see utils/tips.py
tip-share = 最近送った写真や動画は、どのチャットにも送れるよ。メッセージの最初に <code>@{ $bot_username }</code> と入力してファイルを選んでね。
tip-save = ファイルを手元に残したいときは、<code>/save 名前</code> と返信してね。あとで /saves から見つけられるよ。
tip-groups = グループにも追加できるよ。そこにリンクを送れば、みんなにファイルを届けるね。
tip-playlist = 1曲だけでなく、アルバムやプレイリストのリンクもまるごと送れるよ。
tip-caption = 投稿に作者のキャプションを付けたり、翻訳したりもできるよ。/settings でサービスごとにオンにしてね。
tip-raw = X、Pinterest、Pixiv の画像は、圧縮なしのファイルでも送れるよ。/settings でオンにしてね。
tip-yt-audio = YouTubeは音声だけでも取れるよ。リンクの下のメニューで音声を選んでね。
tip-yt-quality = YouTubeの画質を自分で選びたい？ /settings のYouTubeでメニューの表示を変えてね。
tip-yt-trim = スポンサーのあなたはYouTube動画を切り抜けるよ。/settings で詳細メニューをオンにしてね。
tip-lossless = 曲のロスレス版を探せるよ。/settings でオンにしてね。見つからないこともあるよ。
tip-covers = 曲のジャケットを別のファイルで送れるよ。/settings でオンにしてね。
tip-cancel = プレイリストが長すぎた？ <code>/cancel</code> でダウンロードを止められるよ。
tip-report = ファイルがおかしい？ <code>/report</code> と返信してくれたら、開発者に伝えるね。
tip-silent = 通知音なしでファイルを送れるよ。/settings で通知をオフにしてね。
tips-btn-share = 📤 別のチャットに送る
tips-btn-off = 🔕 表示しない
tips-off = ヒントをオフにしました。/settings でまたオンにできます
