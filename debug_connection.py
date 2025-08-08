# debug_connection.py

import ccxt

def test_binance_connection():
    """
    A simple, isolated script to test the connection to Binance's API.
    """
    print("--- Starting Binance Connection Test ---")
    
    try:
        # 1. Initialize the exchange. This is where the /exchangeInfo call happens.
        print("Step 1: Initializing CCXT with Binance...")
        exchange = ccxt.binance({
            'enableRateLimit': True,
            # We can add a timeout to see if it's a speed issue
            'options': {
                'defaultType': 'spot',
            },
            'timeout': 30000, # 30 seconds
        })
        print("✅ CCXT initialization successful.")

        # 2. Attempt to fetch OHLCV data.
        print("\nStep 2: Attempting to fetch public market data for BTC/USDT...")
        symbol = 'BTC/USDT'
        timeframe = '1h'
        limit = 5
        
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        
        print(f"✅ Successfully fetched {len(ohlcv)} candles.")
        print("--- Connection Test Passed! ---")
        return True

    except ccxt.NetworkError as e:
        print("\n❌ CRITICAL ERROR: A Network Error occurred.")
        print("This means your computer could not contact the Binance servers.")
        print("Check your internet connection, firewall, or VPN settings.")
        print(f"Error Details: {e}")
    except ccxt.ExchangeError as e:
        print("\n❌ CRITICAL ERROR: The Exchange returned an error.")
        print("This could be due to an IP ban, maintenance, or other issues.")
        print(f"Error Details: {e}")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")
    
    print("\n--- Connection Test Failed! ---")
    return False

if __name__ == '__main__':
    test_binance_connection()