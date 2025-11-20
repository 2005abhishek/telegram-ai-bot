import os
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from telegram import Update
from dotenv import load_dotenv

from ai_engine import generate_ai_reply
from logging_config import setup_logger

# Load environment variables
load_dotenv()
logger = setup_logger()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TELEGRAM_BOT_TOKEN:
    logger.error("[ERROR] TELEGRAM_BOT_TOKEN not found in environment. Please set it in .env or as an environment variable.")
    raise RuntimeError("TELEGRAM_BOT_TOKEN is required to start the bot.")

async def reply_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles incoming text messages, gets an AI reply via Ollama, and sends it back."""
    user_message = update.message.text
    user_id = update.message.from_user.id

    logger.info(f"Message received from {user_id}: {user_message}")

    # Display a "typing..." status while waiting for the AI response
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')

    try:
        # 1. Get the AI response from the Ollama Cloud model
        ai_response = generate_ai_reply(user_message)
        
        # 2. Send the response back to the user
        await update.message.reply_text(ai_response)
        logger.info(f"Replied to {user_id}: {ai_response}")

    except Exception as e:
        logger.error(f"Error generating reply: {e}")
        # Send a generic error message to the user
        await update.message.reply_text("⚠️ Sorry, something went wrong while processing your request.")

def main():
    """Starts the bot."""
    # Build the Application using the bot token
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Add a handler for all non-command text messages
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply_handler))

    logger.info("[START] Telegram AI Auto-Reply Bot is running...")
    # Start polling for updates (non-stop connection to Telegram servers)
    app.run_polling()

if __name__ == "__main__":
    main()