document.getElementById('analyzeForm').addEventListener('submit', function(e) {
    e.preventDefault();
    analyzeMarket();
});

function analyzeMarket() {
    const symbol = document.getElementById('symbol').value;
    const period = document.getElementById('period').value;
    const loader = document.getElementById('loader');
    const results = document.getElementById('resultSection');
    const errorBox = document.getElementById('errorBox');

    // UI Reset
    loader.style.display = 'flex';
    results.style.display = 'none';
    errorBox.textContent = '';

    const data = { symbol: symbol, period: period };

    fetch('/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(data => {
        loader.style.display = 'none';

        if (data.error) {
            errorBox.textContent = data.error;
            return;
        }

        // Header
        document.getElementById('symbolTitle').textContent = data.symbol;
        
        const badge = document.getElementById('decisionBadge');
        badge.textContent = data.decision;
        badge.className = 'decision-tag ' + data.decision.toLowerCase();

        // Metrics
        document.getElementById('trendValue').textContent = data.trend;
        document.getElementById('regimeValue').textContent = data.current_regime;
        document.getElementById('volValue').textContent = data.statistics.current_volatility.toFixed(4);
        
        // Updated Accuracy Logic
        const score = data.statistics.silhouette_score; // Now returns 0-100
        const accElem = document.getElementById('modelAccuracy');
        
        // Append % sign
        accElem.textContent = score + '%';
        
        // Color coding based on percentage
        if (score >= 85) accElem.style.color = 'var(--green)';
        else if (score >= 70) accElem.style.color = 'var(--yellow)';
        else accElem.style.color = 'var(--red)';

        // Backtest
        const stratReturn = data.backtest.strategy_return;
        const stratElem = document.getElementById('stratReturn');
        stratElem.textContent = (stratReturn >= 0 ? '+' : '') + stratReturn.toFixed(2) + '%';
        stratElem.style.color = stratReturn >= 0 ? 'var(--green)' : 'var(--red)';
        
        document.getElementById('winRate').textContent = data.backtest.win_rate.toFixed(1) + '%';

        // Text
        document.getElementById('explanationText').textContent = data.explanation;

        // Charts
        document.getElementById('priceChart').src = data.charts.price_chart + '?t=' + new Date().getTime();
        document.getElementById('volChart').src = data.charts.volatility_chart + '?t=' + new Date().getTime();
        document.getElementById('distChart').src = data.charts.distribution_chart + '?t=' + new Date().getTime();
        document.getElementById('backtestChart').src = data.charts.backtest_chart + '?t=' + new Date().getTime();

        // Show
        results.style.display = 'block';
    })
    .catch(error => {
        loader.style.display = 'none';
        errorBox.textContent = 'Connection error.';
        console.error('Error:', error);
    });
}

