import os
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, ChatJoinRequestHandler, CommandHandler, ContextTypes
import logging
import json

load_dotenv()

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise ValueError("token not found")

OWNER_IDS = [int(x) for x in os.getenv("OWNER_IDS", "402933031").split(",")]

CHANNEL_ID = -1004441789278   

MESSAGE_FILE = "custom_message.json"

def load_message():
    try:
        with open(MESSAGE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)["message"]
    except:
        return ""

def save_message(text: str):
    with open(MESSAGE_FILE, 'w', encoding='utf-8') as f:
        json.dump({"message": text}, f, ensure_ascii=False, indent=2)

custom_message = load_message()

def is_owner(user_id: int) -> bool:
    return user_id in OWNER_IDS

async def set_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        await update.message.reply_text("no access")
        return

    if not context.args:
        await update.message.reply_text("/setmessage custom message text")
        return

    new_text = ' '.join(context.args)
    save_message(new_text)
    global custom_message
    custom_message = new_text

    await update.message.reply_text("message set")

async def show_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"current message:\n\n{custom_message}")

async def handle_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.chat_join_request.from_user

    keyboard = [[InlineKeyboardButton("✅ Ready", callback_data="ready")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        await context.bot.send_message(
            chat_id=user.id,
            text=custom_message,
            reply_markup=reply_markup
        )
        logging.info(f"message sent to {user.id} ({user.full_name})")
    except Exception as e:
        logging.warning(f"could not send message to {user.id}: {e}")

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("setmessage", set_message))
    app.add_handler(CommandHandler("showmessage", show_message))
    app.add_handler(ChatJoinRequestHandler(handle_join))
    app.run_polling(allowed_updates=["chat_join_request", "message"])

if __name__ == "__main__":
    main()