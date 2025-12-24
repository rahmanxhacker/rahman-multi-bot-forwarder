# rahman_multi_bot_forwarder_final.py
"""
Multi-Bot Telethon Forwarder (Final)
- ہر source group کے لیے الگ bot token۔
- ایک user session سے تمام source groups کو پڑھتا ہے۔
- ہر forwarded message کے نیچے دو clickable buttons:
    1. 📱 𝙰𝙻𝙻 𝙽𝚄𝙼𝙱𝙴𝚁 𝙲𝙷𝙰𝙽𝙽𝙴𝙻
    2. 📢 𝐌𝐀𝐈𝐍 𝐂𝐇𝐀𝐍𝐍𝐄𝐋
"""

import asyncio
import logging
import os
import re
from telethon import TelegramClient, events, Button

# ---------------- CONFIG ----------------
API_ID = 23876572
API_HASH = "c11adf77da8fba4709b9d3b161eabcdb"
SESSION = "user_session"

# Source group IDs اور ان کے متعلقہ bot tokens
SOURCE_TO_BOT = {
    -1003584158660: "7979308452:AAHnCA3DH4-8GoY9z3eO3a0ENnVWGBJ86Yk",
    -1002858469962: "8587447419:AAHj-i-FjDe675SBniK3_iNyRD6boNH12YI",
    -1002721450223: "8233084467:AAGsMNDq7xsZ1n6vTRIHbllHRcu4BeZfuDo"
}

SOURCE_CHATS = list(SOURCE_TO_BOT.keys())

# 🎯 Target group ID
TARGET_CHATS = [
    -1002586991912
]

# Buttons کے لنک
NUMBER_CHANNEL = "https://t.me/RAHMANXOTP"
MAIN_CHANNEL = "https://t.me/+tNIyFB0auwphODhk"

# Buttons بنانا (Owner button removed)
FOOTER_BUTTONS = [
    [Button.url("📱 𝙰𝙻𝙻 𝙽𝚄𝙼𝙱𝙴𝚁 𝙲𝙷𝙰𝙽𝙽𝙴𝙻", NUMBER_CHANNEL)],
    [Button.url("📢 𝐌𝐀𝐈𝐍 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", MAIN_CHANNEL)]
]

TMP_DIR = "tmp_media"
os.makedirs(TMP_DIR, exist_ok=True)

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s — %(levelname)s — %(message)s")
logger = logging.getLogger("rahman_forwarder")

user_client = TelegramClient(SESSION, API_ID, API_HASH)
bot_clients = {}

# ----------------------------------------

def sanitize_text(text: str) -> str:
    """t.me لنکس یا @username کو گروپ لنک سے replace کرتا ہے۔"""
    if not text:
        return ""
    text = re.sub(r"https?://t\.me/[^\s]+", NUMBER_CHANNEL, text)
    text = re.sub(r"@([A-Za-z0-9_]{3,32})", NUMBER_CHANNEL, text)
    return text

async def send_with_bot(bot_client: TelegramClient, target_id: int, message, file_path: str = None):
    """میسج یا میڈیا bot کے ذریعے بھیجتا ہے۔"""
    try:
        caption = sanitize_text(message.message) if hasattr(message, "message") else ""
        if file_path:
            await bot_client.send_file(entity=target_id, file=file_path, caption=caption, buttons=FOOTER_BUTTONS)
        else:
            await bot_client.send_message(entity=target_id, message=caption, buttons=FOOTER_BUTTONS)
        logger.info(f"✅ Sent to {target_id}")
    except Exception as e:
        logger.error(f"⚠️ Error sending to {target_id}: {e}")

@user_client.on(events.NewMessage(chats=SOURCE_CHATS))
async def on_new_message(event):
    msg = event.message
    src_id = msg.chat_id
    logger.info(f"📩 New message from {src_id}")

    bot_client = bot_clients.get(src_id)
    if not bot_client:
        logger.error(f"❌ No bot for source {src_id}")
        return

    temp_file = None
    try:
        if msg.media:
            temp_file = await msg.download_media(file=os.path.join(TMP_DIR, f"{src_id}_{msg.id}"))
        for target in TARGET_CHATS:
            await send_with_bot(bot_client, target, msg, temp_file)
    finally:
        if temp_file and os.path.exists(temp_file):
            os.remove(temp_file)

async def start_all_bots():
    """تمام bots کو start کرتا ہے۔"""
    for src, token in SOURCE_TO_BOT.items():
        client = TelegramClient(f"bot_session_{abs(src)}", API_ID, API_HASH)
        await client.start(bot_token=token)
        bot_clients[src] = client
        logger.info(f"🤖 Bot started for source {src}")

async def main():
    await user_client.start()
    await start_all_bots()
    logger.info("🚀 Forwarder is running...")
    await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())