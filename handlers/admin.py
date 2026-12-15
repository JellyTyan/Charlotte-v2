"""Compatibility entry point for the administrative router."""
from .admin_panel.shared import admin_router, panel_kb, statistic_kb
from .admin_panel.shared import (
    AdminStates as AdminStates,
    show as show,
    notify_premium_granted as notify_premium_granted,
)
from .admin_panel.navigation import (
    admin_panel as admin_panel,
    settings_back as settings_back,
    admin_noop_handler as admin_noop_handler,
)
from .admin_panel.moderation import (
    show_pending_save as show_pending_save,
    moderate_saves as moderate_saves,
    moderate_saves_from_panel as moderate_saves_from_panel,
    moderate_save_callback as moderate_save_callback,
    admin_panel_saves_bans as admin_panel_saves_bans,
    saves_ban_list as saves_ban_list,
    handle_saves_ban_callback as handle_saves_ban_callback,
    process_saves_ban as process_saves_ban,
    handle_saves_unban_callback as handle_saves_unban_callback,
    process_saves_unban as process_saves_unban,
)
from .admin_panel.statistics import (
    admin_panel_stats as admin_panel_stats,
    admin_membership_check as admin_membership_check,
    admin_panel_top_services as admin_panel_top_services,
    admin_panel_prem_stats as admin_panel_prem_stats,
    admin_panel_service_usage as admin_panel_service_usage,
    admin_panel_clean_stats as admin_panel_clean_stats,
    admin_clean_stats_confirm as admin_clean_stats_confirm,
)
from .admin_panel.premium import (
    admin_panel_premium as admin_panel_premium,
    admin_toggle_premium as admin_toggle_premium,
    handle_toggle_lifetime_premium_callback as handle_toggle_lifetime_premium_callback,
    process_user_id as process_user_id,
    handle_grant_month_premium_callback as handle_grant_month_premium_callback,
    process_grant_month_premium as process_grant_month_premium,
    compensation_menu as compensation_menu,
    compensation_select as compensation_select,
    compensation_note as compensation_note,
    compensation_confirm as compensation_confirm,
    compensation_history as compensation_history,
)
from .admin_panel.users import (
    render_user_card as render_user_card,
    handle_user_info_callback as handle_user_info_callback,
    process_user_info as process_user_info,
    user_card_action as user_card_action,
)
from .admin_panel.bans import (
    admin_panel_banlist as admin_panel_banlist,
    ban_panel_list as ban_panel_list,
    handle_ban_user_callback as handle_ban_user_callback,
    handle_pardon_user_callback as handle_pardon_user_callback,
    process_ban as process_ban,
    process_pardon as process_pardon,
)
from .admin_panel.broadcast import (
    admin_panel_news as admin_panel_news,
    proccess_spam_news as proccess_spam_news,
    process_spam_news_to_chats as process_spam_news_to_chats,
    send_message_safe as send_message_safe,
    decline_spam_news as decline_spam_news,
)
from .admin_panel.maintenance import (
    admin_panel_get_logs as admin_panel_get_logs,
    admin_panel_bot_settings as admin_panel_bot_settings,
    render_blocked_services as render_blocked_services,
    blocked_services_menu as blocked_services_menu,
    toggle_service as toggle_service,
    admin_panel_clear_db_cache_handler as admin_panel_clear_db_cache_handler,
    admin_purge_cache_handler as admin_purge_cache_handler,
)

__all__ = ["admin_router", "panel_kb", "statistic_kb", 'AdminStates', 'show', 'notify_premium_granted', 'admin_panel', 'settings_back', 'admin_noop_handler', 'admin_panel_stats', 'admin_membership_check', 'admin_panel_top_services', 'admin_panel_prem_stats', 'admin_panel_service_usage', 'admin_panel_clean_stats', 'admin_clean_stats_confirm', 'admin_panel_premium', 'admin_toggle_premium', 'handle_toggle_lifetime_premium_callback', 'process_user_id', 'handle_grant_month_premium_callback', 'process_grant_month_premium', 'compensation_menu', 'compensation_select', 'compensation_note', 'compensation_confirm', 'compensation_history', 'render_user_card', 'handle_user_info_callback', 'process_user_info', 'user_card_action', 'show_pending_save', 'moderate_saves', 'moderate_saves_from_panel', 'moderate_save_callback', 'admin_panel_saves_bans', 'saves_ban_list', 'handle_saves_ban_callback', 'process_saves_ban', 'handle_saves_unban_callback', 'process_saves_unban', 'admin_panel_news', 'proccess_spam_news', 'process_spam_news_to_chats', 'send_message_safe', 'decline_spam_news', 'admin_panel_get_logs', 'admin_panel_bot_settings', 'render_blocked_services', 'blocked_services_menu', 'toggle_service', 'admin_panel_clear_db_cache_handler', 'admin_purge_cache_handler', 'admin_panel_banlist', 'ban_panel_list', 'handle_ban_user_callback', 'handle_pardon_user_callback', 'process_ban', 'process_pardon']
