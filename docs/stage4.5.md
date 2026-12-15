# Stage 4.5 — visual service handlers

Seven visual post routers (TikTok, Douyin, Instagram, Reddit, Pixiv, Twitter and Pinterest) share `_visual_posts.run_visual_post`. Each router retains its regex, URL normalization, premium lookup and service-specific metadata mapping. `PostTarget` carries the normalized URL and cache keys, while `PostDelivery` describes one ordered delivery. The caller supplies its existing chat action sender, so both standard and safe chat action installations remain supported.

The shared flow retains cache-hit delivery before recording, DB commit before Core I/O, existing queued Core payloads and the delivery order. Reddit, Pixiv and Twitter keep their existing sponsor/chat restrictions and error codes; Pinterest retains its separate per-pin keys, collection ordering and sending inside the recording action. TikTok keeps the original URL fallback cache lookup. TikTok/Douyin keep background audio. Existing moderation semantics (including the separate parent tweet handling) are not changed.

YouTube's Core metadata requests, full/clip payloads and media mapping now live in `youtube/core_client.py`. The handler still exposes the same helper names and owns the FSM, payment settlement, background tasks and delivery orchestration. The existing metadata endpoint/address is unchanged in this refactor.

No schema, dependencies, Compose, configuration, task limits or metric changes. Test in DEV before deploying: fresh and cached posts, redirected URLs, restricted posts, Pinterest collections, Twitter replies, and YouTube full/audio/clip and paid delivery. Unit tests use simulated boundaries; they do not prove end-to-end Core or Telegram behavior.

```sh
uv run --locked --extra bot python -m unittest discover -s tests -p test_visual_pipeline.py -v
uv run --locked --extra bot ruff check modules/services
```
