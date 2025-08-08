# data_fetcher.py (Version 2.3 - Circular Import FIX)

import ccxt
import pandas as pd
import time

def get_ohlcv_data(symbol, timeframe, limit=500):
    """Fetches the MOST RECENT OHLCV data from the Binance SPOT market."""
    try:
        # Ensure we're using the spot market
        exchange = ccxt.binance({'options': {'defaultType': 'spot'}})
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)
        return df
    except Exception as e:
        print(f"CRITICAL ERROR in get_ohlcv_data: {e}")
        return None

def fetch_historical_data_in_chunks(symbol, timeframe, start_date_str, limit_per_fetch=1000):
    """
    Fetches historical OHLCV data from a start date until now, in chunks.
    """
    exchange = ccxt.binance({'options': {'defaultType': 'spot'}})
    since = exchange.parse8601(f'{start_date_str}T00:00:00Z')
    all_ohlcv = []

    print(f"--- Starting historical data fetch for {symbol} on {timeframe} ---")
    
    while since < exchange.milliseconds():
        try:
            print(f"Fetching {limit_per_fetch} candles from {exchange.iso8601(since)}...")
            ohlcv = exchange.fetch_ohlcv(symbol, timeframe, since=since, limit=limit_per_fetch)
            
            if not ohlcv:
                break # No more data to fetch
            
            # This check prevents an infinite loop if the API keeps sending the same last batch
            if len(all_ohlcv) > 0 and ohlcv[0][0] == all_ohlcv[-1][0]:
                break

            all_ohlcv.extend(ohlcv)
            since = ohlcv[-1][0] + 1 # Set the next fetch to start after the last candle
            
            time.sleep(exchange.rateLimit / 1000) # Respect the API rate limit
            
        except Exception as e:
            print(f"An error occurred during chunk fetching: {e}. Retrying...")
            time.sleep(5)
            continue
            
    if not all_ohlcv:
        return pd.DataFrame() # Return an empty DataFrame if nothing was fetched

    df = pd.DataFrame(all_ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    df.set_index('timestamp', inplace=True)
    
    # Remove any duplicate rows that might have been fetched
    df = df[~df.index.duplicated(keep='first')]
    return df

# This block is for testing the file directly and will not cause import errors.
if __name__ == '__main__':
    print("--- Testing data_fetcher.py directly ---")
    test_symbol = "SOL/USDT"
    test_timeframe = "1h"
    test_start_date = "2024-05-01"
    
    data = fetch_historical_data_in_chunks(test_symbol, test_timeframe, test_start_date)
    
    if not data.empty:
        print(f"✅ Test successful. Fetched {len(data)} candles.")
        print("First candle:", data.iloc[0].name)
        print("Last candle:", data.iloc[-1].name)
    else:
        print("❌ Test failed. No data was fetched.")