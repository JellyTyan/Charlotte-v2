"""Result files that Charlotte Engine keeps until the bot has sent them.

delete_files() reports what the bot no longer needs. Once every media file of a
result is gone, the engine is told to drop the whole attempt. A result that is
never sent expires in the engine by itself (6 hours).
"""
import logging
from dataclasses import dataclass, field

import httpx

logger = logging.getLogger(__name__)

NO_SHARED_CACHE = "no_shared_cache"
MAX_RESULTS = 1000  # results that were never sent are forgotten, oldest first


@dataclass(eq=False)
class _Result:
    ack_url: str
    private: bool
    paths: set[str] = field(default_factory=set)


_by_path: dict[str, _Result] = {}


def _media_paths(data) -> set[str]:
    if isinstance(data, list):
        return set().union(*map(_media_paths, data))
    if not isinstance(data, dict):
        return set()
    own = {data[key] for key in ("path", "audio_path") if isinstance(data.get(key), str) and data[key]}
    return own.union(*(_media_paths(data.get(key)) for key in ("items", "children", "audio")))


def register(data: dict, ack_url: str) -> None:
    extra = data.get("extra") if isinstance(data.get("extra"), dict) else {}
    private = NO_SHARED_CACHE in (data.get("cache_scope"), extra.get("cache_scope"))
    result = _Result(ack_url, private, _media_paths(data))
    _by_path.update(dict.fromkeys(result.paths, result))
    while len({id(r) for r in _by_path.values()}) > MAX_RESULTS:
        oldest = next(iter(_by_path.values()))
        for path in oldest.paths:
            _by_path.pop(path, None)


def is_private(content) -> bool:
    """True if any file was fetched through an account and must not be cached for others."""
    return any((r := _by_path.get(str(item.path))) and r.private for item in content if item.path)


async def release(paths) -> None:
    done = []
    for path in map(str, paths):
        if result := _by_path.pop(path, None):
            result.paths.discard(path)
            if not result.paths:
                done.append(result)
    if not done:
        return
    async with httpx.AsyncClient(timeout=5) as client:
        for result in done:
            try:
                (await client.post(result.ack_url)).raise_for_status()
            except httpx.HTTPError as e:
                logger.warning("Engine did not take the acknowledgement, files will expire: %s", e)
