# ╔══════════════════════════════════════════════╗
# ║         BotifyX_Pro_Botz — LinkShare Bot     ║
# ║   Telegram: https://t.me/BotifyX_Pro_Botz    ║
# ╚══════════════════════════════════════════════╝

import os
import re
import logging
from logging.handlers import RotatingFileHandler
from os import environ

from dotenv import load_dotenv

# Load local .env before reading configuration. Hosted environments are unchanged.
load_dotenv()

# ── Required ──────────────────────────────────────────────────────────────────
TG_BOT_TOKEN = os.environ.get("TG_BOT_TOKEN", "").strip()
API_HASH = os.environ.get("API_HASH", "").strip()


def _env_int(name: str, default: int | None = None) -> int | None:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer; received {raw!r}") from exc


APP_ID = _env_int("APP_ID")
if APP_ID is None:
    raise RuntimeError("Missing required environment variable APP_ID. Set it in .env or your host settings.")
if not TG_BOT_TOKEN:
    raise RuntimeError("Missing required environment variable TG_BOT_TOKEN.")
if not API_HASH:
    raise RuntimeError("Missing required environment variable API_HASH.")

# ── Ownership ─────────────────────────────────────────────────────────────────
OWNER_ID = _env_int("OWNER_ID")
if OWNER_ID is None or OWNER_ID <= 0:
    raise RuntimeError("Missing or invalid OWNER_ID. Set it to your Telegram numeric user ID.")
PORT = _env_int("PORT", 8080)
if PORT is None or not 1 <= PORT <= 65535:
    raise ValueError("PORT must be between 1 and 65535.")

# ── Database ──────────────────────────────────────────────────────────────────
DB_URI = os.environ.get("DB_URI", "").strip()
DB_NAME = os.environ.get("DB_NAME", "botifyx-linkshare").strip()
if not DB_URI:
    raise RuntimeError("Missing required environment variable DB_URI (MongoDB connection string).")

# ── Database channel (where /genlink stores links) ────────────────────────────
DATABASE_CHANNEL = _env_int("DATABASE_CHANNEL")  # Optional; required only for /genlink

# ── Auto-approve ──────────────────────────────────────────────────────────────
id_pattern = re.compile(r"^-?\d+$")
CHAT_ID = [
    int(cid) if id_pattern.search(cid) else cid
    for cid in environ.get("CHAT_ID", "").split()
    if cid
]
APPROVED = environ.get("APPROVED_WELCOME", "on").strip().lower()
TEXT             = environ.get(
    "APPROVED_WELCOME_TEXT",
    "<b>{mention},\n\nʏᴏᴜʀ ʀᴇǫᴜᴇsᴛ ᴛᴏ ᴊᴏɪɴ {title} ɪs ᴀᴘᴘʀᴏᴠᴇᴅ.\n\n"
    "‣ ᴘᴏᴡᴇʀᴇᴅ ʙʏ @BotifyX_Pro_Botz</b>",
)

# ── Force-Subscribe ───────────────────────────────────────────────────────────
# FSUB_CHANNELS  : space-separated channel IDs that users MUST join before use
FSUB_CHANNELS    = [
    int(cid) for cid in environ.get("FSUB_CHANNELS", "").split() if cid
]
FSUB_LINK_EXPIRY = int(os.environ.get("FSUB_LINK_EXPIRY", "0"))   # seconds; 0 = no expiry
if FSUB_LINK_EXPIRY < 0:
    raise ValueError("FSUB_LINK_EXPIRY cannot be negative.")
if APPROVED not in ("on", "off"):
    raise ValueError("APPROVED_WELCOME must be 'on' or 'off'.")

FORCE_PIC = os.environ.get(
    "FORCE_PIC",
    "https://i.pinimg.com/736x/3d/45/cb/3d45cbb976ed3fb5dc7265afd9dfbf82.jpg",
)
FORCE_MSG = os.environ.get(
    "FORCE_MSG",
    "<b>Hᴇʏ!!! {mention} Sᴇɴᴘᴀɪ,\n"
    "ʏᴏᴜ ᴍᴜsᴛ ᴊᴏɪɴ ᴛʜᴇ ғᴏʟʟᴏᴡɪɴɢ ᴄʜᴀɴɴᴇʟ(s) ᴛᴏ ᴜsᴇ ᴛʜɪs ʙᴏᴛ.\n\n"
    "ᴀғᴛᴇʀ ᴊᴏɪɴɪɴɢ, ᴄʟɪᴄᴋ <b>♻️ Tʀʏ Aɢᴀɪɴ</b></b>",
)

# ── Bot images ────────────────────────────────────────────────────────────────
START_PIC = os.environ.get(
    "START_PIC",
    "https://i.pinimg.com/736x/ba/ec/36/baec367a261437e9eb620d1da2247ee4.jpg",
)
START_IMG = START_PIC  # alias

# ── Start & help messages ──────────────────────────────────────────────────────
START_MSG = os.environ.get(
    "START_MESSAGE",
    "<b>ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ <a href='https://t.me/BotifyX_Pro_Botz'>LinkShare Bot</a>.\n"
    "sʜᴀʀᴇ ᴄʜᴀɴɴᴇʟ ʟɪɴᴋs sᴇᴄᴜʀᴇʟʏ ᴡɪᴛʜ ᴛᴇᴍᴘᴏʀᴀʀʏ ɪɴᴠɪᴛᴇs\n"
    "ᴀɴᴅ ᴋᴇᴇᴘ ʏᴏᴜʀ ᴄʜᴀɴɴᴇʟs sᴀғᴇ ғʀᴏᴍ ᴄᴏᴘʏʀɪɢʜᴛ ɪssᴜᴇs.\n\n"
    "<blockquote>‣ ᴍᴀɪɴᴛᴀɪɴᴇᴅ ʙʏ : <a href='https://t.me/BotifyX_Pro_Botz'>Bᴏᴛɪғʏx ʙᴏᴛs</a></blockquote></b>",
)

