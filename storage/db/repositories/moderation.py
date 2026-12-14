"""Moderation database operations."""
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert
from ..models import Users, PublicSavesBan
from storage.cache.redis_client import cache_delete


async def _set_user_banned(session: AsyncSession, user_id: int, banned: bool) -> None:
    await session.execute(
        insert(Users).values(user_id=user_id, is_banned=banned)
        .on_conflict_do_update(index_elements=[Users.user_id], set_={"is_banned": banned})
    )
    await cache_delete(f"user:{user_id}")


async def ban_user(session: AsyncSession, user_id: int) -> None:
    await _set_user_banned(session, user_id, True)


async def unban_user(session: AsyncSession, user_id: int) -> None:
    await _set_user_banned(session, user_id, False)


async def list_of_banned_users(session: AsyncSession) -> list[Users]:
    stmt = select(Users).where(Users.is_banned == True)
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def ban_user_from_public_saves(session: AsyncSession, user_id: int) -> bool:
    await session.execute(insert(PublicSavesBan).values(user_id=user_id)
                          .on_conflict_do_nothing(index_elements=[PublicSavesBan.user_id]))
    await session.commit()
    return True


async def unban_user_from_public_saves(session: AsyncSession, user_id: int) -> bool:
    """Разблокировать пользователю возможность предлагать мемы."""
    stmt = delete(PublicSavesBan).where(PublicSavesBan.user_id == user_id)
    res = await session.execute(stmt)
    await session.commit()
    await cache_delete(f"public_saves_banned:{user_id}")
    return bool(res.rowcount and res.rowcount > 0)


async def is_user_public_saves_banned(session: AsyncSession, user_id: int) -> bool:
    """Проверить, заблокирован ли пользователь от публикации мемов."""
    stmt = select(PublicSavesBan).where(PublicSavesBan.user_id == user_id)
    res = (await session.execute(stmt)).scalar_one_or_none()
    is_banned = res is not None
    return is_banned


async def list_public_saves_banned_users(session: AsyncSession) -> list[int]:
    """Получить список ID всех заблокированных от предложки пользователей."""
    stmt = select(PublicSavesBan.user_id).order_by(PublicSavesBan.created_at.desc())
    res = await session.execute(stmt)
    return list(res.scalars().all())
