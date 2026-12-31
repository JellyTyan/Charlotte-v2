msg-hello =
    안녕, { $name }! 만나서 반가워 👋
    궁금한 게 있으면 _/help_ 명령을 입력해 봐.
    @charlottesbasement 채널에도 놀러 와. 거기서 소식이랑 소소한 이야기들을 나누고 있어.

msg-help =
    내가 할 수 있는 일이야:
      /start — 메인 메뉴
      /help — 도움말
      /settings — 설정
      /saves — 내 미디어 보관함
      /playlists — 팔로우 중인 플레이리스트
      /copy — 미디어를 클립보드에 복사
      /support — 프로젝트 후원
      /cancel — 다운로드 취소

    <b>지원하는 플랫폼</b> <i>(눌러서 펼치기)</i>:
    <blockquote expandable>
    <b>음악:</b>
      • Spotify
      • Apple Music
      • Deezer
      • SoundCloud
      • YouTube Music
    <i>곡과 앨범 커버, 모든 태그 정보를 찾아 줄게.</i>

    <b>영상:</b>
      • YouTube (영상, Shorts, 오디오 최대 100MB, ⭐ 후원자는 1GB)
      • TikTok (영상과 사진)
      • Douyin (영상과 사진)
      • Instagram (Reels와 게시물)
      • Twitter / X (영상과 이미지)
      • Reddit (게시물의 모든 미디어)

    <b>아트:</b>
      • Pixiv
      • Pinterest
    </blockquote>

    🔍 <b>아무 채팅에서나 바로:</b>
    { inline-rules }
    <i>내가 보낸 미디어를 보관함에 저장하려면 <code>/save &lt;이름&gt;</code>으로 답장해 줘.</i>

    링크만 보내 줘. 나머지는 내가 할게.

processing = 잠깐만, 지금 하고 있어... ⏳
added-to-queue = 대기열에 넣어 뒀어. 앞에 아직 { $count }개 있어.
starting-download = 다운로드 시작할게! 🚀
invalid-callback = 앗, 이 버튼은 이제 안 되네. 미안해.
url-expired = 링크가 만료됐어. 새 링크 보내 줄래?
setting-changed = 완료! *{ $setting }*: { $status }
premium-granted = 와, 무료 후원자 혜택을 받았네! 원하는 만큼 다운로드해 🎉


# System & Payment
service-disabled = 이 서비스는 잠시 꺼져 있어, 미안해. 조금 있다 다시 해 봐.
support-invoice-title = { $amount } ⭐ 후원하기
support-invoice-desc = Charlotte 개발을 후원해 줘!
support-success = 후원해 줘서 정말 고마워 🧡
support-invalid-amount = 별은 1개에서 100,000개 사이로 보내야 해. 다시 입력해 봐:
support-invalid-number = 1부터 100,000 사이의 숫자를 입력해 줘:
payment-invalid-data = 앗, 결제 정보가 잘못됐어.
payment-invalid-format = 앗, 데이터 형식이 맞지 않아.
payment-link-expired = 링크가 만료됐어. 다시 해 봐.
payment-success-download = 후원 고마워! 다운로드 시작할게...
payment-error-refund = 요청을 처리하지 못했어, 미안해. 결제 금액은 돌려줬어...
premium-expired = 후원 기간이 끝났어. 언제든 연장할 수 있어 🌟
bot-ad-disable-alert = 봇 광고를 끄려면 활성화된 후원자 자격이 필요해 (별 100개).
download-failed-refund = 다운로드하지 못했어, 미안해. 별은 돌려줬어.
not-your-request = 네 요청이 아니야.
action-cancelled = 취소했어.
banned-global = 전체 서비스에서 차단됐어.
banned-chat = 이 채팅에서 차단됐어.
too-many-requests = 연속으로 요청이 너무 많이 왔어. 조금만 기다려 줘.
menu-not-yours = 너를 위한 메뉴가 아니야, 미안해.
general-error = 앗, 뭔가 잘못됐어. 나중에 다시 해 볼래?
btn-close = ✕ 닫기