HELP = os.environ.get(
    "HELP_MESSAGE",
    "<b><blockquote expandable>"
    "» Uᴘᴅᴀᴛᴇs: <a href='https://t.me/BotifyX_Pro_Botz'>Bᴏᴛɪғʏx ʙᴏᴛs</a>\n"
    "» sᴜᴘᴘᴏʀᴛ: <a href='https://t.me/+ij3pcPOXv2U4MDll'>Bᴏᴛɪғʏx-Bᴏᴛ Sᴜᴘᴘᴏʀᴛ</a>\n"
    "» ᴅᴇᴠ: <a href='https://t.me/ITsANIMEN'>彡 ΔNI_OTΔKU 彡</a>"
    "</blockquote></b>",
)

ABOUT = os.environ.get(
    "ABOUT_MESSAGE",
    "<b><blockquote expandable>"
    "LɪɴᴋSʜᴀʀᴇ Bᴏᴛ sᴇᴄᴜʀᴇʟʏ sʜᴀʀᴇs Tᴇʟᴇɢʀᴀᴍ ᴄʜᴀɴɴᴇʟ ʟɪɴᴋs ᴜsɪɴɢ ᴛᴇᴍᴘᴏʀᴀʀʏ ɪɴᴠɪᴛᴇ ʟɪɴᴋs,"
    "ᴘʀᴏᴛᴇᴄᴛɪɴɢ ʏᴏᴜʀ ᴄʜᴀɴɴᴇʟs ғʀᴏᴍ ᴄᴏᴘʏʀɪɢʜᴛ ɪssᴜᴇs ᴀɴᴅ ʟɪɴᴋ ᴛʜᴇғᴛ.\n\n"
    "‣ Mᴀɪɴᴛᴀɪɴᴇᴅ ʙʏ : <a href='https://t.me/BotifyX_Pro_Botz'>Bᴏᴛɪғʏx ʙᴏᴛs</a>"
    "</blockquote></b>",
)

ABOUT_TXT = (
    "<b>›› ᴄᴏᴍᴍᴜɴɪᴛʏ: <a href='https://t.me/BotifyX_Pro_Botz'>Bᴏᴛɪғʏx ʙᴏᴛs</a>\n"
    "<blockquote expandable>"
    "›› ᴜᴘᴅᴀᴛᴇs: <a href='https://t.me/BotifyX_Pro_Botz'>Cʟɪᴄᴋ ʜᴇʀᴇ</a>\n"
    "›› sᴜᴘᴘᴏʀᴛ: <a href='https://t.me/+ij3pcPOXv2U4MDll'>Bᴏᴛɪғʏx-Bᴏᴛ Sᴜᴘᴘᴏʀᴛ</a>\n"
    "›› ʟᴀɴɢᴜᴀɢᴇ: <a href='https://docs.python.org/3/'>Pʏᴛʜᴏɴ 3</a>\n"
    "›› ʟɪʙʀᴀʀʏ: <a href='https://docs.pyrogram.org/'>Pʏʀᴏɢʀᴀᴍ ᴠ2</a>\n"
    "›› ᴅᴀᴛᴀʙᴀsᴇ: <a href='https://www.mongodb.com/docs/'>MᴏɴɢᴏDB</a>\n"
    "›› ᴅᴇᴠᴇʟᴏᴘᴇʀ: @ITsANIMEN"
    "</blockquote></b>"
)

CHANNELS_TXT = (
    "<b>›› Uᴘᴅᴀᴛᴇs: <a href='https://t.me/BotifyX_Pro_Botz'>BᴏᴛɪғʏX-Bᴏᴛᴢ</a>\n"
    "<blockquote expandable>"
    "›› sᴜᴘᴘᴏʀᴛ: <a href='https://t.me/+ij3pcPOXv2U4MDll'>Bᴏᴛɪғʏx-Bᴏᴛ Sᴜᴘᴘᴏʀᴛ</a>\n"
    "›› ᴅᴇᴠᴇʟᴏᴘᴇʀ: <a href='https://t.me/sanity_404'>𝟺𝟶𝟺 sᴀɴɪᴛʏ</a>"
    "</blockquote></b>"
)

# ── Default / misc ─────────────────────────────────────────────────────────────
TG_BOT_WORKERS = max(1, int(os.environ.get("TG_BOT_WORKERS", "20")))
BOT_STATS_TEXT = "<b>⚡Bᴏᴛ Uᴘᴛɪᴍᴇ</b>\n{uptime}"
USER_REPLY_TEXT = "ɪ ᴏɴʟʏ ʀᴇsᴘᴏɴᴅ ᴛᴏ Mʏ Mᴀsᴛᴇʀ @ITsANIMEN"

# ── Logging ────────────────────────────────────────────────────────────────────
LOG_FILE_NAME = "linkshare-bot.log"

try:
    ADMINS: list[int] = []
    for _uid in os.environ.get("ADMINS", str(OWNER_ID)).split():
        ADMINS.append(int(_uid))
except ValueError:
    raise Exception("ADMINS env var must contain space-separated integers.")

if OWNER_ID not in ADMINS:
    ADMINS.append(OWNER_ID)

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s - %(levelname)s] - %(name)s - %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
    handlers=[
        RotatingFileHandler(LOG_FILE_NAME, maxBytes=50_000_000, backupCount=10),
        logging.StreamHandler(),
    ],
)
logging.getLogger("pyrogram").setLevel(logging.WARNING)


def LOGGER(name: str) -> logging.Logger:
    return logging.getLogger(name)