# ╔══════════════════════════════════════════════╗
# ║         BotifyX_Pro_Botz — LinkVault Bot     ║
# ║   Telegram: https://t.me/BotifyX_Pro_Botz    ║
# ╚══════════════════════════════════════════════╝

import base64
from pyrogram.filters import Filter
from config import ADMINS, OWNER_ID
from database.db import is_admin


# ── Custom filters ─────────────────────────────────────────────────────────────

class IsAdmin(Filter):
    """True if the sender is a bot admin (stored in DB)."""
    async def __call__(self, client, message):
        return bool(message.from_user and (message.from_user.id in ADMINS or await is_admin(message.from_user.id)))


class IsOwnerOrAdmin(Filter):
    """True if the sender is the owner or a DB admin."""
    async def __call__(self, client, message):
        if not message.from_user:
            return False
        uid = message.from_user.id
        return uid == OWNER_ID or uid in ADMINS or await is_admin(uid)


is_admin_filter   = IsAdmin()
is_owner_or_admin = IsOwnerOrAdmin()


# ── Encoding helpers ───────────────────────────────────────────────────────────

async def encode(string: str) -> str:
    """URL-safe base64 encode (no padding)."""
    return base64.urlsafe_b64encode(string.encode("ascii")).decode("ascii").strip("=")


async def decode(base64_string: str) -> str:
    """URL-safe base64 decode (no-padding tolerant)."""
    base64_string = base64_string.strip("=")
    padded = base64_string + "=" * (-len(base64_string) % 4)
    return base64.urlsafe_b64decode(padded.encode("ascii")).decode("ascii")


# ── Uptime helper ──────────────────────────────────────────────────────────────

def get_readable_time(seconds: int) -> str:
    """Convert a duration in seconds to a human-readable string."""
    seconds = max(0, int(seconds))
    days, remainder = divmod(seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, secs = divmod(remainder, 60)
    parts = []
    if days:
        parts.append(f"{days}d")
    if hours or days:
        parts.append(f"{hours}h")
    if minutes or hours or days:
        parts.append(f"{minutes}m")
    parts.append(f"{secs}s")
    return " ".join(parts)