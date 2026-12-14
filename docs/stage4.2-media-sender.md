# Stage 4.2 — Media delivery decomposition

`senders.media_sender.MediaSender().send(...)` keeps its existing signature and
remains the entry point for handlers. The orchestrator delegates to:

- `media_content.py`: classification and service name mapping;
- `media_files.py`: file source selection, size checks and cleanup;
- `captions.py`: shared visual caption generation;
- `retry.py`: existing Redis limiter and FloodWait retries;
- `telegram_sender.py`: Telegram media groups, audio and animations;
- `media_cache.py`: dump-channel uploads and database cache writes;
- `dm_fallback.py`: private-chat delivery offer;
- `delivery_events.py`: message context, history, reactions and statistics.

The orchestrator owns the component instances and their original lifetimes.
It still commits the caller's session before the dump and before delivery,
finalizes paid downloads only after all expected messages arrive, and always
runs file cleanup after entering the delivery try/finally. Metric names,
labels, observation boundaries, cache and Redis payloads are unchanged.
The original `ChatActionSender` import stays in `media_sender.py` and is passed
into `TelegramSender`, so the separately maintained safe-chat-action patch
also governs the extracted transport. No new dependencies or DB migrations.

This is a behavior-preserving extraction, not a rewrite of the retry policy,
partial-delivery behavior, dump locking or file lifecycle. The dump lock and
cleanup list retain their per-instance scope; the sender is not designed for
concurrent calls on the same instance. No global locking is introduced.

## Verification

```sh
uv run --locked --extra bot python -m unittest discover -s tests -p test_media_sender.py -v
uv run --locked --extra bot python -m unittest discover -s tests -v
uv run --locked --extra bot ruff check senders
```

The new tests isolate Telegram, Redis and DB I/O. They do not prove Telegram's
server-side behavior. Before production, run DEV smoke tests for photos and
albums, video, audio with covers, GIF/raw files, cache hits, group permissions
and a paid download. Check `charlotte_delivery_duration_seconds` outcomes in
Prometheus. Compare errors and latency against the previous release.
