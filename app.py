import matplotlib
matplotlib.use("Agg")
import os
from flask import Flask, render_template, request, jsonify
from modules.data_fetcher import fetch_market_data
from modules.volatility_analyzer import calculate_volatility, analyze_trend
from modules.regime_detector import detect_regimes
from modules.decision_engine import generate_decision
from modules.visualizer import create_visualizations, create_backtest_chart
from modules.backtester import run_backtest


app = Flask(__name__)

# Ensure image directory exists
IMG_DIR = os.path.join('static', 'images')
os.makedirs(IMG_DIR, exist_ok=True)

@app.route('/')
def home():
    """Render the main page."""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    """API endpoint to analyze a stock symbol."""
    try:
        data = request.get_json()
        symbol = data.get('symbol', 'AAPL').upper()
        period = data.get('period', '6mo')

        # 1. Fetch Data
        stock_data = fetch_market_data(symbol, period)
        if stock_data is None:
            return jsonify({'error': f'Could not fetch data for {symbol}. Please check the symbol.'}), 400

        # 2. Calculate Volatility & Trends
        df_with_vol = calculate_volatility(stock_data)
        df_with_trend = analyze_trend(df_with_vol)

        # 3. Detect Regimes (K-Means)
        df_result, regime_stats = detect_regimes(df_with_trend)
        
        # 4. Run Backtest
        df_backtest, backtest_metrics = run_backtest(df_result)
        
        # 5. Generate Decision & Explanation
        decision_data = generate_decision(df_result, regime_stats, symbol)

        # 6. Generate Visualizations
        charts = create_visualizations(df_result, symbol, regime_stats, IMG_DIR)
        charts['backtest_chart'] = create_backtest_chart(df_backtest, symbol, IMG_DIR)

        # Prepare response
        response = {
            'symbol': symbol,
            'decision': decision_data['decision'],
            'risk_level': decision_data['risk_level'],
            'current_regime': decision_data['current_regime'],
            'trend': decision_data['trend'],
            'explanation': decision_data['explanation'],
            'statistics': regime_stats,
            'backtest': backtest_metrics,
            'charts': charts
        }

        return jsonify(response)

    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': 'An internal server error occurred.'}), 500



if __name__ == '__main__':
    app.run(debug=True)