# YouTube Trim
yt-trim-sponsor-only = 영상 자르기는 후원자만 사용할 수 있어.
yt-trim-ask-range = 자르고 싶은 구간을 보내 줘. 예를 들면 <code>1:20-2:45</code> 또는 <code>90-165</code>처럼. 밀리초까지 정확하게 지정하려면 쉼표 뒤에 적어 줘: <code>1:20,250-1:22,5</code>
yt-trim-processing = 영상 자르는 중이야, 잠깐만 기다려 줘...
yt-trim-out-of-bounds = 이 구간은 영상 길이({ $duration })를 벗어나. 다시 해 볼래?
yt-btn-full = 🎬 전체 영상
yt-btn-trim-locked = ★ 자르기
yt-btn-cancel = 취소
yt-ask-quality = 품질을 선택해 줘:
yt-btn-video = 영상 다운로드
yt-btn-audio = 오디오 다운로드
yt-btn-continue = 다음
yt-btn-advanced = 고급 설정
yt-btn-trim = 자르기
yt-btn-trim-active = ✓ 자르기
yt-btn-back = 뒤로
yt-label-channel = 채널: { $uploader }
yt-label-duration = 길이: { $duration }

btn-add-group = ➕ 그룹에 추가
btn-my-settings = ⚙️ 내 설정
already-downloading = 이미 다운로드 중이야, 조금만 기다려 줘 🐾


# Errors
error-invalid-url = 앗, 이 링크에 문제가 있는 것 같아 🥺
error-private-content = 미안해, 비공개 콘텐츠라서 접근할 수 없어.
error-login-required = 로그인해야 볼 수 있는 콘텐츠인데 나는 계정 없이 들어가거든, 미안해.
error-nsfw-sponsor-only = 18+ 콘텐츠야. 이런 건 후원자에게만 보내고 있어.
error-nsfw-disabled = 이 채팅에서는 18+ 콘텐츠가 꺼져 있어. /settings 메뉴에서 켤 수 있어.
error-large-file = 파일이 너무 커. 100 MB까지, 후원자는 1 GB까지 보낼 수 있어 😔
error-not-allowed = 미안해, 이 채팅의 설정에서 이 기능이 꺼져 있어.
error-internal = 앗, 내 쪽에서 뭔가 고장 났어... 조금 있다 다시 해 볼래?
error-not-found = 여기저기 찾아봤는데 이 링크로는 아무것도 못 찾았어. 삭제된 건 아닐까?
error-track-not-found = 곡은 찾았는데 다운로드할 수 있는 곳이 없어, 미안해 🥺
error-region-restricted = 미안해, 내 지역에서는 차단된 콘텐츠라 가져올 수 없어.
error-age-restricted = 18+ 콘텐츠라서 접근할 수 없어, 미안해 🙈
error-download-canceled = 알겠어, 다운로드를 멈췄어.
error-generic = 앗, 뭔가 잘못됐어. 미안해.
error-not-supported = 아직 이 링크에서는 다운로드할 줄 몰라, 미안해. 파일 자체가 아니라 웹페이지 링크 아닐까?
error-rate-limited = 서비스가 잠깐 기다려 달래. 1분 뒤에 다시 해 볼래?
error-queue-full = 대기 중인 링크가 이미 너무 많아. 이건 조금 있다가 다시 보내 줄래?
error-preview-only = 전체 곡이 아니라 30초 미리 듣기만 다운로드했어, 미안해.

