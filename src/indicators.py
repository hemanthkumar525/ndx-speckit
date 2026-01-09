import numpy as np
import pandas as pd
import ta.momentum as momentum


def calculate_z_score(series: pd.Series, window: int = 20) -> pd.Series:
    """
    Calculates the Z-score for a given series.
    Args:
        series (pd.Series): The input series (e.g., 'Adjusted Close').
        window (int): The rolling window for mean and standard deviation.
    Returns:
        pd.Series: Z-score series.
    """
    rolling_mean = series.rolling(window=window).mean()
    rolling_std = series.rolling(window=window).std()
    # Handle division by zero for rolling_std
    z_score = (series - rolling_mean) / rolling_std.replace(0, np.nan)
    return z_score


def calculate_rsi(series: pd.Series, window: int = 14) -> pd.Series:
    """
    Calculates the Relative Strength Index (RSI).
    Args:
        series (pd.Series): The input series (e.g., 'Adjusted Close').
        window (int): The RSI window.
    Returns:
        pd.Series: RSI series.
    """
    return momentum.rsi(series, window=window, fillna=False)


def calculate_sma(series: pd.Series, window: int) -> pd.Series:
    """
    Calculates the Simple Moving Average (SMA).
    Args:
        series (pd.Series): The input series (e.g., 'Adjusted Close').
        window (int): The SMA window.
    Returns:
        pd.Series: SMA series.
    """
    return series.rolling(window=window).mean()


def calculate_rolling_volatility(series: pd.Series, window: int = 20) -> pd.Series:
    """
    Calculates the rolling volatility (standard deviation of daily returns).
    Args:
        series (pd.Series): The input series (e.g., 'Adjusted Close').
        window (int): The rolling window for volatility calculation.
    Returns:
        pd.Series: Rolling volatility series.
    """
    returns = series.pct_change()
    return returns.rolling(window=window).std(ddof=0) * np.sqrt(window)


def get_200d_trend(series: pd.Series) -> pd.Series:
    """
    Determines the 200-day trend based on price relative to 200-day SMA.
    Args:
        series (pd.Series): The input series (e.g., 'Adjusted Close').
    Returns:
        pd.Series: Series with 'uptrend', 'downtrend', or None.
    """
    series_np = series.to_numpy().flatten()  # Ensure 1D NumPy array
    sma_200d_np = calculate_sma(series, window=200).to_numpy().flatten()

    conditions = [
        series_np > sma_200d_np,
        series_np < sma_200d_np,
    ]
    choices = ["uptrend", "downtrend"]
    return pd.Series(np.select(conditions, choices, default=None), index=series.index, dtype=str)


def get_volatility_regime(
    series: pd.Series, window_vol: int = 20, window_mean: int = 252
) -> pd.Series:
    """
    Determines the volatility regime (low/high) based on rolling volatility vs. its long-term mean.
    Args:
        series (pd.Series): The input series (e.g., 'Adjusted Close').
        window_vol (int): The rolling window for short-term volatility.
        window_mean (int): The rolling window for the mean of volatility.
    Returns:
        pd.Series: Series with 'low' or 'high' volatility regime, or None.
    """
    rolling_vol = calculate_rolling_volatility(series, window=window_vol)
    mean_vol_252d = rolling_vol.rolling(window=window_mean).mean()

    rolling_vol_np = rolling_vol.to_numpy().flatten()
    mean_vol_252d_np = mean_vol_252d.to_numpy().flatten()

    conditions = [
        rolling_vol_np < mean_vol_252d_np,
        rolling_vol_np >= mean_vol_252d_np,
    ]
    choices = ["low", "high"]
    return pd.Series(np.select(conditions, choices, default=None), index=series.index, dtype=str)
