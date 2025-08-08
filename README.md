# Superbot - Automated Trading Signal Bot

Superbot is a Python-based trading bot that automates the process of finding high-probability trade setups based on Smart Money Concepts (SMC). It uses a multi-timeframe analysis of market structure (Breaks of Structure) and identifies potent Order Blocks to generate trading signals. The bot is controlled entirely via Telegram, providing real-time notifications and operational control.

## Features

*   **Strategy**: Implements a trading strategy based on Smart Money Concepts (SMC), focusing on Breaks of Structure (BoS) and Order Block detection.
*   **Multi-Timeframe Analysis**: Utilizes higher timeframes (e.g., 4h, 1d) to establish market trend and lower timeframes (e.g., 15m, 1h) to pinpoint entry points.
*   **Telegram Integration**: Full control and real-time notifications through a Telegram bot interface.
*   **Simulated Trading**: Generates detailed trade signals (entry, stop-loss, take-profit) for paper trading. *It does not execute live trades.*
*   **Backtesting**: Includes functionality to test the trading strategy on historical data.
*   **Configurable**: Easily configured via a `config.json` file.

## Disclaimer

This bot is for educational and simulation purposes only. It does **not** execute live trades and should not be used with real money. The creators are not responsible for any financial losses incurred by using this software or its underlying strategy. Always do your own research (DYOR).

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd <repository_directory>
    ```

2.  **Install dependencies:**
    Make sure you have Python 3 installed. Then, install the required packages using pip:
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

1.  **Create `config.json`:**
    Create a file named `config.json` in the root directory and populate it with the following structure:

    ```json
    {
      "telegram_bot_token": "YOUR_TELEGRAM_BOT_TOKEN",
      "api_key": "YOUR_BINANCE_API_KEY",
      "api_secret": "YOUR_BINANCE_API_SECRET",
      "symbol": "ETH/USDT",
      "risk_per_trade": 0.01,
      "take_profit_rr": 3.0,
      "higher_timeframes": [
        "4h",
        "1d"
      ],
      "lower_timeframes": [
        "15m",
        "1h"
      ],
      "primary_lower_timeframe": "15m",
      "loop_interval": 900
    }
    ```

2.  **Parameter Explanation:**
    *   `telegram_bot_token`: Your unique token from Telegram's BotFather. **This is required.**
    *   `api_key` / `api_secret`: Your API keys from a cryptocurrency exchange (e.g., Binance). *Note: These are not currently used as the bot only simulates trades.*
    *   `symbol`: The trading pair to monitor (e.g., "BTC/USDT").
    *   `risk_per_trade`: The percentage of your (simulated) account to risk on a single trade (e.g., `0.01` for 1%).
    *   `take_profit_rr`: The desired risk-to-reward ratio for setting the take-profit level (e.g., `3.0` for a 3:1 RR).
    *   `higher_timeframes`: A list of timeframes used to determine the overall market trend.
    *   `lower_timeframes`: A list of timeframes searched for valid order blocks.
    *   `primary_lower_timeframe`: The main timeframe used for signal generation.
    *   `loop_interval`: The time in seconds between each scan for new signals (e.g., `900` for 15 minutes).

## Usage

1.  **Start the Bot:**
    Run the `telegram_bot.py` script from your terminal:
    ```bash
    python telegram_bot.py
    ```
    If configured correctly, you will see a message "✅ Telegram Bot is configured and running...".

2.  **Telegram Commands:**
    Interact with your bot in your Telegram chat.
    *   `/start`: Displays a welcome message.
    *   `/run`: Starts the automated signal scanning loop.
    *   `/stop`: Stops the scanning loop.
    *   `/status`: Shows whether the bot's scanning loop is running or stopped.
    *   `/checknow`: Performs a single, immediate scan for a trade signal.
    *   `/settings`: Displays the current configuration (sensitive keys are censored).
    *   `/set`: Starts an interactive conversation to change a configuration parameter.
    *   `/cancel`: Cancels the `/set` operation.

## Strategy Overview

The bot's strategy is rooted in Smart Money Concepts (SMC). It operates as follows:
1.  **Trend Identification**: It first analyzes the `higher_timeframes` to identify the current market direction (e.g., bullish or bearish) by looking for a Break of Structure (BoS).
2.  **Order Block Detection**: Once the trend is established, it scans the `lower_timeframes` for unmitigated Order Blocks that align with the trend. An Order Block is a specific candle formation that indicates a potential concentration of institutional orders.
3.  **Signal Generation**: If a valid Order Block is found, the bot generates a trade signal with a precise entry price (the Order Block's boundary), a stop-loss (the other side of the Order Block), and a take-profit level calculated based on the configured `take_profit_rr`.
