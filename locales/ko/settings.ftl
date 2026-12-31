settings-welcome = 안녕! 여기서는 원하는 대로 설정을 바꿀 수 있어.
settings-back = 🔙 뒤로
settings-title = 설정
settings-no-permission = 앗, 이 설정을 바꿀 권한이 없어.
settings-saved = 설정을 업데이트했어! ✨
settings-no-allowed-groups = 이 설정은 그룹에서 쓸 수 없어, 미안해.
settings-no-allowed-dm = 이 설정은 개인 채팅에서 바꿀 수 없어.

btn-language = 언어
btn-title-language = 설명
btn-blocked-services = 서비스 차단

btn-send-raw = { $is_enabled ->
    [true] 🟢 파일로 보내기
    *[false] ⚪ 파일로 보내기
}
btn-send-music-covers = { $is_enabled ->
    [true] 🟢 앨범 커버
    *[false] ⚪ 앨범 커버
}
btn-send-reactions = { $is_enabled ->
    [true] 🟢 리액션
    *[false] ⚪ 리액션
}
btn-negativity = { $is_enabled ->
    [true] 🟢 까칠한 리액션
    *[false] ⚪ 까칠한 리액션
}
btn-auto-translate = { $is_enabled ->
    [true] 🟢 자동 번역
    *[false] ⚪ 자동 번역
}
btn-auto-caption = { $is_enabled ->
    [true] 🟢 설명
    *[false] ⚪ 설명
}
btn-notifications = { $is_enabled ->
    [true] 🟢 알림
    *[false] ⚪ 알림
}
btn-allow-playlists = { $is_enabled ->
    [true] 🟢 플레이리스트
    *[false] ⚪ 플레이리스트
}
btn-allow-nsfw = { $is_enabled ->
    [true] 🟢 NSFW
    *[false] ⚪ NSFW
}

desc-send-raw = 미디어를 파일로 보낼게. 그래야 품질이 더 좋아.
desc-send-music-covers = 각 곡에 앨범 커버를 첨부할게.
desc-send-reactions = 진행 상황을 알 수 있도록 이모지로 반응할게.
desc-negativity-mode = 조금 더 까칠한 이모지로 반응할게.
desc-send-notifications = 미디어를 소리 없이 받고 싶다면 꺼 줘.
desc-auto-caption = 미디어를 직접 확인하고 설명을 붙일게.
desc-auto-translate-titles = 영상 설명을 네 언어로 번역할게.
desc-allow-playlists = 플레이리스트 전체를 다운로드할게. 사용할 때 조심해.
desc-allow-nsfw = 이 채팅에서 NSFW 콘텐츠 허용.
desc-lossless-mode = 곡의 무손실 버전을 찾아볼게. 찾을 수 있을지는 모르겠어. Mac용 텔레그램에서 재생되지 않으면 파일을 다운로드해서 다른 플레이어로 열어 줘.

setting-status-changed = { $is_enabled ->
    [true] *{ $setting_name }* 설정을 켰어!
    *[false] *{ $setting_name }* 설정을 껐어.
}

pick-language = 언어를 골라 줘 🌍
pick-title-language = 설명에 사용할 언어를 골라 줘
language-changed = 이제 *{ $language }* 언어로 말할게!
language-updated = 언어를 바꿨어.
title-language-changed = 이제 설명은 *{ $language }* 언어로 표시될 거야.
title-language-updated = 설명 언어를 바꿨어.
setting-updated = 완료, 업데이트했어.
invalid-setting = 음, 모르는 설정이야.
error-updating = 업데이트하지 못했어, 미안해. 다시 해 볼까?
enabled = 켜짐
disabled = 꺼짐
enable = 켜기
disable = 끄기
back = 뒤로
service-status-changed = { $service } 서비스가 이제 { $status } 상태야.
blocked = 차단됨
unblocked = 차단 해제됨
settings-not-found = 이 설정을 찾을 수 없어.
no-permission-service = 이 설정을 바꿀 수 없어.
error-service-status = 서비스 상태를 바꾸지 못했어, 미안해.
current-status = 현재 상태: { $status }

btn-configure-services = ⚙️ 서비스 설정
settings-select-service = 설정할 서비스를 골라 줘:
settings-service-title = **{ $name } 설정**
btn-lossless = { $is_enabled ->
    [true] 🟢 무손실 (LOSSLESS)
    *[false] ⚪ 무손실 (LOSSLESS)
}
btn-service-enabled = { $is_enabled ->
    [true] 🟢 서비스
    *[false] ⚪ 서비스
}

btn-news-spam = { $is_enabled ->
    [true] 🟢 소식 알림
    *[false] ⚪ 소식 알림
}
desc-news-spam = 새 소식과 업데이트를 보낼 수 있게 해 줘.

btn-bot-sign = { $is_enabled ->
    [true] 🟢 봇 서명 🧡
    *[false] ⚪ 봇 서명 🧡
}
desc-bot-sign = 미디어에 ‘Charlotte 🧡’ 서명을 붙여. 무료로 끌 수 있어.

btn-tips = { $is_enabled ->
    [true] 🟢 팁
    *[false] ⚪ 팁
}
desc-tips = 다운로드 후 가끔 내가 할 수 있는 일을 짧게 알려 줄게. 1분 뒤에 저절로 사라져.

