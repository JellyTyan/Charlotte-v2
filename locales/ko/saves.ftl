saves-usage = 미디어 보관함에 저장하려면:
    영상, 사진, GIF 또는 음악이 있는 메시지에 <code>/save &lt;이름&gt;</code> 명령으로 답장해 줘

saves-no-name = 저장할 이름을 적어 줘. 예를 들면 <code>/save 고양이</code>.

saves-name-too-long = 이름이 너무 길어. 최대 128자까지 쓸 수 있어.

saves-no-media = 이 메시지에서 알맞은 미디어(영상, 사진, 오디오 또는 GIF)를 찾지 못했어.

saves-bot-only = 나를 통해 다운로드한 것만 저장할 수 있어. 내 메시지에 <code>/save &lt;이름&gt;</code>으로 답장해 줘.

saves-limit-reached = 저장 공간이 다 찼어 (<b>{ $current }/{ $limit }</b>). /saves 명령으로 안 쓰는 걸 좀 지워 볼래?

saves-saved = { $emoji } ‘<b>{ $label }</b>’(으)로 저장했어!

    { $status }

    아무 채팅에서나 보낼 수 있어:
    <code>@{ $bot_username } { $label }</code>

    전체 저장 항목: /saves

saves-status-private = 🔒 <i>개인, 너만 볼 수 있어</i>
saves-status-public = 🌐 <i>공개, 누구나 검색할 수 있어</i>
saves-status-pending = ⏳ <i>공개 보관함에 등록하기 위해 검토 중</i>

saves-btn-make-public = 🌐 공개로 전환
saves-btn-make-private = 🔒 개인으로 전환
saves-toast-public = 이제 누구나 이 밈을 검색할 수 있어!
saves-toast-pending = 검토를 요청했어. 승인되면 공개 검색에 나타날 거야.
saves-toast-private = 숨겼어, 이제 너만 볼 수 있어.

saves-empty = 아직 보관함이 비어 있어.

    미디어를 추가하려면 다운로드한 영상, 사진, 음악에 <code>/save &lt;이름&gt;</code>으로 답장해 줘

saves-header = <b>네 미디어 보관함</b> ({ $count }):

saves-deleted-toast = 저장 항목에서 삭제했어.
saves-missing-toast = 이 항목을 찾지 못했어. 이미 삭제된 걸까?

saves-mod-approved =
    <b>저장 항목이 승인됐어!</b> 🎉

    밈 ‘<b>{ $label }</b>’이 검토를 통과해서 이제 누구나 공개 검색에서 볼 수 있어.

saves-mod-rejected =
    <b>공개 요청이 거절됐어</b>

    밈 ‘<b>{ $label }</b>’이 검토를 통과하지 못했지만 개인 저장 항목에는 남아 있어 🔒

copy-usage = 미디어를 클립보드에 복사하려면:
    영상, 사진, GIF 또는 음악이 있는 메시지에 <code>/copy</code> 명령으로 답장해 줘

copy-bot-only = 내가 보낸 것만 복사할 수 있어. 내 메시지에 <code>/copy</code>로 답장해 줘.

copy-no-media = 이 메시지에서 알맞은 미디어(영상, 사진, 오디오 또는 GIF)를 찾지 못했어.

copy-copied = <b>클립보드에 복사했어!</b>

    아무 채팅에서나 붙여 넣으려면 이렇게 입력해:
    <code>@{ $bot_username } paste</code>

    <i>클립보드는 한 시간 동안 유지돼</i>

saves-banned-alert = 공용 보관함에 밈을 공개하는 권한이 제한됐어.
saves-mod-banned =
    <b>권한이 제한됐어</b>

    관리자가 공개 보관함에 밈을 제출할 수 없게 했어. 개인 저장 항목은 그대로 있어 🔒

saves-label-reserved = ‘<b>{ $label }</b>’은 봇 명령에 쓰이는 이름이야. 다른 이름을 지어 줘!
saves-label-trash = 이름이 너무 짧거나 기호로만 되어 있어. 알아보기 쉬운 이름을 지어 줘.
saves-dupe-media = 이 파일은 이미 ‘<b>{ $existing_label }</b>’이라는 이름으로 저장되어 있어.
saves-dupe-public = 이 파일은 이미 공개 밈 보관함에 있어!
saves-rename-remoderation = 이름을 바꿨어. 밈은 공개 검색에 나타나기 전에 다시 검토를 받을 거야.

saves-list-hint = 보고 싶거나 관리할 저장 항목을 골라 줘:
saves-card =
    { $emoji } <b>{ $label }</b>

    { $status }
    👁 사용 횟수: <b>{ $uses }</b>
    📅 추가 날짜: <b>{ $date }</b>

    <i>아무 채팅에서나 보내기:</i>
    <code>@{ $bot_username } { $label }</code>
saves-btn-preview = 👁 미리 보기
saves-btn-send = 🚀 채팅에 보내기
saves-btn-rename = ✏️ 이름 변경
saves-btn-delete = 🗑 삭제
saves-btn-back = ◀️ 목록으로
saves-btn-close = ❌ 닫기
saves-btn-cancel = ◀️ 취소
saves-foreign-library = ❌ 네 미디어 보관함이 아니야
saves-preview-failed = 미리 보기를 보내지 못했어.
saves-rename-prompt =
    ✏️ <b>이름 변경</b> ‘{ $label }’

    새 이름을 메시지로 보내 줘 (최대 { $max }자):
saves-renamed = ✅ 이름을 바꿨어: ‘<b>{ $label }</b>’
saves-label-word-too-long = 이름에 너무 긴 단어가 있어. 조금 더 짧은 이름으로 지어 줘.
