# market_structure.py

import pandas as pd

def find_swing_points(df: pd.DataFrame, n: int = 5):
    """
    Finds swing highs and swing lows in a DataFrame.
    A swing high is a candle's high that is higher than the 'n' candles before and after it.
    A swing low is a candle's low that is lower than the 'n' candles before and after it.

    Args:
        df (pd.DataFrame): The OHLCV data.
        n (int): The number of candles to look back/forward to define a swing point.

    Returns:
        tuple: A tuple containing two lists: (swing_lows, swing_highs)
    """
    swing_lows = []
    swing_highs = []

    for i in range(n, len(df) - n):
        # Swing High
        is_swing_high = True
        for j in range(1, n + 1):
            if df['high'].iloc[i] <= df['high'].iloc[i-j] or df['high'].iloc[i] <= df['high'].iloc[i+j]:
                is_swing_high = False
                break
        if is_swing_high:
            swing_highs.append(df['high'].iloc[i])

        # Swing Low
        is_swing_low = True
        for j in range(1, n + 1):
            if df['low'].iloc[i] >= df['low'].iloc[i-j] or df['low'].iloc[i] >= df['low'].iloc[i+j]:
                is_swing_low = False
                break
        if is_swing_low:
            swing_lows.append(df['low'].iloc[i])
            
    return swing_lows, swing_highs


def confirm_break_of_structure(ltf_df: pd.DataFrame, ob_type: str, lookback_candles: int = 25):
    """
    Checks for a Break of Structure (BoS) on the lower timeframe data.

    Args:
        ltf_df (pd.DataFrame): The lower timeframe OHLCV data.
        ob_type (str): The type of the Higher Timeframe Order Block ('bullish' or 'bearish').
        lookback_candles (int): Number of LTF candles to analyze for BoS.

    Returns:
        bool: True if a BoS is confirmed, False otherwise.
    """
    df_recent = ltf_df.iloc[-lookback_candles:]
    current_price = df_recent['close'].iloc[-1]
    swing_lows, swing_highs = find_swing_points(df_recent)

    if ob_type == 'bullish':
        # For a bullish OB, we need to see a break of a recent swing HIGH on the LTF.
        if not swing_highs:
            print("[BoS] In bullish zone, but no recent LTF swing highs found to break.")
            return False
        
        last_swing_high = swing_highs[-1]
        if current_price > last_swing_high:
            print(f"[BoS] CONFIRMED! Price {current_price:.2f} broke above last swing high {last_swing_high:.2f}.")
            return True
        else:
            print(f"[BoS] In bullish zone, waiting for price to break above {last_swing_high:.2f}.")
            return False

    elif ob_type == 'bearish':
        # For a bearish OB, we need to see a break of a recent swing LOW on the LTF.
        if not swing_lows:
            print("[BoS] In bearish zone, but no recent LTF swing lows found to break.")
            return False

        last_swing_low = swing_lows[-1]
        if current_price < last_swing_low:
            print(f"[BoS] CONFIRMED! Price {current_price:.2f} broke below last swing low {last_swing_low:.2f}.")
            return True
        else:
            print(f"[BoS] In bearish zone, waiting for price to break below {last_swing_low:.2f}.")
            return False
            
    return False