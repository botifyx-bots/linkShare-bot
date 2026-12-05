# ╔══════════════════════════════════════════════╗
# ║         BotifyX_Pro_Botz — LinkVault Bot     ║
# ╚══════════════════════════════════════════════╝

from pyrogram import Client, filters
from pyrogram.types import Message

from config import ADMINS, OWNER_ID
from database.db import add_admin, remove_admin, list_admins


@Client.on_message(filters.private & filters.command("addadmin") & filters.user(OWNER_ID))
async def cmd_add_admin(client: Client, message: Message):
    if len(message.command) != 2 or not message.command[1].isdigit():
        return await message.reply_text("ᴜsᴀɢᴇ: <code>/addadmin {user_id}</code>")
    uid = int(message.command[1])
    if uid <= 0:
        return await message.reply_text("❌ Provide a valid positive Telegram user ID.")
    if await add_admin(uid):
        await message.reply_text(f"✅ <code>{uid}</code> ᴀᴅᴅᴇᴅ ᴀs ᴀᴅᴍɪɴ.")
    else:
        await message.reply_text(f"❌ Fᴀɪʟᴇᴅ ᴛᴏ ᴀᴅᴅ <code>{uid}</code>.")


@Client.on_message(filters.private & filters.command("deladmin") & filters.user(OWNER_ID))
async def cmd_del_admin(client: Client, message: Message):
    if len(message.command) != 2 or not message.command[1].isdigit():
        return await message.reply_text("ᴜsᴀɢᴇ: <code>/deladmin {user_id}</code>")
    uid = int(message.command[1])
    if uid in ADMINS:
        return await message.reply_text(
            f"<code>{uid}</code> is configured in ADMINS/OWNER_ID. Remove it from the environment to revoke access."
        )
    if await remove_admin(uid):
        await message.reply_text(f"✅ <code>{uid}</code> ʀᴇᴍᴏᴠᴇᴅ ғʀᴏᴍ ᴀᴅᴍɪɴs.")
    else:
        await message.reply_text(f"❌ Fᴀɪʟᴇᴅ ᴛᴏ ʀᴇᴍᴏᴠᴇ <code>{uid}</code>.")


@Client.on_message(filters.private & filters.command("admins") & filters.user(OWNER_ID))
async def cmd_list_admins(client: Client, message: Message):
    admins = sorted(set(ADMINS) | set(await list_admins()))
    if not admins:
        return await message.reply_text("ɴᴏ ᴀᴅᴍɪɴs ᴄᴏɴғɪɢᴜʀᴇᴅ.")
    text = "<b>🛡 Aᴅᴍɪɴ ʟɪsᴛ:</b>\n" + "\n".join(f"• <code>{uid}</code>" for uid in admins)
    await message.reply_text(text)