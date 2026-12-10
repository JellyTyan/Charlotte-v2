saves-usage = ライブラリに保存するには：
    動画、写真、GIF、音楽のメッセージに <code>/save &lt;名前&gt;</code> と返信してね。

saves-no-name = 保存する名前をつけてね。たとえば <code>/save ねこ</code>。

saves-name-too-long = 名前が長すぎるみたい。128文字までだよ。

saves-no-media = このメッセージには保存できるメディア（動画、写真、音声、GIF）が見つからなかったよ。

saves-bot-only = 保存できるのは私がダウンロードしたものだけだよ。私のメッセージに <code>/save &lt;名前&gt;</code> と返信してね。

saves-limit-reached = 保存できる数がいっぱいになっちゃった（<b>{ $current }/{ $limit }</b>）。/saves でいらないものを消してくれる？

saves-saved = { $emoji } 「<b>{ $label }</b>」として保存したよ！
    
    { $status }
    
    好きなチャットで送れるよ：
    <code>@{ $bot_username } { $label }</code>
    
    保存したメディアの一覧：/saves

saves-status-private = 🔒 <i>非公開、自分だけに見えるよ</i>
saves-status-public = 🌐 <i>公開中、誰でも検索できるよ</i>
saves-status-pending = ⏳ <i>公開ライブラリへの掲載を審査中</i>

saves-btn-make-public = 🌐 公開する
saves-btn-make-private = 🔒 非公開にする
saves-toast-public = これで誰でも検索できるようになったよ！
saves-toast-pending = 審査に出したよ。承認されたらみんなの検索に表示されるね。
saves-toast-private = 非公開にしたよ。もう自分だけにしか見えないよ。

saves-empty = ライブラリにはまだ何もないよ。
    
    追加するには、ダウンロードした動画、写真、音楽に <code>/save &lt;名前&gt;</code> と返信してね。

saves-header = <b>マイライブラリ</b>（{ $count }件）：

saves-deleted-toast = 保存済みメディアから削除したよ。
saves-missing-toast = 見つからなかったよ。もう削除されてるのかな？

saves-mod-approved =
    <b>保存したメディアが承認されたよ！</b>
    
    ミーム「<b>{ $label }</b>」の審査が通って、誰でも検索できるようになったよ。🎉

saves-mod-rejected =
    <b>公開の申請が承認されなかったよ</b>
    
    ミーム「<b>{ $label }</b>」は審査に通らなかったけど、非公開のライブラリには残っているよ。🔒

copy-usage = メディアをクリップボードにコピーするには：
    動画、写真、GIF、音楽のメッセージに <code>/copy</code> と返信してね。

copy-bot-only = コピーできるのは私が送ったものだけだよ。私のメッセージに <code>/copy</code> と返信してね。

copy-no-media = このメッセージにはコピーできるメディア（動画、写真、音声、GIF）が見つからなかったよ。

copy-copied = <b>クリップボードにコピーしたよ！</b>
    
    好きなチャットで貼り付けるには、こう入力してね：
    <code>@{ $bot_username } paste</code>
    
    <i>コピーした内容は1時間残るよ</i>

saves-banned-alert = みんなのライブラリにミームを公開できなくなったよ。
saves-mod-banned =
    <b>公開が制限されているよ</b>
    
    管理者が公開ライブラリへのミームの申請を制限したよ。自分で保存したメディアはそのまま残っているよ。🔒

saves-label-reserved = 「<b>{ $label }</b>」は私がコマンドに使っている名前だよ。別の名前にしてね！
saves-label-trash = 名前が短すぎるか、記号だけみたい。わかりやすい名前にしてね。
saves-dupe-media = このファイルは「<b>{ $existing_label }</b>」という名前でもう保存されているよ。
saves-dupe-public = このファイルはみんなのミームライブラリにもうあるよ！
saves-rename-remoderation = 名前を変えたよ。公開検索にまた表示する前に、もう一度審査に出したよ。

saves-list-hint = 確認したり編集したりしたいメディアを選んでね：
saves-card =
    { $emoji } <b>{ $label }</b>
    
    { $status }
    👁 使用回数：<b>{ $uses }</b>
    📅 追加日：<b>{ $date }</b>
    
    <i>好きなチャットで送る：</i>
    <code>@{ $bot_username } { $label }</code>
saves-btn-preview = 👁 プレビュー
saves-btn-send = 🚀 チャットに送る
saves-btn-rename = ✏️ 名前を変える
saves-btn-delete = 🗑 削除
saves-btn-back = ◀️ 一覧へ
saves-btn-close = ❌ 閉じる
saves-btn-cancel = ◀️ キャンセル
saves-foreign-library = これは君のライブラリじゃないよ。❌
saves-preview-failed = ごめん、プレビューを送れなかったよ。
saves-rename-prompt =
    ✏️ <b>名前を変更</b>「{ $label }」
    
    新しい名前をメッセージで送ってね（{ $max }文字まで）：
saves-renamed = 「<b>{ $label }</b>」に名前を変えたよ。✅
saves-label-word-too-long = 名前に長すぎる単語があるみたい。もう少し短くしてね。
