"""One-use, short-lived confirmation drafts for a single administrative chat."""
import secrets
import time

TTL = 600
CONFIRM_STATE = "AdminStates:waiting_for_action_confirm"


def parse_positive_id(raw: str) -> int | None:
    if not raw or len(raw) > 19 or not raw.isascii() or not raw.isdecimal():
        return None
    value = int(raw)
    return value if 0 < value <= 2**63 - 1 else None


def parse_action(data: str, prefix: str, allowed: set[str]) -> tuple[str, int] | None:
    parts = data.split(":")
    if len(parts) != 3 or parts[0] != prefix or parts[1] not in allowed:
        return None
    value = parse_positive_id(parts[2])
    return (parts[1], value) if value is not None else None


async def create_confirmation(state, action: str) -> str:
    token = secrets.token_hex(12)
    await state.clear()
    await state.update_data(admin_confirmation={"action": action, "token": token, "expires": time.time() + TTL})
    await state.set_state(CONFIRM_STATE)
    return token


async def consume_confirmation(state, action: str, token: str) -> bool:
    if await state.get_state() != CONFIRM_STATE:
        return False
    draft = (await state.get_data()).get("admin_confirmation")
    if not isinstance(draft, dict) or draft.get("action") != action or draft.get("token") != token:
        return False
    if time.time() >= draft.get("expires", 0):
        return False
    # AdminMiddleware serializes all admin updates within the process.
    await state.clear()
    return True
