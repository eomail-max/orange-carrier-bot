import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

from config import TELEGRAM_BOT_TOKEN
from playwright_handler import PlaywrightHandler
from data_processor import DataProcessor

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Global variables to store session info and data processor
session_cookies = None
csrf_token = None
data_processor = None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a welcome message and login button when the command /start is issued."""
    keyboard = [
        [InlineKeyboardButton("Login to Orange Carrier", callback_data="login")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Welcome to Orange Carrier Live Tracking Bot! Please login to get started.", reply_markup=reply_markup)

async def login_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles the login process when the login button is pressed or /login command is issued."""
    query = update.callback_query
    if query:
        await query.answer()
        await query.edit_message_text("Attempting to log in to Orange Carrier Portal... This might take a moment.")
    else:
        await update.message.reply_text("Attempting to log in to Orange Carrier Portal... This might take a moment.")

    global session_cookies, csrf_token, data_processor
    handler = PlaywrightHandler()
    session_cookies, csrf_token = await handler.login()

    if session_cookies and csrf_token:
        data_processor = DataProcessor(session_cookies, csrf_token)
        keyboard = [
            [InlineKeyboardButton("Top 10 (15 Min)", callback_data="top_10_15_min")],
            [InlineKeyboardButton("Top 20 (30 Min)", callback_data="top_20_30_min")],
            [InlineKeyboardButton("Top 50 (60 Min)", callback_data="top_50_60_min")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        message_text = "Successfully logged in! Please select a filter to get live tracking data."
        if query:
            await query.edit_message_text(message_text, reply_markup=reply_markup)
        else:
            await update.message.reply_text(message_text, reply_markup=reply_markup)
    else:
        error_message = "Failed to log in to Orange Carrier Portal. Please check your credentials or try again later."
        if query:
            await query.edit_message_text(error_message)
        else:
            await update.message.reply_text(error_message)

async def get_tracking_data(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles callback queries from inline keyboard buttons to fetch and display tracking data."""
    query = update.callback_query
    await query.answer()

    if not data_processor:
        await query.edit_message_text("Please login first using the /start command.")
        return

    filter_type = ""
    if query.data == "top_10_15_min":
        filter_type = "Top 10 (15 Min)"
    elif query.data == "top_20_30_min":
        filter_type = "Top 20 (30 Min)"
    elif query.data == "top_50_60_min":
        filter_type = "Top 50 (60 Min)"
    
    await query.edit_message_text(f"Fetching {filter_type} data... This might take a moment.")

    try:
        results = await data_processor.process_prefixes_in_parallel(filter_type)
        if results:
            response_text = f"*Live Tracking Data ({filter_type}):*\n\n"
            for item in results:
                response_text += (
                    f"*{item.get("country", "N/A")}* MOBILE *{item.get("prefix", "N/A")}*\n"
                    f"  Live Hits: {item.get("live_hits", 0)}\n"
                    f"  CLI Count: {item.get("cli_count", 0)}\n"
                    f"  Last Hit: {item.get("last_hit_minutes_ago", "N/A")} mins ago\n\n"
                )
            await query.edit_message_text(response_text, parse_mode="Markdown")
        else:
            await query.edit_message_text(f"No data found for {filter_type}. Please try again later.")
    except Exception as e:
        logger.error(f"Error fetching tracking data: {e}")
        await query.edit_message_text("An error occurred while fetching data. Please try again later.")

async def main() -> None:
    """Start the bot."""
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("login", login_command)) # Allow /login command as well
    application.add_handler(CallbackQueryHandler(login_command, pattern="^login$"))
    application.add_handler(CallbackQueryHandler(get_tracking_data, pattern="^top_\d{2}_\d{2}_min$"))

    # Run the bot until the user presses Ctrl-C
    print("Bot started. Press Ctrl-C to stop.")
    await application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    asyncio.run(main())
