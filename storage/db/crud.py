"""Compatibility exports for existing CRUD imports. New code may import domain modules directly."""

from .repositories.users import (
    get_user as get_user,
    create_user as create_user,
    mark_user_blocked as mark_user_blocked,
    touch_user as touch_user,
)
from .repositories.chats import (
    get_chat as get_chat,
    create_chat as create_chat,
    BOT_STATUS_TTL as BOT_STATUS_TTL,
    bot_member_can_post as bot_member_can_post,
    ensure_chat as ensure_chat,
    remember_bot_status as remember_bot_status,
    mark_chat_gone as mark_chat_gone,
    migrate_chat as migrate_chat,
)
from .repositories.settings import (
    get_user_settings as get_user_settings,
    merge_settings as merge_settings,
    update_user_settings as update_user_settings,
    get_chat_settings as get_chat_settings,
    update_chat_settings as update_chat_settings,
    get_global_settings as get_global_settings,
    update_global_settings as update_global_settings,
    toggle_global_blocked_service as toggle_global_blocked_service,
)
from .repositories.premium import (
    update_user_premium as update_user_premium,
    grant_sponsorship as grant_sponsorship,
    add_donation_stars as add_donation_stars,
    refund_donation_stars as refund_donation_stars,
    sync_historical_donations as sync_historical_donations,
    get_active_timed_sponsors as get_active_timed_sponsors,
    check_if_user_premium as check_if_user_premium,
    toggle_lifetime_premium as toggle_lifetime_premium,
)
from .repositories.payments import (
    create_payment_log as create_payment_log,
    update_payment_status as update_payment_status,
    get_pending_video_payments as get_pending_video_payments,
    get_last_payment as get_last_payment,
    get_payment_by_charge_id as get_payment_by_charge_id,
)
from .repositories.moderation import (
    _set_user_banned as _set_user_banned,
    ban_user as ban_user,
    unban_user as unban_user,
    list_of_banned_users as list_of_banned_users,
    ban_user_from_public_saves as ban_user_from_public_saves,
    unban_user_from_public_saves as unban_user_from_public_saves,
    is_user_public_saves_banned as is_user_public_saves_banned,
    list_public_saves_banned_users as list_public_saves_banned_users,
)
from .repositories.membership import (
    BLOCKED_PURGE_DAYS as BLOCKED_PURGE_DAYS,
    _protected_user as _protected_user,
    purge_departed as purge_departed,
    get_list_user_ids as get_list_user_ids,
    get_news_subscribers_ids as get_news_subscribers_ids,
    get_all_chat_ids as get_all_chat_ids,
)
from .repositories.statistics import (
    create_usage_log as create_usage_log,
    get_user_counts as get_user_counts,
    get_top_services as get_top_services,
    get_request_stats as get_request_stats,
    get_premium_events_by_user as get_premium_events_by_user,
    get_premium_and_donation_stats as get_premium_and_donation_stats,
    get_db_overview_stats as get_db_overview_stats,
    get_cache_counts_by_service as get_cache_counts_by_service,
)
from .repositories.media import (
    get_media_cache as get_media_cache,
    get_media_cache_entry_by_file_id as get_media_cache_entry_by_file_id,
    upsert_media_cache as upsert_media_cache,
    delete_media_cache as delete_media_cache,
    replace_file_id as replace_file_id,
    clear_all_media_cache as clear_all_media_cache,
)
from .repositories.saves import (
    save_user_media as save_user_media,
    get_save_by_id as get_save_by_id,
    toggle_save_public as toggle_save_public,
    increment_save_uses as increment_save_uses,
    FUZZY_WORD_THRESHOLD as FUZZY_WORD_THRESHOLD,
    SAVES_DOC as SAVES_DOC,
    _search_saves as _search_saves,
    search_user_saves as search_user_saves,
    search_public_saves as search_public_saves,
    get_user_saves as get_user_saves,
    delete_user_save as delete_user_save,
    get_user_saves_count as get_user_saves_count,
    _same_media as _same_media,
    get_save_by_file_id as get_save_by_file_id,
    get_public_save_by_file_id as get_public_save_by_file_id,
    rename_user_save as rename_user_save,
    get_pending_public_save as get_pending_public_save,
    moderate_public_save as moderate_public_save,
)
from .repositories.music import (
    MUSIC_PLATFORMS as MUSIC_PLATFORMS,
    MUSIC_FUZZY_THRESHOLD as MUSIC_FUZZY_THRESHOLD,
    MUSIC_DOC as MUSIC_DOC,
    search_cached_music as search_cached_music,
)
from .repositories.search import (
    _query_forms as _query_forms,
    _word_starts as _word_starts,
)
