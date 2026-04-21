import pandas as pd
import numpy as np

def run_backtest(df):
    """
    Simulates trading based on the detected regimes.
    Returns performance metrics and equity curve data.
    """
    df = df.copy()
    
    # Trading Logic for Simulation:
    # Buy (Position=1): If Regime is Low (0) and Price > MA20 (Uptrend)
    # Sell (Position=0): If Regime is High (2) or Price < MA20
    
    df['Position'] = 0
    
    for i in range(1, len(df)):
        curr = df.iloc[i]
        prev_pos = df.iloc[i-1]['Position']
        
        # Buy Signal
        if curr['Regime'] == 0 and curr['Close'] > curr['MA20']:
            df.iloc[i, df.columns.get_loc('Position')] = 1
        # Sell Signal
        elif curr['Regime'] == 2 or curr['Close'] < curr['MA20']:
            df.iloc[i, df.columns.get_loc('Position')] = 0
        else:
            # Hold previous position
            df.iloc[i, df.columns.get_loc('Position')] = prev_pos

    # Calculate Returns
    df['Market_Returns'] = df['Close'].pct_change()
    df['Strategy_Returns'] = df['Market_Returns'] * df['Position'].shift(1) # Shift prevents look-ahead bias
    
    # Calculate Equity Curve (Starting with $10,000)
    initial_capital = 10000
    df['Equity_Curve'] = initial_capital * (1 + df['Strategy_Returns'].fillna(0)).cumprod()
    df['Buy_Hold_Equity'] = initial_capital * (1 + df['Market_Returns'].fillna(0)).cumprod()
    
    # Calculate Metrics
    final_equity = df['Equity_Curve'].iloc[-1]
    total_return = (final_equity - initial_capital) / initial_capital * 100
    
    final_bh_equity = df['Buy_Hold_Equity'].iloc[-1]
    bh_return = (final_bh_equity - initial_capital) / initial_capital * 100
    
    # Win Rate Calculation
    trade_starts = df[df['Position'].diff() == 1].index
    trade_ends = df[df['Position'].diff() == -1].index
    
    wins = 0
    total_trades = 0
    
    # Match buys to sells to calculate win rate
    for i in range(min(len(trade_starts), len(trade_ends))):
        buy_price = df.loc[trade_starts[i], 'Close']
        sell_price = df.loc[trade_ends[i], 'Close']
        if sell_price > buy_price:
            wins += 1
        total_trades += 1
        
    win_rate = (wins / total_trades * 100) if total_trades > 0 else 0
    
    metrics = {
        'strategy_return': round(total_return, 2),
        'buy_hold_return': round(bh_return, 2),
        'win_rate': round(win_rate, 2),
        'total_trades': total_trades
    }
    
    return df, metrics