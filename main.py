# main.py (Version 3.0 - Thread-Safe Async Messaging)

import time
import traceback
import asyncio  # Import the asyncio library

from signal_generator import check_for_signals
from trade_executor import execute_trade
from config_manager import load_config

TELEGRAM_BOT_INSTANCE = None
USER_CHAT_ID = None
# Get the event loop that the bot is running on
BOT_EVENT_LOOP = None 

def set_telegram_instance(bot_instance, chat_id):
    """Called by telegram_bot.py to enable messaging."""
    global TELEGRAM_BOT_INSTANCE, USER_CHAT_ID, BOT_EVENT_LOOP
    TELEGRAM_BOT_INSTANCE = bot_instance
    USER_CHAT_ID = chat_id
    # Store the running event loop
    BOT_EVENT_LOOP = asyncio.get_running_loop()

def send_telegram_message(message):
    """
    Helper function to safely send messages from a non-async thread
    by scheduling them on the bot's main event loop.
    """
    if BOT_EVENT_LOOP and TELEGRAM_BOT_INSTANCE and USER_CHAT_ID:
        # Create the async task we want to run
        coroutine = TELEGRAM_BOT_INSTANCE.send_message(chat_id=USER_CHAT_ID, text=message, parse_mode='HTML')
        # Schedule it to run on the bot's loop from our thread
        asyncio.run_coroutine_threadsafe(coroutine, BOT_EVENT_LOOP)

def run_bot_logic(get_is_running_flag):
    """The main operational loop of the bot."""
    print("[Info] Bot logic thread has been started.")
    
    while get_is_running_flag():
        try:
            config = load_config()
            
            # CORRECTED: Pass the config dictionary into the function.
            trade_signal = check_for_signals(config)
            
            if trade_signal:
                send_telegram_message("🔥🔥🔥 Valid trade signal found!")
                trade_details_message = execute_trade(trade_signal)
                send_telegram_message(f"<pre>{trade_details_message}</pre>")
            
            loop_interval = config.get('loop_interval', 900)
            print(f"[Info] Scan complete. Waiting for {loop_interval} seconds...")
            for _ in range(loop_interval):
                if not get_is_running_flag():
                    break
                time.sleep(1)

        except Exception:
            detailed_error = traceback.format_exc()
            print(f"❌ CRITICAL ERROR in trading loop:\n{detailed_error}")
            send_telegram_message(f"🚨 BOT CRASHED! 🚨\n\n<pre>{detailed_error}</pre>")
            time.sleep(60)
            
    print("[Info] Bot logic thread has gracefully terminated.")