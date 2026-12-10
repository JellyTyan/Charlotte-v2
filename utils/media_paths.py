"""The only filesystem subtree shared between Charlotte and download cores."""
from pathlib import Path
import os
import stat

from models.errors import BotError, ErrorCode


def checked_media_path(value: str | Path, root: Path | None = None) -> Path:
    """Reject traversal, symlink components, and existing non-regular files.

    Missing files are allowed here (the caller handles a missing download/cover).
    The check is not an OS sandbox and does not protect against a core that can
    concurrently replace paths after validation.
    """
    root = (root if root is not None else Path('storage/temp')).absolute().resolve()
    supplied = Path(value)
    path = Path(os.path.abspath(supplied))
    try:
        # Reject explicit traversal even if the normalized destination is inside.
        if '..' in supplied.parts:
            raise ValueError('parent traversal')
        relative = path.relative_to(root)
        if not relative.parts:
            raise ValueError('root directory')
        current = root
        for index, part in enumerate(relative.parts):
            current /= part
            try:
                mode = current.lstat().st_mode
            except FileNotFoundError:
                continue
            if stat.S_ISLNK(mode):
                raise ValueError('symlink')
            if index < len(relative.parts) - 1 and not stat.S_ISDIR(mode):
                raise ValueError('non-directory parent')
            if index == len(relative.parts) - 1 and not stat.S_ISREG(mode):
                raise ValueError('non-regular file')
        if not path.resolve().is_relative_to(root):
            raise ValueError('path outside root')
        return path
    except (ValueError, OSError, RuntimeError) as exc:
        raise BotError(code=ErrorCode.INTERNAL_ERROR, message='Core returned an unsafe media path', is_logged=True, critical=True) from exc


def validate_media_items(items) -> None:
    for item in items:
        for attr in ('path', 'optimized_path', 'cover', 'full_cover'):
            value = getattr(item, attr, None)
            if value:
                setattr(item, attr, checked_media_path(value))
