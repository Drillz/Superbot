# order_block_detector.py

import pandas as pd
# All other imports have been moved into the test block below
# to prevent circular dependencies when other files import this one.

def find_order_blocks(df, lookback=50, move_threshold=1.5):
    """
    Identifies Order Blocks in the given OHLCV DataFrame.
    This function's logic is correct and remains unchanged.
    """
    order_blocks = []
    df_recent = df.iloc[-min(lookback, len(df)):]

    for i in range(1, len(df_recent) - 1):
        current_candle = df_recent.iloc[i]
        next_candle = df_recent.iloc[i+1]

        # --- Identify Bearish Order Block (Supply Zone) ---
        is_bullish_candle = current_candle['close'] > current_candle['open']
        is_strong_bearish_move = next_candle['close'] < next_candle['open']

        if is_bullish_candle and is_strong_bearish_move:
            ob_size = abs(current_candle['close'] - current_candle['open'])
            move_size = abs(next_candle['open'] - next_candle['close'])
            if ob_size > 0 and (move_size / ob_size) > move_threshold and next_candle['close'] < current_candle['low']:
                order_blocks.append({
                    'type': 'bearish',
                    'top': current_candle['high'],
                    'bottom': current_candle['low'],
                    'timestamp': current_candle.name
                })

        # --- Identify Bullish Order Block (Demand Zone) ---
        is_bearish_candle = current_candle['close'] < current_candle['open']
        is_strong_bullish_move = next_candle['close'] > next_candle['open']

        if is_bearish_candle and is_strong_bullish_move:
            ob_size = abs(current_candle['open'] - current_candle['close'])
            move_size = abs(next_candle['close'] - next_candle['open'])
            if ob_size > 0 and (move_size / ob_size) > move_threshold and next_candle['close'] > current_candle['high']:
                order_blocks.append({
                    'type': 'bullish',
                    'top': current_candle['high'],
                    'bottom': current_candle['low'],
                    'timestamp': current_candle.name
                })
    return order_blocks

# --- This block allows you to test the file directly ---
if __name__ == '__main__':
    # CORRECTED: Imports needed ONLY for testing are placed inside this block.
    from data_fetcher import get_ohlcv_data
    from config_manager import load_config
    
    print("--- Testing Order Block Detector ---")
    
    config = load_config()
    symbol_to_test = config['symbol']
    timeframe_to_test = config['higher_timeframes'][0]
    
    print(f"Fetching data for {symbol_to_test} on timeframe {timeframe_to_test}...")
    test_data = get_ohlcv_data(symbol_to_test, timeframe_to_test, limit=200)

    if test_data is not None:
        print(f"Fetched {len(test_data)} candles for testing.")
        found_blocks = find_order_blocks(test_data, lookback=200)
        
        if found_blocks:
            print(f"\n✅ Found {len(found_blocks)} potential order blocks:")
            for block in found_blocks[-5:]:
                print(f"  - Time: {block['timestamp']}, Type: {block['type']}, Top: {block['top']}, Bottom: {block['bottom']}")
        else:
            print("\n❌ No order blocks found with the current settings.")
    else:
        print("\n❌ Critical error: Could not fetch data to run the test.")