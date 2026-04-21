import pandas as pd
import numpy as np
import yfinance as yf

def calculate_volatility(df, window=20):
    df = df.copy()
    
    # 1. Daily Returns
    df['Returns'] = df['Close'].pct_change()
    
    # 2. Standard Volatility
    df['Volatility'] = df['Returns'].rolling(window=window).std()
    
    # 3. Smoothed Volatility
    df['Vol_Smoothed'] = df['Volatility'].rolling(window=10, min_periods=1).mean()
    
    # --- NEW: CALCULATE BETA (Market Correlation) ---
    # Fetch S&P 500 data for the same period
    try:
        spy = yf.Ticker("SPY").history(start=df.index[0], end=df.index[-1])
        if not spy.empty:
            df['Market_Returns'] = spy['Close'].pct_change().reindex(df.index, method='ffill')
            # Covariance between Stock and Market
            cov = df['Returns'].rolling(window=window).cov(df['Market_Returns'])
            # Variance of Market
            var = df['Market_Returns'].rolling(window=window).var()
            df['Beta'] = cov / var
        else:
            df['Beta'] = 1.0 # Default if data fails
    except:
        df['Beta'] = 1.0
    
    return df

def analyze_trend(df):
    df = df.copy()
    
    # Moving Averages
    df['MA20'] = df['Close'].rolling(window=20).mean()
    df['MA40'] = df['Close'].rolling(window=40).mean()
    
    # Momentum
    df['Momentum'] = df['Close'].pct_change(periods=10)
    
    # Drop NaNs
    df.dropna(inplace=True)
    
    return df