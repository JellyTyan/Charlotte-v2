"""Compatibility exports for the original statistics module."""

from .repositories.statistics import (
    log_event as log_event,
    get_user_stats as get_user_stats,
    get_service_stats as get_service_stats,
)
