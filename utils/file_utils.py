import logging
import aiofiles.os as aios
from utils.engine_files import release
from utils.media_paths import checked_media_path

logger = logging.getLogger(__name__)


async def delete_files(files=None):
    """
    Asynchronously deletes multiple files.

    :param files: List of filenames to delete. Defaults to None.
    :return: List of successfully deleted files.
    """
    if files is None:
        files = []

    deleted_files = []

    for filename in files:
        try:
            safe_path = checked_media_path(filename)
            if await aios.path.exists(safe_path):
                await aios.remove(safe_path)
                deleted_files.append(filename)
                logger.info(f"Deleted file: {filename}")
            else:
                logger.warning(f"File not found: {filename}")
        except Exception as e:
            logger.error(f"Error deleting file {filename}: {e}")

    await release(files)
    return deleted_files