btn-detect-links-anywhere = { $is_enabled ->
    [true] 🟢 메시지 속 링크
    *[false] ⚪ 메시지 속 링크
}
desc-detect-links-anywhere = 메시지 안의 링크에도 반응할게. 끄면 링크 하나만 있고 다른 내용은 없는 메시지에만 답장할게.

btn-simple-mode = { $is_enabled ->
    [true] 🟢 간단 모드
    *[false] ⚪ 간단 모드
}
desc-simple =
    간단한 YouTube 인터페이스:
    켜짐 — 버튼 두 개(영상 또는 오디오)만 표시, 최대 100MB(후원자는 1GB)까지 최고 품질로 다운로드.
    꺼짐 — 해상도 선택, 영상 자르기(후원자용).

btn-youtube-ui-mode = YouTube 인터페이스
yt-ui-mode-simple = 간단
yt-ui-mode-balance = 균형
yt-ui-mode-advanced = 고급
desc-youtube-ui-mode =
    YouTube 다운로드 인터페이스를 골라 줘:

    • 간단 — 버튼 두 개(영상 / 오디오), 한 번 눌러 다운로드.
    • 균형 — 한 번 눌러 최고 품질 선택, 고급 설정도 사용 가능.
    • 고급 — 모든 품질과 오디오 트랙 선택, 영상 자르기(Trim).

btn-experimental = 🧪 새로운 기능
desc-experimental-features =
    실험 기능은 최신 공식 Telegram 앱에서만 작동하고, 오래된 버전이나 타사 앱에서는 불안정할 수 있어.

btn-ephemeral-messages = { $is_enabled ->
    [true] 🟢 너에게만 보임
    *[false] ⚪ 너에게만 보임
}
desc-ephemeral-messages = 그룹에서 안내 메시지를 너만 볼 수 있는 일시적 메시지로 보낼게. 끄면 자동으로 삭제되는 일반 메시지를 보낼게.

btn-chat-banned-users = 🚫 채팅 차단 목록
desc-chat-banned-users = 이 채팅에서 차단된 사용자를 관리해.
cban-usage = 사용자 ID를 입력하거나 해당 메시지에 답장해 줘: <code>/cban &lt;user_id&gt;</code>
cban-cannot-ban-self = 자기 자신은 차단할 수 없어.
cban-cannot-ban-admin = 채팅 관리자는 차단할 수 없어.
cban-cannot-ban-bot = 봇은 차단할 수 없어.
cban-success = 사용자 <code>{ $user_id }</code>를 이 채팅에서 차단했어.
cban-already-banned = 사용자 <code>{ $user_id }</code>는 이미 이 채팅에서 차단되어 있어.
cunban-usage = 사용자 ID를 입력하거나 해당 메시지에 답장해 줘: <code>/cunban &lt;user_id&gt;</code>
cunban-not-banned = 사용자 <code>{ $user_id }</code>는 이 채팅에서 차단되어 있지 않아.
cunban-success = 사용자 <code>{ $user_id }</code>의 이 채팅 차단을 해제했어.
cbanlist-empty = 이 채팅에는 차단된 사용자가 없어.
cbanlist-title = <b>채팅 차단 목록:</b>
btn-unban-user = ❌ { $user_id } 차단 해제

# Followed playlists, see handlers/playlists.py
btn-playlist-watches = 🔔 플레이리스트
watch-btn-on = 🔔 플레이리스트 팔로우
watch-btn-off = 🔕 팔로우 취소
watch-btn-all = ⬇️ 모두 다운로드
watch-on = 팔로우했어! 새 곡이 올라오면 여기로 보내 줄게. 하루에 몇 번씩 확인해.
watch-off = 이제 이 플레이리스트는 팔로우하지 않아.
watch-limit = 이미 플레이리스트 { $limit }개를 팔로우하고 있어. 이게 최대야. /settings 에서 뺄 수 있어
watch-limit-free = 이미 플레이리스트 { $limit }개를 팔로우하고 있어. 후원자는 { $sponsor }개까지 가능해. /settings 에서 뺄 수 있어
watch-expired = 이 버튼은 만료됐어. 플레이리스트 링크를 다시 보내 줘.
watch-new = 🔔 플레이리스트 { $title }에 새 곡이 있어
watch-many = 🔔 플레이리스트 { $title }의 새 곡: { $count }곡. 다운로드할까?
watch-gone = 플레이리스트 { $title }이(가) 더는 열리지 않아. 삭제됐거나 비공개가 된 것 같아. 팔로우를 멈췄어.
watch-nothing = 이 곡들은 이미 다운로드했거나 플레이리스트에 더는 없어.
watch-list =
    🔔 팔로우 중인 플레이리스트: { $count }/{ $limit }. 새 곡은 여기로 보내 줄게.

    팔로우를 취소하려면 플레이리스트를 눌러.
watch-list-empty =
    🔔 아직 팔로우하는 플레이리스트가 없어.

    아래 버튼으로 추가해 줘. 다운로드하지 않고 새 곡만 보내 줄게. 최대 { $limit }개까지 고를 수 있어.
watch-btn-add = ➕ 플레이리스트 추가
# Must start with ➕, see handlers/playlists.py
watch-add = ➕ 이 메시지에 플레이리스트 링크로 답장해 줘.
watch-added = 🔔 플레이리스트 { $title } 팔로우를 시작했어! 지금 곡 수: { $count }.
watch-not-playlist = 이건 플레이리스트 링크가 아니야. Spotify, Apple Music, Deezer, YouTube Music, SoundCloud 플레이리스트를 팔로우할 수 있어.
