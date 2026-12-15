"""Saves database operations."""
from sqlalchemy import select, update, func, or_, delete, case, text, literal, literal_column
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import UserSaves
from .search import _query_forms, _word_starts


async def save_user_media(
    session: AsyncSession,
    user_id: int,
    label: str,
    telegram_file_id: str,
    media_type: str,
    title: str | None = None,
    caption: str | None = None,
    is_public: bool = False,
    file_unique_id: str | None = None,
) -> UserSaves:
    """Сохранить медиа в медиатеку пользователя"""
    save = UserSaves(
        user_id=user_id,
        label=label.strip(),
        telegram_file_id=telegram_file_id,
        file_unique_id=file_unique_id,
        media_type=media_type,
        title=title,
        caption=caption,
        is_public=is_public,
        is_approved=False,
    )
    session.add(save)
    await session.commit()
    return save


async def get_save_by_id(session: AsyncSession, save_id: int) -> UserSaves | None:
    """Получить сохранёнку по ID"""
    stmt = select(UserSaves).where(UserSaves.id == save_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def toggle_save_public(session: AsyncSession, user_id: int, save_id: int) -> UserSaves | None:
    """Отправить в публичную библиотеку или вернуть в личную."""
    save = await get_save_by_id(session, save_id)
    if not save or save.user_id != user_id:
        return None

    save.is_public = not save.is_public
    save.is_approved = False
    await session.commit()
    return save


async def increment_save_uses(session: AsyncSession, save_id: int, user_id: int | None = None) -> bool:
    """Увеличить счётчик использований сохранёнки (только если использует другой пользователь)"""
    stmt = update(UserSaves).where(UserSaves.id == save_id)
    if user_id is not None:
        stmt = stmt.where(UserSaves.user_id != user_id)
    stmt = stmt.values(uses_count=UserSaves.uses_count + 1)
    result = await session.execute(stmt)
    await session.commit()
    return bool(result.rowcount and result.rowcount > 0)


# Порог strict_word_similarity для нечёткого поиска по целым словам.
# Опечатки: «снае»→«санае» = 0.375, «лижит»→«лижет» = 0.333. Шум: «снае»→«нае*ал» = 0.286.
FUZZY_WORD_THRESHOLD = 0.30


# literal SQL (no bind params) so it matches the trigram index ix_user_saves_doc_trgm
SAVES_DOC = literal_column("left(label || ' ' || coalesce(title, '') || ' ' || coalesce(caption, ''), 300)")


async def _search_saves(session: AsyncSession, base, query: str, order: list, limit: int) -> list[UserSaves]:
    """Общий поиск по сохранёнкам.

    1. Полнотекст (search_vector, стемминг) ИЛИ слова запроса — начала слов в названии/подписи
       («кот» → «котики»).
    2. Если в названии нашлось меньше лимита — нечёткий pg_trgm по отдельным словам label (опечатки):
       «снае» находит и «Санае», и «Санае Лижет рейму».
    Порядок: совпадение в названии (его дал человек) → нечёткое в названии → слово в чужой подписи.
    Ошибочная раскладка (ghbdtn → привет) и транслит (санае ⇄ sanae) учитываются в обоих шагах.
    """
    if not query.strip():
        result = await session.execute(base.order_by(*order).limit(limit))
        return list(result.scalars().all())
    forms = _query_forms(query)
    if not forms:
        return []

    # websearch_to_tsquery понимает «or» и никогда не падает на пользовательском вводе
    ts_query = func.websearch_to_tsquery(text("'russian'::regconfig"), " or ".join(forms))
    in_label = case((or_(*[_word_starts(UserSaves.label, f) for f in forms]), True), else_=False)
    matched = or_(UserSaves.search_vector.op("@@")(ts_query), *[_word_starts(SAVES_DOC, f) for f in forms])
    result = await session.execute(
        base.add_columns(in_label).where(matched).order_by(in_label.desc(), *order).limit(limit)
    )
    found = result.all()
    rows = [r for r, hit in found if hit]
    in_caption = [r for r, hit in found if not hit]
    if len(rows) >= limit:
        return rows

    # `q <<% label` — есть ли в label целое слово, похожее на q (strict_word_similarity), идёт через GIN-индекс.
    # Обычный `%` сравнивает с названием целиком: лишние слова в «Санае Лижет рейму» топили сходство.
    # Нестрогий `<%` засчитывает кусок слова и тянет шум («снае» → «Нае*ал»).
    # Дефолтный порог 0.5 слишком строг для коротких слов: одна опечатка в «санае» даёт 0.375.
    await session.execute(select(func.set_config("pg_trgm.strict_word_similarity_threshold", str(FUZZY_WORD_THRESHOLD), True)))
    fuzzy = base.where(or_(*[literal(f).op("<<%")(UserSaves.label) for f in forms]))
    if rows:
        fuzzy = fuzzy.where(UserSaves.id.notin_([r.id for r in rows]))
    score = func.greatest(*[func.strict_word_similarity(f, UserSaves.label) for f in forms])
    result = await session.execute(fuzzy.order_by(score.desc(), *order).limit(limit - len(rows)))
    # name hits, then typo'd name hits, then a stray word in someone's caption
    rows += result.scalars().all()
    seen = {r.id for r in rows}
    return (rows + [r for r in in_caption if r.id not in seen])[:limit]


async def search_user_saves(
    session: AsyncSession,
    user_id: int,
    query: str = "",
    limit: int = 20,
    media_types: tuple[str, ...] | None = None,
) -> list[UserSaves]:
    """Поиск по сохранёнкам пользователя (или последние, если query пустой)."""
    base = select(UserSaves).where(UserSaves.user_id == user_id)
    if media_types:
        base = base.where(UserSaves.media_type.in_(media_types))
    return await _search_saves(session, base, query, [UserSaves.created_at.desc()], limit)


async def search_public_saves(
    session: AsyncSession,
    query: str = "",
    exclude_user_id: int | None = None,
    limit: int = 20,
    media_types: tuple[str, ...] | None = None,
) -> list[UserSaves]:
    """Поиск по публичной библиотеке: сначала популярные, затем свежие."""
    base = select(UserSaves).where(
        UserSaves.is_public.is_(True),
        UserSaves.is_approved.is_(True),
    )
    if exclude_user_id:
        base = base.where(UserSaves.user_id != exclude_user_id)
    if media_types:
        base = base.where(UserSaves.media_type.in_(media_types))
    return await _search_saves(session, base, query, [UserSaves.uses_count.desc(), UserSaves.created_at.desc()], limit)


async def get_user_saves(
    session: AsyncSession,
    user_id: int,
    offset: int = 0,
    limit: int = 10,
    media_types: tuple[str, ...] | None = None,
) -> list[UserSaves]:
    """Получить список сохранёнок пользователя с опциональной фильтрацией по типам медиа"""
    stmt = select(UserSaves).where(UserSaves.user_id == user_id)
    if media_types:
        stmt = stmt.where(UserSaves.media_type.in_(media_types))
    stmt = stmt.order_by(UserSaves.created_at.desc()).offset(offset).limit(limit)
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def delete_user_save(session: AsyncSession, user_id: int, save_id: int) -> bool:
    """Удалить сохранёнку по ID"""
    stmt = delete(UserSaves).where(
        UserSaves.id == save_id,
        UserSaves.user_id == user_id,
    )
    result = await session.execute(stmt)
    return bool(result.rowcount and result.rowcount > 0)


async def get_user_saves_count(
    session: AsyncSession,
    user_id: int,
    media_types: tuple[str, ...] | None = None,
) -> int:
    """Количество сохранёнок пользователя с опциональной фильтрацией по типам медиа."""
    stmt = select(func.count()).select_from(UserSaves).where(UserSaves.user_id == user_id)
    if media_types:
        stmt = stmt.where(UserSaves.media_type.in_(media_types))
    result = await session.execute(stmt)
    return result.scalar() or 0


def _same_media(telegram_file_id: str, file_unique_id: str | None):
    """Тот же файл: по file_unique_id, а для старых записей без него — по file_id."""
    cond = UserSaves.telegram_file_id == telegram_file_id
    return or_(cond, UserSaves.file_unique_id == file_unique_id) if file_unique_id else cond


async def get_save_by_file_id(
    session: AsyncSession, user_id: int, telegram_file_id: str, file_unique_id: str | None = None
) -> UserSaves | None:
    """Найти личную сохранёнку пользователя с тем же файлом (дубль медиа)."""
    stmt = select(UserSaves).where(
        UserSaves.user_id == user_id,
        _same_media(telegram_file_id, file_unique_id),
    ).limit(1)
    return (await session.execute(stmt)).scalar_one_or_none()


async def get_public_save_by_file_id(
    session: AsyncSession,
    telegram_file_id: str,
    file_unique_id: str | None = None,
    exclude_save_id: int | None = None,
) -> UserSaves | None:
    """Найти публичный мем (одобренный или на модерации) с тем же файлом."""
    stmt = select(UserSaves).where(
        _same_media(telegram_file_id, file_unique_id),
        UserSaves.is_public.is_(True),
    )
    if exclude_save_id is not None:
        stmt = stmt.where(UserSaves.id != exclude_save_id)
    return (await session.execute(stmt.limit(1))).scalar_one_or_none()


async def rename_user_save(
    session: AsyncSession,
    save_id: int,
    user_id: int,
    new_label: str,
) -> UserSaves | None:
    """Переименовать сохранёнку.

    Если сохранёнка была одобрена публично (is_public=True, is_approved=True),
    переименование автоматически сбрасывает is_approved в False — требуется
    повторная модерация.
    """
    save = await get_save_by_id(session, save_id)
    if not save or save.user_id != user_id:
        return None
    new_label = new_label.strip()
    if new_label != save.label and save.is_public and save.is_approved:
        save.is_approved = False  # публичный мем требует повторной модерации
    save.label = new_label
    await session.commit()
    return save


async def get_pending_public_save(session: AsyncSession) -> UserSaves | None:
    stmt = (
        select(UserSaves)
        .where(UserSaves.is_public.is_(True), UserSaves.is_approved.is_(False))
        .order_by(UserSaves.created_at.asc())
        .limit(1)
    )
    return (await session.execute(stmt)).scalar_one_or_none()


async def moderate_public_save(session: AsyncSession, save_id: int, approve: bool, *, commit: bool = True) -> UserSaves | None:
    # Compare and update in one statement: a withdrawn/approved submission
    # must not be changed by an outdated administrative callback.
    values = {"is_approved": True} if approve else {"is_public": False}
    stmt = (update(UserSaves)
            .where(UserSaves.id == save_id, UserSaves.is_public.is_(True), UserSaves.is_approved.is_(False))
            .values(**values).returning(UserSaves))
    result = await session.execute(stmt)
    save = result.scalar_one_or_none()
    if commit:
        await session.commit()
    return save
