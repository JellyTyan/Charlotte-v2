msg-hello =
    Hey there! 👋
    Nice to see you, { $name }.
    Send _/help_ if you need any guidance.
    Check out @charlottesbasement — that's where I share updates and little notes.

msg-help =
    Here is what I can do:
      /start — Main menu
      /help — Help & info
      /settings — Settings
      /saves — My media library
      /playlists — Playlists I follow
      /copy — Copy media to clipboard
      /support — Support the project
      /cancel — Cancel download

    <b>Supported platforms</b> <i>(click to expand)</i>:
    <blockquote expandable>
    <b>Music:</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>I'll find the track, album art, and all metadata.</i>

    <b>Video:</b>
      • YouTube (videos, shorts, audio up to 100 MB, ⭐ 1 GB for Sponsors)
      • TikTok (videos and photos)
      • Douyin (videos and photos)
      • Instagram (reels and posts)
      • Twitter / X (videos and images)
      • Reddit (all media from posts)

    <b>Art:</b>
      • Pixiv
      • Pinterest
    </blockquote>

    🔍 <b>Right in any chat:</b>
    { inline-rules }
    <i>To save media I sent you, reply to it with <code>/save &lt;name&gt;</code>.</i>

    Just send me a link and I'll take care of it.

processing = One second, working on it... ⏳
added-to-queue = Added you to the queue, { $count } ahead of you.
starting-download = Starting download! 🚀
invalid-callback = Oops, this button doesn't work anymore, sorry.
url-expired = That link has expired — could you send a fresh one?
setting-changed = Done! *{ $setting }*: { $status }
premium-granted = Yay, you got a free sponsorship! Download as much as you like 🎉


# System & Payment
service-disabled = This service is temporarily turned off, sorry. Try again a bit later.
support-invoice-title = Donate { $amount } ⭐
support-invoice-desc = Support Charlotte's development!
support-success = Thank you so much for your support 🧡
support-invalid-amount = Amount must be between 1 and 100,000 Stars. Try again:
support-invalid-number = Please enter a number between 1 and 100,000:
payment-invalid-data = Error: invalid payment details.
payment-invalid-format = Error: invalid data format.
payment-link-expired = Error: link expired. Please try again.
payment-success-download = Thank you for your support! Starting download...
payment-error-refund = Something went wrong while processing. I refunded your Stars...
premium-expired = Your sponsorship has expired. You can renew it anytime 🌟
bot-ad-disable-alert = Disabling bot ads requires an active Sponsorship (100 Stars).
download-failed-refund = Couldn't download that, sorry. I refunded your Stars.
not-your-request = This is not your request.
action-cancelled = Cancelled.
banned-global = You are globally banned.
banned-chat = You are banned in this chat.
too-many-requests = Too many requests at once, please slow down a bit.
menu-not-yours = This menu isn't for you, sorry.
general-error = Oops, something went wrong. Try again later?
btn-close = ✕ Close

# YouTube Trim
yt-trim-sponsor-only = Trimming video is only available to Sponsors.
yt-trim-ask-range = Send the time range to trim, like <code>1:20-2:45</code> or <code>90-165</code>. Need millisecond precision? Add them after a comma: <code>1:20,250-1:22,5</code>
yt-trim-processing = Trimming your clip, hold on a moment...
yt-trim-out-of-bounds = That range goes beyond video duration ({ $duration }). Try again?
yt-btn-full = 🎬 Full video
yt-btn-trim-locked = ★ Trim
yt-btn-cancel = Cancel
yt-ask-quality = Choose quality:
yt-btn-video = Download video
yt-btn-audio = Download audio
yt-btn-continue = Next
yt-btn-advanced = Advanced settings
yt-btn-trim = Trim
yt-btn-trim-active = ✓ Trim
yt-btn-back = Back
yt-label-channel = Channel: { $uploader }
yt-label-duration = Duration: { $duration }

btn-add-group = ➕ Add to group
btn-my-settings = ⚙️ My settings
already-downloading = I'm already downloading something for you, hold on a sec 🐾


# Errors
error-invalid-url = Oops, something is wrong with this link 🥺
error-private-content = Sorry, that's set to private — I can't reach it.
error-login-required = You have to be logged in to see this, and I browse without an account, sorry.
error-nsfw-sponsor-only = This is 18+, I only send that to Sponsors.
error-nsfw-disabled = 18+ content is turned off in this chat. You can turn it on in /settings.
error-large-file = That file is too big: I can send up to 100 MB, or up to 1 GB for Sponsors 😔
error-not-allowed = Sorry, this feature is disabled in this chat's settings.
error-internal = Oops, something broke on my end... Could you try a bit later?
error-not-found = I searched everywhere, but found nothing at this link. Are you sure it's not deleted?
error-track-not-found = I found the track, but there's nowhere to download it from, sorry 🥺
error-region-restricted = Sorry, this content is region-locked — I can't get to it.
error-age-restricted = This is 18+ content, and I can't access that, sorry 🙈
error-download-canceled = Alright, stopped the download.
error-generic = Oops, something went wrong, sorry.
error-not-supported = I can't download this kind of link yet, sorry. Maybe it's a page rather than the file itself?
error-rate-limited = The service asked me to slow down a bit. Could you try again in a minute?
error-queue-full = I already have too many links waiting. Could you send this one again a bit later?
error-preview-only = Only managed to grab a 30-second preview, not the full track, sorry.

