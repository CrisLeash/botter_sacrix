import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from zoneinfo import ZoneInfo
import db  # our SQLite helper


# Load BOT_TOKEN from .env file
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_id = update.effective_chat.id
    db.upsert_user(user.id, chat_id)
    await update.message.reply_text(
        "👋 Hello! I’m your reminder bot.\n"
        "Set your timezone with: /tz Europe/Zagreb"
    )
    
async def tz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Usage: /tz <IANA timezone>\nExample: /tz Europe/Zagreb"
        )
        return

    tz_name = context.args[0]
    try:
        ZoneInfo(tz_name)  # validate tz
    except Exception:
        await update.message.reply_text(
            "❌ Invalid timezone. Try e.g. Europe/Zagreb, America/New_York, Asia/Tokyo."
        )
        return

    user = update.effective_user
    chat_id = update.effective_chat.id
    db.upsert_user(user.id, chat_id)   # ensure user exists
    db.set_timezone(user.id, tz_name)  # save tz
    await update.message.reply_text(f"✅ Timezone set to {tz_name}")

    

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.run_polling()

if __name__ == "__main__":
    main()
