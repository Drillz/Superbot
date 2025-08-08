# backtester.py (Version 3.0 - High-Fidelity P&L Simulation)

import pandas as pd
from tqdm import tqdm

from config_manager import load_config
from data_fetcher import fetch_historical_data_in_chunks
from order_block_detector import find_order_blocks
from market_structure import confirm_break_of_structure
from trade_executor import calculate_take_profit

# --- Backtest Configuration ---
START_DATE_STR = "2023-01-01"
INITIAL_BALANCE = 1000.00

def run_backtest():
    """Runs a high-fidelity historical backtest with P&L calculation."""
    print("--- 🚀 Starting High-Fidelity Backtest ---")
    config = load_config()
    symbol = config['symbol']
    htf = config['higher_timeframes'][0]
    ltf = config['primary_lower_timeframe']
    risk_per_trade = config['risk_per_trade']
    rr_ratio = config['take_profit_rr']

    # 1. Fetch Historical Data
    htf_data_full = fetch_historical_data_in_chunks(symbol, htf, START_DATE_STR)
    ltf_data_full = fetch_historical_data_in_chunks(symbol, ltf, START_DATE_STR)

    if htf_data_full is None or htf_data_full.empty or ltf_data_full is None or ltf_data_full.empty:
        print("❌ Backtest failed: Could not fetch all required historical data.")
        return
        
    print(f"\n✅ Data fetched. Simulating trades...")

    # 2. Simulation
    balance = INITIAL_BALANCE
    trades = []
    active_trade = None
    start_index = 101 # Allow for lookback history

    # Iterate through each candle of the Higher Timeframe
    for i in tqdm(range(start_index, len(htf_data_full)), desc="Simulating Trades"):
        htf_slice = htf_data_full.iloc[:i+1]
        current_htf_candle = htf_slice.iloc[-1]

        # --- A: Manage any currently active trade ---
        if active_trade:
            # Get all the lower-timeframe candles that occurred during this single HTF candle
            relevant_ltf_data = ltf_data_full[
                (ltf_data_full.index > active_trade['entry_candle_time']) & 
                (ltf_data_full.index <= current_htf_candle.name)
            ]
            
            # Check each LTF candle for a SL or TP hit
            for _, ltf_candle in relevant_ltf_data.iterrows():
                trade_type = active_trade['type']
                
                # Check for Stop Loss
                if (trade_type == 'BUY' and ltf_candle['low'] <= active_trade['stop_loss']) or \
                   (trade_type == 'SELL' and ltf_candle['high'] >= active_trade['stop_loss']):
                    
                    balance -= active_trade['risk_amount']
                    active_trade['result'] = 'Loss'
                    trades.append(active_trade)
                    active_trade = None
                    break # Exit the inner LTF loop

                # Check for Take Profit
                elif (trade_type == 'BUY' and ltf_candle['high'] >= active_trade['take_profit']) or \
                     (trade_type == 'SELL' and ltf_candle['low'] <= active_trade['take_profit']):
                         
                    balance += active_trade['reward_amount']
                    active_trade['result'] = 'Win'
                    trades.append(active_trade)
                    active_trade = None
                    break # Exit the inner LTF loop
            
            # If the trade was closed, continue to the next HTF candle
            if not active_trade:
                continue

        # --- B: Check for a new trade entry signal ---
        if not active_trade:
            # 1. Find the latest Order Block on the HTF
            order_blocks = find_order_blocks(htf_slice)
            if not order_blocks:
                continue
            latest_ob = order_blocks[-1]
            
            # 2. Check if price is inside the OB zone
            if latest_ob['bottom'] <= current_htf_candle['close'] <= latest_ob['top']:
                # 3. Check for Break of Structure on the LTF
                ltf_slice = ltf_data_full[ltf_data_full.index <= current_htf_candle.name]
                if not ltf_slice.empty and confirm_break_of_structure(ltf_slice, latest_ob['type']):
                    
                    # All conditions met! Open a new trade.
                    trade_type = 'BUY' if latest_ob['type'] == 'bullish' else 'SELL'
                    entry_price = current_htf_candle['close']
                    stop_loss = latest_ob['bottom'] if trade_type == 'BUY' else latest_ob['top']
                    take_profit = calculate_take_profit(entry_price, stop_loss, rr_ratio, trade_type)
                    
                    # Set up the active trade dictionary
                    active_trade = {
                        'type': trade_type,
                        'entry_price': entry_price,
                        'stop_loss': stop_loss,
                        'take_profit': take_profit,
                        'entry_date': current_htf_candle.name,
                        'entry_candle_time': current_htf_candle.name, # For LTF filtering
                        'risk_amount': balance * risk_per_trade,
                        'reward_amount': (balance * risk_per_trade) * rr_ratio,
                        'result': 'Active'
                    }

    # 3. Generate the Final Report
    print("\n\n--- 📊 Final Backtest Report ---")
    start_date = htf_data_full.index[0].date()
    end_date = htf_data_full.index[-1].date()
    print(f"Time Period: {start_date} to {end_date}")
    print(f"Symbol: {symbol} | Timeframe: {htf}")
    print("-------------------------------------------")
    print(f"Initial Balance: ${INITIAL_BALANCE:,.2f}")
    print(f"Ending Balance:  ${balance:,.2f}")
    pnl = balance - INITIAL_BALANCE
    print(f"Net P&L:         ${pnl:,.2f} ({(pnl/INITIAL_BALANCE)*100:.2f}%)")
    print("-------------------------------------------")
    
    total_trades = len(trades)
    winning_trades = len([t for t in trades if t['result'] == 'Win'])
    losing_trades = len([t for t in trades if t['result'] == 'Loss'])
    win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0
    
    print(f"Total Trades:    {total_trades}")
    print(f"Winning Trades:  {winning_trades}")
    print(f"Losing Trades:   {losing_trades}")
    print(f"Win Rate:        {win_rate:.2f}%")
    print("-------------------------------------------")

if __name__ == '__main__':
    run_backtest()