download-cancel = Cancelling! Already stopped.
download-no-found = Hmm, nothing to cancel here.
downloading-tracks = Fetching tracks...
download-stats = Done: downloaded { $success }, failed { $failed }.
all-tracks-success = All tracks downloaded, yay! 🎉
total-tracks = Total tracks: { $count }
release-date = Released: { $date }
year = Year: { $year }
playlist-stopped = Playlist download stopped.
skipped-track = Skipped track: { $title }
yt-btn-topich = TOPICH
yt-sponsor-only = This feature is only for Sponsors, sorry!

# Sponsor & Support
support-text =
    Charlotte is a passion project built with care. I help you save and download media without ads or restrictions.

    Servers cost about €12/month, paid out of pocket. The bot will always remain free and open for everyone.

    <b>Sponsor perks:</b>
    • YouTube: videos up to 1 GB instead of 100 MB
    • YouTube: TOPICH, max quality as the original file
    • YouTube: trim videos before sending
    • Instagram and TikTok in the best quality
    • NSFW media from Twitter, Reddit and Pixiv
    • Up to 1000 saves instead of 200

    <b>How Stars add up:</b>
    Every Star you send goes into your piggy bank, even 10 or 50 at a time. Each 100 ⭐ gives 30 days of sponsorship, and if it's already active, the days are added on top. Any donation also puts your name on the supporter board.{ $status }

    Any support means the world to me, thank you for being here ⭐

support-status-lifetime =
    ⭐ <b>Your status:</b> Sponsor (lifetime) 🌟

support-status-active =
    ⭐ <b>Your status:</b> Sponsor (until { $date })
    Progress: { $progress }/100 ⭐ to next renewal

support-status-progress =
    ⭐ Progress: { $progress }/100 ⭐ to sponsorship

support-btn-sponsor = ⭐ 30-Day Sponsorship (100 ⭐)
support-btn-coffee = ☕ Buy a coffee
support-btn-stars = ⭐ Send Stars
support-btn-supporters = 🤍 Supporter Board
support-btn-back = 🔙 Back

support-wall-empty =
    <b>Supporter Board</b>

    Nobody is here yet. But you could be the first to support me and appear on this list ⭐

support-wall-text =
    <b>Supporter Board</b>

    Big thanks to everyone helping me run and grow:

    { $supporters }

    Your support means so much ⭐

support-choose-stars = Choose how many Stars you'd like to send in support:
support-stars-ten = ⭐ 10 Stars
support-stars-fifty = ⭐ 50 Stars
support-stars-hundred = ⭐ 100 Stars
support-stars-custom = ✏️ Custom amount

support-custom-prompt = Type how many Stars you want to send (from 1 to 100,000):

support-success-sponsor =
    Thank you so much for { $stars } ⭐!
    Sponsorship active for { $days } days (until { $date })! Your name was added to the supporter board ⭐

support-success-tip =
    Thank you so much for { $stars } ⭐!
    Your support means a lot! { $progress }/100 ⭐ to sponsorship ⭐

# Report command
report-reply-required = Reply with <code>/report</code> to the message from me that has an issue.
report-not-bot-message = This command only works in reply to my messages 🐾
report-success = Thanks for letting me know! I passed the details to the developer, we'll sort it out soon 🧡
error-send-failed = Oops, Telegram didn't accept this file. Want to try again?
error-no-media-rights = Oops, I'm not allowed to send media here. Ask the admins to give me permission, and for now I can send it to you in DM.
btn-get-in-dm = 📩 Get in DM
dm-expired = Oops, I don't remember what this was anymore, it's been too long. Could you send me the link again?
yt-trim-invalid-format = Didn't catch that format, sorry. Use START-END, like <code>1:30-2:45</code>, with milliseconds after a comma: <code>1:30,250-2:45</code>. Try again?

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = I'm in the queue, will get to your link soon...
status-retrying-1 = Didn't work the first time, trying again...
status-retrying-access-denied-1 = The service won't let me in. I'll go complain, but first I'll try once more...
status-retrying-access-denied-2 = Access got blocked, looking for a way around...
status-retrying-rate-limited-1 = The service asked me to wait, I'll be quiet for a bit and try again...
status-downloading-1 = Downloading, this will take a moment...
status-processing-1 = Downloaded, just putting the file together...

# Tips after a download, see utils/tips.py
tip-share = You can send recent photos and videos from me to any chat: start a message with <code>@{ $bot_username }</code> and pick a file.
tip-save = Want to keep a file at hand? Reply to it with <code>/save name</code> and find it later in /saves.
tip-groups = You can add me to a group: drop links there and I'll send the files to everyone.
tip-playlist = You can send a link to a whole album or playlist, not just a single track.
tip-caption = I can add the author's caption to posts and even translate it. Turn it on for each service in /settings.
tip-raw = I can send pictures from X, Pinterest and Pixiv as files, without compression. Turn it on in /settings.
tip-yt-audio = You can get just the sound from YouTube: pick audio in the menu under the link.
tip-yt-quality = Want to choose the quality of YouTube videos yourself? Change the menu style in /settings, in the YouTube section.
tip-yt-trim = As a sponsor, you can cut YouTube videos. Turn on the "Advanced" menu style in /settings.
tip-lossless = I can look for a lossless version of a song. Turn it on in /settings, though I won't always find one.
tip-covers = I can send the track cover as a separate file. Turn it on in /settings.
tip-cancel = Playlist turned out too long? <code>/cancel</code> stops the download.
tip-report = Something wrong with a file? Reply to it with <code>/report</code> and I'll tell the developer.
tip-silent = I can send files without a notification sound. Turn off notifications in /settings.
tips-btn-share = 📤 Send to another chat
tips-btn-off = 🔕 Don't show tips
tips-off = Tips are off. You can turn them back on in /settings