download-cancel = 취소할게! 이제 멈췄어.
download-no-found = 음, 여기에는 취소할 게 없어.
downloading-tracks = 곡들을 모으는 중이야...
download-stats = 완료: 다운로드 성공 { $success }곡, 실패 { $failed }곡.
all-tracks-success = 모든 곡을 다운로드했어, 야호! 🎉
total-tracks = 전체 곡 수: { $count }
release-date = 발매일: { $date }
year = 연도: { $year }
playlist-stopped = 플레이리스트 다운로드를 멈췄어.
skipped-track = 이 곡은 건너뛰었어: { $title }
yt-btn-topich = TOPICH
yt-sponsor-only = 이 기능은 후원자만 쓸 수 있어, 미안해!

# Sponsor & Support
support-text =
    Charlotte는 열정으로 운영되는 비영리 프로젝트야. 광고나 제한 없이 미디어를 저장하고 다운로드할 수 있게 도와주고 있어.

    서버 비용은 한 달에 약 12유로이고, 사비로 부담하고 있어. 이 봇은 언제나 무료로 모두에게 열려 있을 거야.

    <b>후원자 혜택:</b>
    • YouTube: 영상 최대 100MB에서 1GB로 확대
    • YouTube: TOPICH, 최고 품질의 원본 파일
    • YouTube: 보내기 전에 영상 자르기
    • Instagram과 TikTok의 더 좋은 품질
    • Twitter, Reddit, Pixiv의 NSFW 미디어
    • 저장 한도 200개에서 1,000개로 확대

    <b>별이 모이는 방법:</b>
    네가 보내는 별은 10개든 50개든 모두 차곡차곡 쌓여. 100 ⭐마다 후원자 자격 30일을 얻고, 이미 후원 중이라면 현재 기간에 그만큼 더해져. 금액에 상관없이 후원하면 감사 명단에 네 이름이 올라가.{ $status }

    모든 후원이 큰 힘이 돼. 함께해 줘서 고마워 ⭐

support-status-lifetime =
    ⭐ <b>네 상태:</b> 후원자 (평생)

support-status-active =
    ⭐ <b>네 상태:</b> 후원자 ({ $date }까지)
    다음 연장까지 모인 별: { $progress }/100 ⭐

support-status-progress =
    후원자 자격까지 모인 별: { $progress }/100 ⭐

support-btn-sponsor = ⭐ 30일 후원 (100 ⭐)
support-btn-coffee = ☕ 커피 사 주기
support-btn-stars = ⭐ 별 보내기
support-btn-supporters = 🤍 감사 명단
support-btn-back = 🔙 뒤로

support-wall-empty =
    <b>감사 명단</b>

    아직 아무도 없어. 하지만 나를 후원하고 이 명단에 이름을 올리는 첫 사람이 될 수 있어 ⭐

support-wall-text =
    <b>감사 명단</b>

    내가 계속 일하고 성장할 수 있게 도와주는 모두에게 고마워:

    { $supporters }

    모두의 후원이 큰 힘이 돼 ⭐

support-choose-stars = 나를 후원할 별의 개수를 골라 줘:
support-stars-ten = ⭐ 별 10개
support-stars-fifty = ⭐ 별 50개
support-stars-hundred = ⭐ 별 100개
support-stars-custom = ✏️ 직접 입력

support-custom-prompt = 보내고 싶은 별의 개수를 입력해 줘 (1~100,000개):

support-success-sponsor =
    { $stars } ⭐를 보내 줘서 정말 고마워!
    후원자 자격이 { $days }일 동안 활성화됐어 ({ $date }까지). 감사 명단에도 네 이름을 올렸어.

support-success-tip =
    { $stars } ⭐를 보내 줘서 정말 고마워!
    네 후원이 큰 힘이 돼. 후원자 자격까지 { $progress }/100 ⭐를 모았어.

