import warnings
warnings.filterwarnings("ignore")

import matplotlib.pyplot as plt
import os
import pandas as pd
import numpy as np
import yfinance as yf

def create_visualizations(df, symbol, stats, save_dir):
    """
    Generates professional, industrial-grade charts with clear legends.
    """
    # Define professional color palette
    colors = {
        'bg': '#131722',
        'grid': '#1e222d',
        'text': '#d1d4dc',
        'up': '#089981',
        'down': '#f23645',
        'ma1': '#f7931a',
        'ma2': '#2962ff',
        'vol': 'rgba(98, 110, 129, 0.5)'
    }

    plt.style.use('dark_background')
    
    # --- Chart 1: Price, MAs & Volume ---
    fig1, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 6), 
                                     gridspec_kw={'height_ratios': [3, 1]},
                                     sharex=True)
    fig1.patch.set_facecolor(colors['bg'])
    
    # Subplot 1: Price
    ax1.set_facecolor(colors['bg'])
    ax1.plot(df.index, df['Close'], color=colors['text'], linewidth=1.5, label='Price')
    ax1.plot(df.index, df['MA20'], color=colors['ma1'], linewidth=1, linestyle='--', label='MA20')
    ax1.plot(df.index, df['MA40'], color=colors['ma2'], linewidth=1, linestyle='--', label='MA40')
    
    ax1.legend(facecolor=colors['bg'], edgecolor=colors['grid'], labelcolor=colors['text'], loc='upper left')
    ax1.set_title(f'{symbol} Price Action', color=colors['text'], loc='left', fontsize=12, fontweight='bold')
    ax1.grid(True, color=colors['grid'], linewidth=0.5, alpha=0.5)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    ax1.spines['left'].set_color(colors['grid'])
    ax1.tick_params(colors=colors['text'])

    # Subplot 2: Volume
    ax2.set_facecolor(colors['bg'])
    # Color volume bars based on price movement
    vol_colors = [colors['up'] if df['Close'].iloc[i] >= df['Open'].iloc[i] else colors['down'] for i in range(len(df))]
    ax2.bar(df.index, df['Volume'], color=vol_colors, width=0.8, alpha=0.5)
    
    ax2.grid(True, color=colors['grid'], linewidth=0.5, alpha=0.5)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.spines['left'].set_color(colors['grid'])
    ax2.tick_params(colors=colors['text'])
    ax2.set_ylabel('Vol', color=colors['text'], fontsize=8)

    price_path = os.path.join(save_dir, 'price_chart.png')
    plt.tight_layout()
    fig1.savefig(price_path, facecolor=fig1.get_facecolor(), dpi=100)
    plt.close(fig1)
    
    # --- Chart 2: Volatility Regimes (FIXED LEGEND) ---
    fig2, ax = plt.subplots(figsize=(12, 3))
    fig2.patch.set_facecolor(colors['bg'])
    ax.set_facecolor(colors['bg'])
    
    # Plot Volatility Line
    ax.plot(df.index, df['Volatility'], color='gray', linewidth=1, alpha=0.5, label='Volatility')
    
    # Define colors and labels manually for clarity
    regime_map = {0: 'Low Volatility', 1: 'Medium Volatility', 2: 'High Volatility'}
    regime_colors = {0: colors['up'], 1: colors['ma1'], 2: colors['down']}
    
    # Plot each regime separately to create correct legend handles
    for regime_id in [0, 1, 2]:
        mask = df['Regime'] == regime_id
        ax.scatter(df.index[mask], df['Volatility'][mask], 
                   color=regime_colors[regime_id], 
                   label=regime_map[regime_id], 
                   s=10, alpha=0.8)
    
    ax.set_title('Volatility Regime Detection', color=colors['text'], loc='left', fontsize=12, fontweight='bold')
    
    # Add the explicit legend
    ax.legend(facecolor=colors['bg'], edgecolor=colors['grid'], labelcolor=colors['text'], loc='upper left')
    
    ax.grid(True, color=colors['grid'], linewidth=0.5, alpha=0.5)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(colors['grid'])
    ax.tick_params(colors=colors['text'])
    
    vol_path = os.path.join(save_dir, 'volatility_chart.png')
    plt.tight_layout()
    fig2.savefig(vol_path, facecolor=fig2.get_facecolor(), dpi=100)
    plt.close(fig2)
    
    # --- Chart 3: Distribution Pie ---
    fig3, ax3 = plt.subplots(figsize=(4, 4))
    fig3.patch.set_facecolor(colors['bg'])
    
    dist = stats['regime_distribution']
    pie_vals = [dist.get(0, 0), dist.get(1, 0), dist.get(2, 0)]
    pie_colors = [colors['up'], colors['ma1'], colors['down']]
    
    wedges, texts, autotexts = ax3.pie(pie_vals, colors=pie_colors, autopct='%1.1f%%', startangle=90, pctdistance=0.85)
    
    plt.setp(autotexts, color="black", fontweight='bold', fontsize=10)
    
    centre_circle = plt.Circle((0, 0), 0.70, fc=colors['bg'])
    ax3.add_patch(centre_circle)
    
    ax3.set_title('Regime Distribution', color=colors['text'], loc='center', fontsize=12, fontweight='bold')
    
    # Add legend to pie chart
    ax3.legend(wedges, ['Low', 'Medium', 'High'], title="Regimes", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1), facecolor=colors['bg'], edgecolor=colors['grid'], labelcolor=colors['text'])

    pie_path = os.path.join(save_dir, 'distribution_chart.png')
    fig3.savefig(pie_path, facecolor=fig3.get_facecolor(), dpi=100, bbox_inches='tight')
    plt.close(fig3)
    
    return {
        'price_chart': '/' + price_path.replace('\\', '/'),
        'volatility_chart': '/' + vol_path.replace('\\', '/'),
        'distribution_chart': '/' + pie_path.replace('\\', '/')
    }

