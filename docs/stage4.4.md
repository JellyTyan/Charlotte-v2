# Stage 4.4: shared music pipeline

> Historical Stage 4.4 baseline. Stage 4.4.1 supersedes the legacy
> transport and endpoint details below; see [stage4.4.1.md](stage4.4.1.md).

Five service routers retain their public handlers, regexes, URL normalization,
settings lookup and `process_track` signatures. Shared helpers live in
`modules/services/_music_tracks.py` (audio cache, quality selection, transport,
MediaSender) and `_music_collections.py` (metadata, album/playlist dispatch,
sequential downloads and summary). The existing `cache_check` and
`fetch_core_download` names remain available in each handler.

## Compatibility boundaries

| Service | Quality | Transport | Stop collection on queue full | Skip unexpected track errors |
| --- | --- | --- | --- | --- |
| Spotify | selectable | TaskManager /enqueue | yes | yes |
| Apple Music | selectable | TaskManager /enqueue | yes | yes |
| Deezer | selectable | TaskManager legacy /download | yes | yes |
| SoundCloud | standard only | TaskManager /enqueue | no | no |
| YouTube Music | standard only | TaskManager /enqueue | no | yes |

- Preserve the original ISRC cache keys, metadata fields and file IDs. For
  selectable quality, cache by the returned download type; for standard-only
  services, always use the default key. Preserve the second default-cache lookup
  on selectable-quality misses and fallback.
- Preserve the existing DB commit boundaries, including SoundCloud's single
  commit before each metadata/download request. Metadata and legacy Deezer
  requests retain the existing hard-coded endpoint; queued downloads retain the
  configured lossless Core URL.
- Preserve cancellation, logging and statistics, including the differing
  queue-full and unexpected-error policies. No retry or concurrency changes.
- ChatActionSender is passed from each handler, so the original and separate
  safe ChatActionSender implementations can both be retained.
- No schema, settings, dependencies, Compose or metric changes. Direct imports
  from the Stage 4.1 repositories replace CRUD facade imports in these handlers.

## Checks

`python -m unittest discover -s tests -p test_music_pipeline.py -v`

Tests exercise mocked I/O and do not replace smoke tests with actual Telegram,
Core and PostgreSQL. In DEV, verify cache hits/misses, both selectable qualities,
lossless fallback, album/playlist cancellation, group playlist permissions and
short-link handling. Compare delivery outcomes and queue metrics after deploying.

## Deferred

Unifying queue-full and unexpected-error behavior, removing redundant commits or
cache lookups, using configured URLs for legacy requests, removing unused legacy
helper exports and changing collection caption escaping are separate behavior
changes, deliberately excluded here.
