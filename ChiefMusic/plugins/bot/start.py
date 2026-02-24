import asyncio
import time

from pyrogram import filters
from pyrogram.enums import ChatType, ParseMode
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

import config
from config import BANNED_USERS, START_IMG_URL, LOG_GROUP_ID
from config.config import OWNER_ID
from strings import command
from ChiefMusic import app
from ChiefMusic.misc import _boot_
from ChiefMusic.utils.database import (
    add_served_chat,
    add_served_user,
    blacklisted_chats,
    get_assistant,
    get_lang,
    is_on_off,
    is_served_private_chat,
)
from ChiefMusic.utils.decorators.language import LanguageStart
from ChiefMusic.utils.formatters import get_readable_time
from ChiefMusic.utils.inline import private_panel, start_pannel


# ================= START PRIVATE ================= #
@app.on_message(command("START_COMMAND") & filters.private & ~BANNED_USERS)
@LanguageStart
async def start_comm(client, message: Message, _):
    await add_served_user(message.from_user.id)

    # ==== SIMPLE START ====
    buttons = [
        [
            InlineKeyboardButton(
                text="➕ Add To Group",
                url=f"https://t.me/{app.username}?startgroup=true",
            )
        ],
        [
            InlineKeyboardButton(text="📚 Help", callback_data="help_menu"),
            InlineKeyboardButton(text="🎵 Commands", callback_data="cmd_menu"),
        ],
        [
            InlineKeyboardButton(text="👑 Owner", url="https://t.me/dotzbaik80"),
        ],
    ]

    if START_IMG_URL:
        await message.reply_photo(
            photo=START_IMG_URL,
            caption=_["start_1"].format(app.mention),
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    else:
        await message.reply_text(
            text=_["start_1"].format(app.mention),
            reply_markup=InlineKeyboardMarkup(buttons),
        )

    if await is_on_off(config.LOG):
        await app.send_message(
            int(LOG_GROUP_ID),
            f"🚀 Bot Started\n\n👤 User: {message.from_user.mention}\n🆔 ID: {message.from_user.id}",
        )


# ================= START GROUP ================= #
@app.on_message(command("START_COMMAND") & filters.group & ~BANNED_USERS)
@LanguageStart
async def start_group(client, message: Message, _):
    uptime = int(time.time() - _boot_)
    await add_served_chat(message.chat.id)

    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(text="📚 Help", callback_data="help_menu"),
                InlineKeyboardButton(text="🎶 Play", callback_data="play_help"),
            ]
        ]
    )

    await message.reply_text(
        _["start_7"].format(get_readable_time(uptime)),
        reply_markup=keyboard,
    )


# ================= WELCOME ================= #
@app.on_message(filters.new_chat_members, group=-1)
async def welcome(client, message: Message):
    chat_id = message.chat.id

    if config.PRIVATE_BOT_MODE:
        if not await is_served_private_chat(chat_id):
            await message.reply_text(
                "❌ Private Mode Enabled\nContact Owner to authorize this chat."
            )
            return await app.leave_chat(chat_id)

    await add_served_chat(chat_id)

    for member in message.new_chat_members:
        if member.id == app.id:
            if message.chat.type != ChatType.SUPERGROUP:
                await message.reply_text("❌ Only Supergroups are supported.")
                return await app.leave_chat(chat_id)

            if chat_id in await blacklisted_chats():
                await message.reply_text("❌ This chat is blacklisted.")
                return await app.leave_chat(chat_id)

            userbot = await get_assistant(chat_id)
            buttons = start_pannel(await get_lang(chat_id))

            await message.reply_text(
                f"✅ **{app.mention} is ready!**\n\n"
                f"🤖 Assistant: @{userbot.username}\n"
                f"🆔 ID: `{userbot.id}`",
                reply_markup=InlineKeyboardMarkup(buttons),
            )