# Report command
report-reply-required = 문제가 생긴 내 메시지에 <code>/report</code> 명령으로 답장해 줘.
report-not-bot-message = 이 명령은 내가 보낸 메시지에 답장할 때만 쓸 수 있어 🐾
report-success = 알려 줘서 고마워! 개발자에게 전달했어. 곧 확인해 볼게 🧡
error-send-failed = 앗, Telegram에서 이 파일을 받지 않았어. 다시 해 볼래?
error-no-media-rights = 앗, 여기서는 미디어를 보낼 권한이 없어. 관리자에게 권한을 달라고 부탁해 줘. 그동안은 개인 채팅으로 보내 줄 수 있어.
btn-get-in-dm = 📩 개인 채팅으로 받기
dm-expired = 앗, 시간이 너무 지나서 뭐였는지 기억이 안 나. 링크를 다시 보내 줄래?
yt-trim-invalid-format = 이 형식을 알아볼 수 없어. 시작-끝 형식으로 입력해 줘. 예를 들면 <code>1:30-2:45</code>, 밀리초는 쉼표 뒤에 적어 줘: <code>1:30,250-2:45</code>. 다시 해 볼래?

# Task stage statuses (media-core /status: stage, reason); suffix -1..-3 = random variants
status-queued-1 = 대기 중이야. 곧 네 링크 차례가 올 거야...
status-retrying-1 = 한 번에 안 됐어, 다시 해 볼게...
status-retrying-access-denied-1 = 서비스가 나를 안 들여보내 줘. 살짝 항의도 하고, 다시 시도해 볼게...
status-retrying-access-denied-2 = 접근이 막혔어, 다른 방법을 찾는 중이야...
status-retrying-rate-limited-1 = 서비스가 기다려 달래. 잠깐 조용히 있다가 다시 해 볼게...
status-downloading-1 = 다운로드 중이야, 조금 걸릴 거야...
status-processing-1 = 다운로드했어, 이제 파일을 합치기만 하면 돼...

# Tips after a download, see utils/tips.py
tip-share = 내가 최근에 보낸 사진과 동영상은 어느 채팅에나 보낼 수 있어. 메시지를 <code>@{ $bot_username }</code> 으로 시작하고 파일을 골라 줘.
tip-save = 파일을 가까이 두고 싶어? <code>/save 이름</code> 으로 답장하면 나중에 /saves 에서 찾을 수 있어.
tip-groups = 나를 그룹에 추가할 수 있어. 거기에 링크를 보내면 모두에게 파일을 보내 줄게.
tip-playlist = 한 곡뿐 아니라 앨범이나 플레이리스트 전체 링크도 보낼 수 있어.
tip-caption = 게시물에 작성자의 글을 붙이고 번역까지 할 수 있어. /settings 에서 서비스별로 켜 줘.
tip-raw = X, Pinterest, Pixiv 이미지를 압축 없이 파일로 보낼 수 있어. /settings 에서 켜 줘.
tip-yt-audio = YouTube에서 소리만 받을 수도 있어. 링크 아래 메뉴에서 오디오를 골라 줘.
tip-yt-quality = YouTube 영상 화질을 직접 고르고 싶어? /settings 의 YouTube 항목에서 메뉴 모양을 바꿔 봐.
tip-yt-trim = 스폰서라면 YouTube 영상을 자를 수 있어. /settings 에서 고급 메뉴를 켜 줘.
tip-lossless = 노래의 무손실 버전을 찾아볼 수 있어. /settings 에서 켜면 되는데, 항상 찾지는 못해.
tip-covers = 곡 커버를 따로 파일로 보낼 수 있어. /settings 에서 켜 줘.
tip-cancel = 플레이리스트가 너무 길어? <code>/cancel</code> 로 다운로드를 멈출 수 있어.
tip-report = 파일에 문제가 있어? <code>/report</code> 로 답장하면 개발자에게 전할게.
tip-silent = 알림 소리 없이 파일을 보낼 수 있어. /settings 에서 알림을 꺼 줘.
tips-btn-share = 📤 다른 채팅에 보내기
tips-btn-off = 🔕 표시 안 함
tips-off = 팁을 껐어. /settings 에서 다시 켤 수 있어
