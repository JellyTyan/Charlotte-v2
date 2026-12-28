inline-url-expired = リンクの期限が切れたか、見つからなかったみたい。私とのチャットに直接送ってくれる？
inline-url-received = リンク受け取ったよ。さっそく調べてみるね…
    { $url }
inline-download-title = シャルロットでダウンロード
inline-download-msg = ⏳ { $service } からダウンロード中だよ。ちょっと待ってね…
inline-dm-msg = これは個人チャットでしか送れないの。下のボタンを押してね。
    
    下のボタンから私とのチャットを開いて、ファイルを受け取ってね：
inline-download-btn = 📥 個人チャットで開く

# The three rules of inline mode, also shown in /help
inline-rules =
    • <code>@{ $bot_username }</code> — 最近のファイルと保存したもの
    • <code>@{ $bot_username } &lt;キーワード&gt;</code> — 保存したもの、音楽、ミームから探すよ
    • <code>@{ $bot_username } &lt;リンク&gt;</code> — そのチャットに直接ダウンロードするよ
inline-help =
    🔍 <b>どのチャットでもそのまま：</b>
    { inline-rules }

    <i>音楽は、前にダウンロードした曲の中から探すよ。見つからないときはリンクを送ってね。</i>
inline-btn-help = 使い方
inline-btn-nothing = 見つからなかったよ。探し方は？
