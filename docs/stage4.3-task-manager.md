# Stage 4.3 — TaskManager

`tasks.task_manager.TaskManager` and the singleton `task_manager` remain the application API.
Existing imports (`DownloadQueueFull`, `DownloadScope`, `resolve_url`, `wait_for_media_task`,
and the error mapping helpers) are re-exported. No handler, configuration, migration,
metric name or Core endpoint changes are required.

## Components

- `task_manager.py`: selects the Core URL and Redis result prefix, owns the scheduler,
  coordinates slot acquisition and Core transport, exposes the cancellation API.
- `download_scheduler.py`: per-user and global semaphores, active/waiting accounting,
  cancellation-safe slot acquisition, legacy coroutine runner (including closing an
  unstarted coroutine when admission fails).
- `download_cancellation.py`: request/playlist scopes, admission limit, context-local
  cancellation and cancellation of all existing scopes for a user. The registry owns
  admission accounting; the scheduler reads it for metrics.
- `core_client.py`: HTTP enqueue, status, cancel, URL resolution, Redis result polling,
  progress messages and cleanup. It borrows the caller's HTTP client; it does not close it.
- `core_results.py`: terminal response handling and translation to `BotError`.
- `core_contracts.py`: optional TypedDict fields for wire envelopes. These are static
  annotations only. Service-specific result data remains an open dictionary, without
  validation or coercion that could reject new fields or change legacy response handling.
- `download_metrics.py`: outcome classification and the original Core timing decorator.

## Invariants

- One `DownloadScope` per request/playlist, reused for nested calls for the same user.
- Admission capacity is `max_active + max_pending`; the per-user scope cap is unchanged.
- User semaphore is acquired before the global semaphore. Scope cancellation releases
  acquired permits, and fresh scopes are not poisoned by earlier `/cancel` commands.
- The Core operation histogram still includes admission and queue wait; the queue histogram
  is separate. `metrics_snapshot()` retains the same keys and meanings.
- `/enqueue` accepts HTTP 200/202; Redis is checked in the original order; status polling,
  failure/deadline limits, cancellation, progress cleanup, and resolve TTL are unchanged.
- No new HTTP clients, Redis connections or singleton scheduler state are introduced.

Known existing limitations deliberately outside this refactor: the server may accept an
in-flight enqueue before the caller learns the task ID, so external cancellation during
that interval cannot guarantee remote cleanup. Timeout and cancellation race policies,
logging contents and service-specific payload validation are not redesigned here.

## Verification

```sh
uv run --locked --extra bot python -m unittest discover -s tests -p test_task_manager.py -v
uv run --locked --extra bot python -m unittest discover -s tests -v
uv run --locked --extra bot ruff check tasks
```

In DEV verify one media-core download, one lossless-core download, Deezer's legacy
coroutine path, cancellation of queued/active work and a fresh download after `/cancel`.
Confirm queue gauges return to zero when idle and Core operation metrics retain the
`backend`, `service` and `outcome` labels. No real external service is required by the
new unit tests; HTTP calls use HTTPX MockTransport or mocks and Redis is stubbed.
