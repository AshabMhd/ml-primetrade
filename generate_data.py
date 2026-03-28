"""
generate_data.py - Script to generate the OHLCV data.csv (10,000 rows)
Run once: python generate_data.py
"""
import numpy as np
import pandas as pd

np.random.seed(0)  # fixed seed for reproducible dataset generation

n = 10000
open_prices = 100 + np.cumsum(np.random.randn(n) * 0.5)
high_prices = open_prices + np.abs(np.random.randn(n) * 0.3)
low_prices = open_prices - np.abs(np.random.randn(n) * 0.3)
close_prices = open_prices + np.random.randn(n) * 0.2
volume = np.random.randint(1000, 100000, size=n)

df = pd.DataFrame({
    "open": np.round(open_prices, 4),
    "high": np.round(high_prices, 4),
    "low": np.round(low_prices, 4),
    "close": np.round(close_prices, 4),
    "volume": volume,
})

df.to_csv("data.csv", index=False)
print(f"Generated data.csv with {len(df)} rows.")