def create_backtest_chart(df, symbol, save_dir):
    """Generates the Equity Curve chart with SPY Benchmark & Forecast."""
    colors = {
        'bg': '#131722', 'grid': '#1e222d', 'text': '#d1d4dc',
        'strat': '#2962ff', 'hold': '#787b86', 'spy': '#f23645', 'mc': 'white'
    }
    
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(12, 4))
    fig.patch.set_facecolor(colors['bg'])
    ax.set_facecolor(colors['bg'])
    
    # Plot Strategy
    ax.plot(df.index, df['Equity_Curve'], label='Strategy', color=colors['strat'], linewidth=2)
    
    # --- NEW: Monte Carlo Simulation (Forecast) ---
    last_price = df['Equity_Curve'].iloc[-1]
    returns = df['Strategy_Returns'].dropna()
    
    # Simulate 20 possible future paths (30 days ahead)
    for i in range(20):
        future_steps = np.random.choice(returns, size=30) + 1
        future_path = last_price * np.cumprod(future_steps)
        future_dates = pd.date_range(start=df.index[-1], periods=31)[1:]
        ax.plot(future_dates, future_path, color=colors['mc'], alpha=0.1, linewidth=1)
    
    # Plot Buy & Hold
    ax.plot(df.index, df['Buy_Hold_Equity'], label='Buy & Hold', color=colors['hold'], linewidth=1.5, linestyle='--')
    
    # --- NEW: SPY Benchmark ---
    try:
        spy = yf.Ticker("SPY").history(start=df.index[0], end=df.index[-1])
        if not spy.empty:
            spy_rets = spy['Close'].pct_change().fillna(0)
            spy_equity = 10000 * (1 + spy_rets).cumprod()
            spy_equity = spy_equity.reindex(df.index, method='ffill')
            ax.plot(spy_equity.index, spy_equity, label='S&P 500 (SPY)', color=colors['spy'], linewidth=1, linestyle=':')
    except:
        pass
    
    ax.set_title(f'{symbol} Backtest Performance', color=colors['text'], loc='left', fontsize=12, fontweight='bold')
    ax.legend(facecolor=colors['bg'], edgecolor=colors['grid'], labelcolor=colors['text'], loc='upper left')
    ax.grid(True, color=colors['grid'], linewidth=0.5, alpha=0.5)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(colors['grid'])
    ax.tick_params(colors=colors['text'])
    
    path = os.path.join(save_dir, 'backtest_chart.png')
    plt.tight_layout()
    fig.savefig(path, facecolor=fig.get_facecolor(), dpi=100)
    plt.close(fig)
    
    return '/' + path.replace('\\', '/')