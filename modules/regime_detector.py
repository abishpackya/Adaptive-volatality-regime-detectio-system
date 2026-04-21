import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import MinMaxScaler

def detect_regimes(df):
    """
    Uses Gaussian Mixture Models (GMM) for higher accuracy detection.
    Calculates 'Confidence Score' (0-100) instead of Silhouette.
    """
    df = df.copy()
    
    # 1. Prepare Data
    # Use Vol_Smoothed for cleaner clustering
    vol_data = df['Vol_Smoothed'].values.reshape(-1, 1)
    
    # 2. Scaling (0 to 1 range)
    scaler = MinMaxScaler()
    vol_scaled = scaler.fit_transform(vol_data)
    
    # 3. Gaussian Mixture Model (GMM)
    # GMM is probabilistic. It calculates the PROBABILITY of being in a regime.
    gmm = GaussianMixture(n_components=3, random_state=42, n_init=10, covariance_type='full')
    gmm.fit(vol_scaled)
    
    # Get probabilities (soft assignment)
    probs = gmm.predict_proba(vol_scaled)
    
    # Get hard labels (the regime with highest probability)
    labels = gmm.predict(vol_scaled)
    
    # 4. Map Labels (0: Low, 1: Med, 2: High)
    # We identify which cluster corresponds to which label by checking their means
    df['Temp_Regime'] = labels
    cluster_means = df.groupby('Temp_Regime')['Vol_Smoothed'].mean()
    sorted_indices = cluster_means.sort_values().index # Low to High
    
    label_mapping = {old: new for new, old in enumerate(sorted_indices)}
    df['Regime'] = df['Temp_Regime'].map(label_mapping)
    df.drop('Temp_Regime', axis=1, inplace=True)
    
    # 5. Calculate "Accuracy" as Confidence Score
    # We take the average of the highest probabilities across all data points.
    # If the model is 95% sure about its decisions on average, Accuracy = 95.
    max_probs = probs.max(axis=1)
    confidence_score = np.mean(max_probs) * 100
    
    # Round to whole number
    accuracy_whole = int(round(confidence_score, 0))
    
    # 6. Statistics
    # Inverse transform means to get real volatility values
    real_means = scaler.inverse_transform(gmm.means_)
    # Sort means to match labels 0, 1, 2
    sorted_means = [real_means[i] for i in np.argsort(gmm.means_.flatten())]
    
    regime_stats = {
        'current_volatility': float(df['Volatility'].iloc[-1]),
        'mean_volatility': float(df['Volatility'].mean()),
        'cluster_centers': [float(m[0]) for m in sorted_means],
        'regime_distribution': df['Regime'].value_counts(normalize=True).to_dict(),
        'silhouette_score': accuracy_whole # This now returns 0-100
    }
    
    return df, regime_stats