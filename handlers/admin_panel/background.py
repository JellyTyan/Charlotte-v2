"""Track administrative tasks, retrieve failures and stop before closing DB/Redis."""
import asyncio
import logging

logger = logging.getLogger("handlers.admin")
_tasks: dict[str, asyncio.Task] = {}


def is_running(name: str) -> bool:
    task = _tasks.get(name)
    return task is not None and not task.done()


def start(name: str, factory) -> bool:
    if is_running(name):
        return False
    task = asyncio.create_task(factory(), name=f"admin:{name}")
    _tasks[name] = task

    def done(finished):
        if _tasks.get(name) is finished:
            _tasks.pop(name, None)
        if not finished.cancelled():
            error = finished.exception()
            if error is not None:
                logger.error("Admin task %s failed", name, exc_info=(type(error), error, error.__traceback__))

    task.add_done_callback(done)
    return True


async def stop() -> None:
    tasks = list(_tasks.values())
    for task in tasks:
        task.cancel()
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)
