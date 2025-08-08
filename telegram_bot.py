

import threading
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackContext, ConversationHandler,
    MessageHandler, filters, CallbackQueryHandler
)
from config_manager import load_config, save_config
from main import run_bot_logic, set_telegram_instance
from signal_generator import check_for_signals
from trade_executor import execute_trade

bot_thread, is_bot_running = None, False
CHOOSING_KEY, TYPING_VALUE = range(2)

async def start(update: Update, context: CallbackContext) -> None:
    user = update.effective_user
    welcome_message = f"👋 Hello {user.first_name}!\n\nI am your Order Block Trading Bot.\n\nCore Commands:\n🔹 /run\n🔹 /stop\n🔹 /status\n🔹 /checknow\n\nConfiguration:\n🔹 /settings\n🔹 /set"
    await update.message.reply_text(welcome_message)
async def run(update: Update, context: CallbackContext) -> None:
    global is_bot_running, bot_thread
    if not is_bot_running:
        is_bot_running = True
        set_telegram_instance(context.bot, update.effective_chat.id)
        bot_thread = threading.Thread(target=run_bot_logic, args=(lambda: is_bot_running,))
        bot_thread.start()
        await update.message.reply_text("✅ Bot started...")
    else:
        await update.message.reply_text("⚠️ Bot is already running.")
async def stop(update: Update, context: CallbackContext) -> None:
    global is_bot_running
    if is_bot_running:
        is_bot_running = False
        await update.message.reply_text("⏳ Stopping...")
        if bot_thread is not None: bot_thread.join()
        await update.message.reply_text("🔴 Bot has been stopped.")
    else:
        await update.message.reply_text("⚠️ Bot is not currently running.")
async def status(update: Update, context: CallbackContext) -> None:
    await update.message.reply_text(f"🟢 Status: Bot is RUNNING." if is_bot_running else "🔴 Status: Bot is STOPPED.")
async def settings(update: Update, context: CallbackContext) -> None:
    SENSITIVE_KEYS = ["telegram_bot_token", "api_key", "api_secret"]
    config = load_config()
    safe_config = {k: ("[CENSORED]" if k in SENSITIVE_KEYS else v) for k, v in config.items()}
    settings_str = json.dumps(safe_config, indent=2)
    await update.message.reply_text(f"📋 Current Settings:\n\n<pre>{settings_str}</pre>", parse_mode='HTML')
async def checknow(update: Update, context: CallbackContext) -> None:
    await update.message.reply_text("🔎 Running a single scan now...")
    try:
        config = load_config()
        trade_signal = check_for_signals(config)
        if trade_signal:
            await update.message.reply_text("🎯 Signal found!")
            trade_details = execute_trade(trade_signal, config)
            await update.message.reply_text(f"<pre>{trade_details}</pre>", parse_mode='HTML')
        else:
            await update.message.reply_text("✅ Scan complete. No signals found.")
    except Exception as e:
        await update.message.reply_text(f"❌ Error during scan: {e}")
async def set_start(update: Update, context: CallbackContext) -> int:
    CONFIGURABLE_KEYS = ["symbol", "risk_per_trade", "take_profit_rr", "loop_interval", "higher_timeframes", "primary_lower_timeframe"]
    keyboard = [[InlineKeyboardButton(key, callback_data=key)] for key in CONFIGURABLE_KEYS]
    await update.message.reply_text("Choose parameter to change:", reply_markup=InlineKeyboardMarkup(keyboard))
    return CHOOSING_KEY
async def key_chosen(update: Update, context: CallbackContext) -> int:
    query = update.callback_query
    await query.answer()
    context.user_data['key_to_edit'] = query.data
    await query.edit_message_text(text=f"Send new value for `{query.data}`.", parse_mode='Markdown')
    return TYPING_VALUE
async def value_received(update: Update, context: CallbackContext) -> int:
    key, val_str = context.user_data['key_to_edit'], update.message.text
    config = load_config()
    try:
        current_val = config[key]
        if isinstance(current_val, list): new_val = [item.strip() for item in val_str.split(',')]
        elif isinstance(current_val, float): new_val = float(val_str)
        elif isinstance(current_val, int): new_val = int(val_str)
        else: new_val = val_str
    except Exception:
        await update.message.reply_text("❌ Invalid format. /cancel and try again.")
        return TYPING_VALUE
    config[key] = new_val
    save_config(config)
    await update.message.reply_text(f"✅ Success! `{key}` updated to:\n`{new_val}`")
    del context.user_data['key_to_edit']
    return ConversationHandler.END
async def cancel(update: Update, context: CallbackContext) -> int:
    if 'key_to_edit' in context.user_data: del context.user_data['key_to_edit']
    await update.message.reply_text("Operation cancelled.")
    return ConversationHandler.END
def main() -> None:
    config = load_config()
    token = config.get("telegram_bot_token")
    if not token or token == "YOUR_TELEGRAM_BOT_TOKEN":
        print("CRITICAL ERROR: 'telegram_bot_token' is not set in config.json.")
        return
    application = Application.builder().token(token).build()
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("set", set_start)],
        states={
            CHOOSING_KEY: [CallbackQueryHandler(key_chosen)],
            TYPING_VALUE: [MessageHandler(filters.TEXT & ~filters.COMMAND, value_received)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("run", run))
    application.add_handler(CommandHandler("stop", stop))
    application.add_handler(CommandHandler("status", status))
    application.add_handler(CommandHandler("settings", settings))
    application.add_handler(CommandHandler("checknow", checknow))
    print("✅ Telegram Bot is configured and running...")
    application.run_polling()
if __name__ == '__main__':
    main()