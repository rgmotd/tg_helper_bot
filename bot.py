import os
from dotenv import load_dotenv
from telegram.ext import Application, ChatJoinRequestHandler
import logging

load_dotenv()

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise ValueError("token not found")
CHANNEL_ID = -1004441789278   

async def handle_join(update, context):
    user = update.chat_join_request.from_user
    chat = update.chat_join_request.chat
    
    print(f"\nnew join request")
    print(f"user: {user.full_name} (ID: {user.id})")
    print(f"channel: {chat.title} (ID: {chat.id})")
    
    try:
        await context.bot.send_message(
            chat_id=user.id,
            text="test message"
        )
        print(f"message sent to user {user.id}")
    except Exception as e:
        print(f"error: {e}")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(ChatJoinRequestHandler(handle_join))
    app.run_polling(allowed_updates=["chat_join_request"])

if __name__ == "__main__":
    main()