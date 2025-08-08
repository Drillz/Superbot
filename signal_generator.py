# signal_generator.py (Version 3.1 - With Daily Trend Filter)

from data_fetcher import get_ohlcv_data
from order_block_detector import find_order_blocks
from market_structure import confirm_break_of_structure

def check_for_signals(config):
    """
    Implements the full strategy, now with a high-level Daily trend filter.
    """
    symbol = config['symbol']
    higher_timeframes = config['higher_timeframes']
    primary_lower_timeframe = config['primary_lower_timeframe']

    # --- 1. Determine the High-Level Trend (NEW) ---
    print("\n--- Determining Daily Market Trend ---")
    daily_data = get_ohlcv_data(symbol, '1d', limit=300) # Fetch daily data
    if daily_data is None or len(daily_data) < 200:
        print("Not enough daily data to determine trend, skipping cycle.")
        return None
    
    # Calculate the 200-period EMA
    daily_data['ema200'] = daily_data['close'].ewm(span=200, adjust=False).mean()
    current_price = daily_data.iloc[-1]['close']
    current_ema = daily_data.iloc[-1]['ema200']
    
    market_trend = "Uptrend" if current_price > current_ema else "Downtrend"
    print(f"Daily Trend is: {market_trend} (Price: {current_price:,.2f}, EMA200: {current_ema:,.2f})")

    # --- 2. Find the HTF Order Block ---
    print(f"\n--- Scanning for Signals on {symbol} ---")
    latest_ob = None
    for tf in higher_timeframes:
        htf_data = get_ohlcv_data(symbol, tf, limit=200)
        if htf_data is None: continue
        
        order_blocks = find_order_blocks(htf_data, lookback=100)
        if order_blocks:
            last_block_on_tf = order_blocks[-1]
            if latest_ob is None or last_block_on_tf['timestamp'] > latest_ob['timestamp']:
                latest_ob = last_block_on_tf

    if not latest_ob:
        print("No recent HTF order blocks found.")
        return None

    print(f"🎯 Found HTF Order Block: A '{latest_ob['type']}' zone.")

    # --- 3. Apply the Trend Filter (NEW) ---
    if (market_trend == "Uptrend" and latest_ob['type'] == 'bearish') or \
       (market_trend == "Downtrend" and latest_ob['type'] == 'bullish'):
        print(f"❌ Signal Ignored: {latest_ob['type']} OB is against the {market_trend}.")
        return None
    
    print(f"✅ Signal Aligns with Trend: Proceeding with {latest_ob['type']} OB.")
    
    # --- 4. Check for Entry and BoS Confirmation ---
    ltf_data = get_ohlcv_data(symbol, primary_lower_timeframe, limit=100)
    if ltf_data is None: return None
    
    current_ltf_price = ltf_data.iloc[-1]['close']
    signal = None
    
    if latest_ob['bottom'] <= current_ltf_price <= latest_ob['top']:
        print("✅ Price is inside the HTF Order Block zone.")
        if confirm_break_of_structure(ltf_data, latest_ob['type']):
            print("✅✅✅ Break of Structure CONFIRMED! Generating trade signal.")
            if latest_ob['type'] == 'bullish':
                signal = {'type': 'BUY', 'price': current_ltf_price, 'stop_loss': latest_ob['bottom']}
            elif latest_ob['type'] == 'bearish':
                signal = {'type': 'SELL', 'price': current_ltf_price, 'stop_loss': latest_ob['top']}
        else:
            print("⏳ Waiting for Break of Structure...")
    else:
        print("Price is not inside the OB zone.")

    return signal