ACCOUNT_BALANCE = 1000.00

def calculate_position_size(entry_price, stop_loss_price, account_balance, risk_percentage):
    risk_per_share = abs(entry_price - stop_loss_price)
    if risk_per_share == 0: return 0
    return (account_balance * risk_percentage) / risk_per_share

def calculate_take_profit(entry_price, stop_loss_price, rr_ratio, trade_type):
    risk_per_share = abs(entry_price - stop_loss_price)
    if trade_type == 'BUY': return entry_price + (risk_per_share * rr_ratio)
    return entry_price - (risk_per_share * rr_ratio)

def execute_trade(signal, config):
    if not signal: return "No valid signal to execute."
    risk_per_trade = config['risk_per_trade']
    take_profit_rr = config['take_profit_rr']
    symbol = config['symbol']
    position_size = calculate_position_size(signal['price'], signal['stop_loss'], ACCOUNT_BALANCE, risk_per_trade)
    take_profit_price = calculate_take_profit(signal['price'], signal['stop_loss'], take_profit_rr, signal['type'])
    message_parts = [
        "--- ✅ Simulated Trade Order ---",
        f"  Symbol: {symbol}",
        f"  Trade Type: {signal['type']}",
        f"  Entry Price: ${signal['price']:,.4f}",
        "------------------------------------",
        f"  Stop Loss: ${signal['stop_loss']:,.4f}",
        f"  Take Profit: ${take_profit_price:,.4f} (RR: {take_profit_rr}:1)",
        "------------------------------------",
        f"  Risk Amount: ${ACCOUNT_BALANCE * risk_per_trade:,.2f}",
        f"  Position Size: {position_size:.6f} {symbol.split('/')[0]}",
        f"  Order Value: ${(position_size * signal['price']):,.2f}",
        "------------------------------------"
    ]
    return "\n".join(message_parts)