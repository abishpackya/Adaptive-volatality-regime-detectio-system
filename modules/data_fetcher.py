import yfinance as yf
import pandas as pd

def fetch_market_data(symbol, period='6mo'):
    """
    Fetches historical market data from Yahoo Finance.
    Includes User-Agent headers to prevent blocking.
    """
    try:
        # Create a ticker object
        ticker = yf.Ticker(symbol)
        
        # CRITICAL FIX: Define a User-Agent to bypass Yahoo's blocking
        # Yahoo Finance often blocks requests that don't look like a browser.
        user_agent_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Inject headers into the ticker's session
        # This is the most reliable way to fix the "Expecting value" error.
        ticker.session.headers.update(user_agent_headers)
        
        # Fetch history
        df = ticker.history(period=period)
        
        if df.empty:
            print(f"Error: No data returned for {symbol}")
            return None
        
        # Ensure standard column names
        df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
        return df
        
    except Exception as e:
        print(f"Data fetch error: {e}")
        return None