# Stage 4.4.1: unified queued music transport

All five music handlers now use `TaskManager.run_media_download` and the
configured `LOSSLESS_CORE_URL` for track downloads. Metadata requests keep
`POST /metadata` but use the same configured base URL. A trailing slash is
normalized. No settings, dependencies, Compose or database changes are needed.

## Deezer migration

Deezer previously used the local coroutine scheduler and synchronous
`POST /download` (600-second HTTP timeout). It now submits the same payload
shape as Spotify and Apple Music: `isrc`, `search_query`, `lossless`, `user_id`,
`url`. The shared transport uses `POST /enqueue`, Redis `lossless:result:<id>`,
`GET /status/<id>` as fallback, and `POST /cancel/<id>` for cancellation.
The existing Core timing histogram now includes Deezer download operations
with `backend="lossless", service="Deezer"`. The enqueue timeout is 15 seconds;
the shared polling deadline is 1800 seconds, with a consecutive status failure
limit. Progress messages follow the existing Core status contract.

Cache keys, returned quality handling, DB commit boundaries, URL normalization,
collection ordering and queue-full policies are unchanged. Cancellation and
local queue refusal still do not trigger a standard-quality retry. Other
BotError failures retain the existing lossless-to-standard quality fallback.
The queued transport uses its own error mapping, not the old synchronous HTTP
error parser; exact backend error classifications can therefore differ.

Remove the unused synchronous download helpers in all five handlers and the
`legacy_fetch` branch. Keep `TaskManager.run_download` as a generic compatibility
API (also exercised by scheduler tests); keep `handle_lossless_response` for
metadata. There is deliberately no fallback to synchronous `/download`:
retrying another transport after a lost response could duplicate remote work.
No server-side endpoint is removed by this patch.

## Verification

Run `python -m unittest discover -s tests -p test_music_pipeline.py -v`.
The Deezer regression tests use the real local TaskManager with HTTP and Redis
test doubles to verify payloads, result keys, HTTP polling, metrics, cancellation,
slot cleanup and quality fallback. The real lossless-core source and runtime
are not part of this repository, so server compatibility is not proven here.

In DEV, verify uncached Deezer tracks in standard and lossless modes, a
lossless-to-standard fallback, album/playlist downloads and `/cancel` on an
active download. Check `/enqueue` and `/status` logs, correct errors and
`charlotte_core_operation_duration_seconds_count{backend="lossless",service="Deezer"}`
in Prometheus. A cache hit does not exercise the transport. If the deployed
Core cannot serve the queued contract, revert this change rather than attempting
a duplicate synchronous request. Existing Spotify and Apple Music usage is
client-side evidence for the contract, not an integration test for Deezer.
