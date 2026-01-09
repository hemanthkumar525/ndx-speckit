import pandas as pd

from src.indicators import (
    calculate_rsi,
    calculate_sma,
    calculate_z_score,
    get_200d_trend,
    get_volatility_regime,
)


class TradingStrategy:
    """
    Implements the core trading rules and decision logic.
    """

    def __init__(self):
        # Define specific thresholds for oversold/overbought conditions
        self.RSI_OVERSOLD = 30
        self.RSI_OVERBOUGHT = 70
        self.Z_SCORE_OVERSOLD = -1.5
        self.Z_SCORE_OVERBOUGHT = 1.5

    def apply_filters(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Applies all strategy filters and calculates indicators.
        Args:
            data (pd.DataFrame): DataFrame with 'Adjusted Close' prices.
        Returns:
            pd.DataFrame: Original data with added indicator and filter columns.
        """
        if data.empty or "Adjusted Close" not in data.columns:
            return pd.DataFrame()

        adjusted_close_1d = data["Adjusted Close"].to_numpy().flatten()
        adjusted_close_series = pd.Series(adjusted_close_1d, index=data.index)

        data["SMA_200d"] = calculate_sma(adjusted_close_series, window=200)
        data["Trend"] = get_200d_trend(adjusted_close_series)

        data["Volatility_20d"] = get_volatility_regime(
            adjusted_close_series, window_vol=20, window_mean=252
        )

        data["RSI"] = calculate_rsi(adjusted_close_series, window=14)
        data["Z_Score"] = calculate_z_score(adjusted_close_series, window=20)

        return data

    def generate_signal(self, data: pd.DataFrame) -> pd.Series:
        """
        Generates a BUY, SELL, or HOLD signal based on applied filters and thresholds.
        Args:
            data (pd.DataFrame): DataFrame with indicator and filter columns.
        Returns:
            pd.Series: Series of trading signals.
        """
        signals = pd.Series("HOLD", index=data.index)

        # BUY conditions (FR-009)
        buy_condition = (
            (
                (data["RSI"] < self.RSI_OVERSOLD)
                | (data["Z_Score"] < self.Z_SCORE_OVERSOLD)  # Oversold
            )
            & (data["Trend"] == "uptrend")
            & (data["Volatility_20d"] == "low")
        )
        signals[buy_condition] = "BUY"

        # SELL conditions (FR-010)
        sell_condition = (
            (
                (data["RSI"] > self.RSI_OVERBOUGHT)
                | (data["Z_Score"] > self.Z_SCORE_OVERBOUGHT)  # Overbought
            )
            & (data["Trend"] == "downtrend")
            & (data["Volatility_20d"] == "low")
        )
        signals[sell_condition] = "SELL"

        return signals
