import numpy as np
import pandas as pd
import pytest as pyt

from src.strategy import TradingStrategy


@pyt.fixture
def sample_data():
    # Create a DataFrame with enough data for all indicators and filters
    dates = pd.date_range(start="2022-01-01", periods=300)
    data = pd.DataFrame(
        {
            "Adjusted Close": np.random.rand(300) * 100 + 50,
            "Open": np.random.rand(300) * 100 + 50,
            "High": np.random.rand(300) * 100 + 50,
            "Low": np.random.rand(300) * 100 + 50,
            "Volume": np.random.randint(100000, 10000000, 300),
        },
        index=dates,
    )
    # Introduce some clear trends and volatility for testing specific conditions
    data.loc["2022-01-01":"2022-03-31", "Adjusted Close"] = np.linspace(
        50, 100, data.loc["2022-01-01":"2022-03-31"].shape[0]
    )  # Uptrend
    data.loc["2022-04-01":"2022-06-30", "Adjusted Close"] = np.linspace(
        100, 50, data.loc["2022-04-01":"2022-06-30"].shape[0]
    )  # Downtrend
    data.loc["2022-07-01":"2022-09-30", "Adjusted Close"] = (
        75 + np.sin(np.linspace(0, 4 * np.pi, data.loc["2022-07-01":"2022-09-30"].shape[0])) * 5
    )  # Low volatility
    data.loc["2022-10-01":"2022-12-31", "Adjusted Close"] = (
        75 + np.sin(np.linspace(0, 4 * np.pi, data.loc["2022-10-01":"2022-12-31"].shape[0])) * 20
    )  # High volatility
    return data


def test_apply_filters_sma_trend(sample_data):
    strategy = TradingStrategy()
    processed_data = strategy.apply_filters(sample_data.copy())

    assert "SMA_200d" in processed_data.columns
    assert "Trend" in processed_data.columns
    # Verify some trend conditions
    assert (processed_data["Trend"] == "uptrend").any()
    assert (processed_data["Trend"] == "downtrend").any()


def test_apply_filters_volatility_regime(sample_data):
    strategy = TradingStrategy()
    processed_data = strategy.apply_filters(sample_data.copy())

    assert "Volatility_20d", "Volatility_252d_Mean" in processed_data.columns
    assert (processed_data["Volatility_20d"] == "low").any()
    assert (processed_data["Volatility_20d"] == "high").any()


def test_apply_filters_rsi(sample_data):
    strategy = TradingStrategy()
    processed_data = strategy.apply_filters(sample_data.copy())

    assert "RSI" in processed_data.columns
    assert processed_data["RSI"].notna().any()  # Ensure RSI is calculated for some values


def test_apply_filters_z_score(sample_data):
    strategy = TradingStrategy()
    processed_data = strategy.apply_filters(sample_data.copy())

    assert "Z_Score" in processed_data.columns
    assert processed_data["Z_Score"].notna().any()  # Ensure Z-Score is calculated for some values


def test_generate_signal_buy_condition(sample_data):
    strategy = TradingStrategy()
    data = strategy.apply_filters(sample_data.copy())

    # Force oversold, uptrend, low volatility conditions at the last bar
    last_idx = data.index[-1]
    data.loc[last_idx, "RSI"] = strategy.RSI_OVERSOLD - 5  # Force oversold
    data.loc[last_idx, "Z_Score"] = strategy.Z_SCORE_OVERSOLD - 0.5  # Force oversold
    data.loc[last_idx, "Trend"] = "uptrend"
    data.loc[last_idx, "Volatility_20d"] = "low"

    signals = strategy.generate_signal(data.iloc[-1:])
    assert signals.iloc[0] == "BUY"


def test_generate_signal_sell_condition(sample_data):
    strategy = TradingStrategy()
    data = strategy.apply_filters(sample_data.copy())

    # Force overbought, downtrend, low volatility conditions at the last bar
    last_idx = data.index[-1]
    data.loc[last_idx, "RSI"] = strategy.RSI_OVERBOUGHT + 5  # Force overbought
    data.loc[last_idx, "Z_Score"] = strategy.Z_SCORE_OVERBOUGHT + 0.5  # Force overbought
    data.loc[last_idx, "Trend"] = "downtrend"
    data.loc[last_idx, "Volatility_20d"] = "low"

    signals = strategy.generate_signal(data.iloc[-1:])
    assert signals.iloc[0] == "SELL"


def test_generate_signal_hold_condition(sample_data):
    strategy = TradingStrategy()
    data = strategy.apply_filters(sample_data.copy())

    # Force neutral conditions at the last bar
    last_idx = data.index[-1]
    data.loc[last_idx, "RSI"] = (strategy.RSI_OVERSOLD + strategy.RSI_OVERBOUGHT) / 2  # Neutral RSI
    data.loc[last_idx, "Z_Score"] = 0.0  # Neutral Z-Score
    data.loc[last_idx, "Trend"] = "uptrend"  # Does not meet full BUY/SELL criteria
    data.loc[last_idx, "Volatility_20d"] = "high"  # High volatility, preventing BUY/SELL

    signals = strategy.generate_signal(data.iloc[-1:])
    assert signals.iloc[0] == "HOLD"
