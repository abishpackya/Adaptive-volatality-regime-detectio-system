def generate_decision(df, stats, symbol):
    """
    Generates trading signal based on regime and trend.
    """
    last_row = df.iloc[-1]
    
    # Determine Current Regime Name
    regime_map = {0: 'Low Volatility', 1: 'Medium Volatility', 2: 'High Volatility'}
    current_regime_id = int(last_row['Regime'])
    current_regime = regime_map[current_regime_id]
    
    # Determine Trend
    price = last_row['Close']
    ma20 = last_row['MA20']
    ma40 = last_row['MA40']
    
    if price > ma20 and ma20 > ma40:
        trend = 'Uptrend'
    elif price < ma20 and ma20 < ma40:
        trend = 'Downtrend'
    else:
        trend = 'Sideways'
    
    # Decision Logic Matrix
    decision = "HOLD"
    risk = "Medium"
    rationale = ""
    
    if current_regime_id == 0:  # Low Volatility
        risk = "Low"
        if trend == 'Uptrend':
            decision = "BUY"
            rationale = "Low volatility combined with an uptrend suggests stable market conditions with positive momentum. This is generally a favorable entry point."
        elif trend == 'Downtrend':
            decision = "HOLD"
            rationale = "While volatility is low, the price trend is downward. It may be wise to wait for trend reversal confirmation."
        else:
            decision = "HOLD"
            rationale = "Low volatility with sideways movement suggests consolidation. Wait for a breakout direction."
            
    elif current_regime_id == 2:  # High Volatility
        risk = "High"
        if trend == 'Downtrend':
            decision = "SELL"
            rationale = "High volatility in a downtrend indicates potential panic selling or high risk. Protective measures are advised."
        else:
            decision = "HOLD"
            rationale = "High volatility makes trend prediction difficult. Caution is advised. Suitable for swing trading only if risk is managed."
            
    else:  # Medium Volatility
        risk = "Medium"
        decision = "HOLD"
        rationale = "Market conditions are normal. Follow the broader market direction or wait for a clearer signal."
    
    # Generate explanation text
    vol_pct = (stats['current_volatility'] / stats['mean_volatility']) * 100 if stats['mean_volatility'] > 0 else 0
    
    explanation = (
        f"Analysis for {symbol}:\n\n"
        f"The market is currently in a **{current_regime}** regime with a **{trend}** price pattern. "
        f"Current volatility is {stats['current_volatility']:.4f}, which is {vol_pct:.1f}% of the mean volatility.\n\n"
        f"**{decision} Signal**: {rationale}"
    )
    
    return {
        'decision': decision,
        'risk_level': risk,
        'current_regime': current_regime,
        'trend': trend,
        'explanation': explanation
    }