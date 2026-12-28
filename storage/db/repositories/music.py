"""Music database operations."""
from sqlalchemy import select, func, or_, case, literal, literal_column
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import MediaCache
from models.media_cache import MediaCacheDTO
from utils.search_utils import escape_ilike
from .search import _query_forms, _word_starts


MUSIC_PLATFORMS = (
    "spotify",
    "applemusic",
    "apple_music",
    "deezer",
    "soundcloud",
    "ytmusic",
    "youtube",
)


# Порог word_similarity для нечёткого поиска музыки. «kai endzhel»→«Kai Angel» = 0.33,
# «teylor svift»→«Taylor Swift» = 0.38 (транслит кириллицы), «ken karson»→«Ken Carson» = 0.62.
MUSIC_FUZZY_THRESHOLD = 0.30  # strict_word_similarity; tuned on prod dump: 0.33 loses 3% of double typos, 0.27 adds 15% noise


# literal SQL (no bind params) so it matches the trigram index ix_mediacache_doc_trgm
# capped at 100 chars: some "titles" are whole YouTube descriptions (up to 5k chars) — slow and noisy to match
MUSIC_DOC = literal_column("left(trim(coalesce(data->>'author', '')) || ' ' || coalesce(data->>'title', ''), 100)")


async def search_cached_music(
    session: AsyncSession,
    query: str,
    limit: int = 15,
    platforms: tuple[str, ...] | None = MUSIC_PLATFORMS,
    fuzzy: bool = True,
) -> list[MediaCacheDTO]:
    """
    Поиск по кэшированной музыке (все музыкальные сервисы + YouTube audio).

    1. Каждое слово запроса — начало какого-то слова у артиста или в названии (в любом порядке).
       Сначала треки, где запрос — это артист целиком, потом начало артиста/названия, потом остальное.
    2. Если мало и fuzzy — нечёткий pg_trgm (strict_word_similarity, целые слова) по «артист + название»: опечатки («arctic monkys»)
       и артист кириллицей («кен карсон» → «Ken Carson»).
    Ошибочная раскладка и транслит учитываются в обоих шагах (query_variants).
    """
    stmt = (
        select(MediaCache)
        .where(
            MediaCache.media_type == "audio",
            MediaCache.telegram_file_id.isnot(None),
            func.lower(MediaCache.platform).notin_(("tiktok", "douyin")),
            ~MediaCache.cache_key.like("%:lossless%"),
            or_(
                MediaCache.telegram_document_file_id.is_(None),
                MediaCache.telegram_file_id != MediaCache.telegram_document_file_id,
            ),
        )
    )
    if platforms:
        lower_platforms = [p.lower() for p in platforms if p.lower() not in ("tiktok", "douyin")]
        stmt = stmt.where(func.lower(MediaCache.platform).in_(lower_platforms))

    if not query.strip():
        # Без запроса — последние добавленные треки
        stmt = stmt.order_by(MediaCache.created_at.desc()).limit(limit)
        result = await session.execute(stmt)
        rows = result.scalars().all()
        return [MediaCacheDTO.model_validate(row, from_attributes=True) for row in rows]

    variants = _query_forms(query)
    if not variants:
        return []
    author = func.trim(func.coalesce(MediaCache.data["author"].as_string(), ""))
    title = func.coalesce(MediaCache.data["title"].as_string(), "")

    def like(col, pattern: str):
        return col.ilike(pattern, escape="\\")

    # 1. Каждое слово — начало какого-то слова у артиста или в названии, хотя бы для одного варианта
    all_words = or_(*[_word_starts(MUSIC_DOC, v) for v in variants])
    escaped = [escape_ilike(v) for v in variants]
    relevance_rank = case(
        (or_(*[like(author, e) for e in escaped]), 0),
        (or_(*[or_(like(author, f"{e}%"), like(title, e)) for e in escaped]), 1),
        (or_(*[or_(like(title, f"{e}%"), like(author, f"%{e}%")) for e in escaped]), 2),
        (or_(*[like(title, f"%{e}%") for e in escaped]), 3),
        else_=4,
    )
    res = await session.execute(
        stmt.where(all_words).order_by(relevance_rank, MediaCache.created_at.desc()).limit(limit)
    )
    found_rows = list(res.scalars().all())

    # 2. Нечёткий поиск, если точных совпадений меньше лимита
    if fuzzy and len(found_rows) < limit:
        doc = MUSIC_DOC
        score = func.greatest(*[func.strict_word_similarity(v, doc) for v in variants])
        # Похожесть на артиста целиком поднимает его треки над случайным словом в названии
        author_score = func.greatest(*[func.similarity(v, author) for v in variants])
        # `v <<% doc` is strict_word_similarity >= threshold (whole words only), served by the trigram index
        await session.execute(
            select(func.set_config("pg_trgm.strict_word_similarity_threshold", str(MUSIC_FUZZY_THRESHOLD), True))
        )
        fuzzy_stmt = stmt.where(or_(*[literal(v).op("<<%")(doc) for v in variants]))
        if found_rows:
            fuzzy_stmt = fuzzy_stmt.where(~MediaCache.media_id.in_([r.media_id for r in found_rows]))
        res = await session.execute(
            fuzzy_stmt.order_by((score + author_score).desc(), MediaCache.created_at.desc()).limit(limit - len(found_rows))
        )
        found_rows += res.scalars().all()

    return [MediaCacheDTO.model_validate(row, from_attributes=True) for row in found_rows]
