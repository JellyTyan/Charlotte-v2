"""Media database operations."""
import logging
from sqlalchemy import select, or_, delete, update, cast, func, String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import JSONB, insert
from ..models import MediaCache
from models.media_cache import MediaCacheDTO

logger = logging.getLogger(__package__.rsplit(".", 1)[0] + ".crud")


async def get_media_cache(session: AsyncSession, cache_key: str) -> MediaCacheDTO | None:
    """Ищет медиа в кэше по уникальному ключу (например, 'yt:123')"""

    stmt = select(MediaCache).where(MediaCache.cache_key == cache_key)
    result = await session.execute(stmt)
    db_obj = result.scalar_one_or_none()

    if not db_obj:
        return None

    return MediaCacheDTO.model_validate(db_obj, from_attributes=True)


async def get_media_cache_entry_by_file_id(
    session: AsyncSession, file_id: str
) -> tuple[int, MediaCacheDTO] | None:
    """Finds media cache entry and its media_id by telegram file_id."""
    stmt = select(MediaCache).where(
        or_(
            MediaCache.telegram_file_id == file_id,
            MediaCache.telegram_document_file_id == file_id,
        )
    )
    result = await session.execute(stmt)
    db_obj = result.scalar_one_or_none()
    if db_obj:
        return db_obj.media_id, MediaCacheDTO.model_validate(db_obj, from_attributes=True)

    try:
        stmt_json = select(MediaCache).where(
            cast(MediaCache.data, String).contains(file_id)
        ).limit(1)
        res_json = await session.execute(stmt_json)
        db_obj = res_json.scalar_one_or_none()
        if db_obj:
            return db_obj.media_id, MediaCacheDTO.model_validate(db_obj, from_attributes=True)
    except Exception:
        logger.debug("best-effort call failed", exc_info=True)

    return None


async def upsert_media_cache(session: AsyncSession, dto: MediaCacheDTO) -> MediaCacheDTO:
    """Создает новую запись или обновляет существующую за 1 SQL-запрос"""

    values_to_insert = dto.model_dump(exclude_none=True)

    stmt = insert(MediaCache).values(**values_to_insert)

    do_update_stmt = stmt.on_conflict_do_update(
        index_elements=['cache_key'],
        set_=stmt.excluded
    ).returning(MediaCache)

    result = await session.execute(do_update_stmt)
    await session.commit()

    updated_obj = result.scalar_one()
    return MediaCacheDTO.model_validate(updated_obj, from_attributes=True)


async def replace_file_id(session: AsyncSession, cache_key: str, old: str, new: str) -> None:
    """Swap one Telegram file_id wherever the row mentions it, gallery items included."""
    await session.execute(update(MediaCache).where(MediaCache.cache_key == cache_key).values(
        telegram_file_id=func.replace(MediaCache.telegram_file_id, old, new),
        telegram_document_file_id=func.replace(MediaCache.telegram_document_file_id, old, new),
        data=cast(func.replace(cast(MediaCache.data, String), f'"{old}"', f'"{new}"'), JSONB),
    ))
    await session.commit()


async def delete_media_cache(session: AsyncSession, cache_key: str) -> bool:
    """Удаляет запись из кэша (например, если файл удалили с серверов Telegram)"""

    stmt = delete(MediaCache).where(MediaCache.cache_key == cache_key).returning(MediaCache.media_id)
    result = await session.execute(stmt)
    await session.commit()

    deleted_id = result.scalar_one_or_none()
    return deleted_id is not None


async def clear_all_media_cache(session: AsyncSession) -> int:
    """Удаляет все записи из кэша. Возвращает количество удаленных записей."""
    stmt = delete(MediaCache)
    result = await session.execute(stmt)
    await session.commit()
    return result.rowcount
