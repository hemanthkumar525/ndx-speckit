from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest

from src.data_fetcher import YFinanceFetcher
from src.strategy import TradingStrategy
from src.trading_engine import TradingEngine


@pytest.fixture
def mock_data_fetcher():
    fetcher = MagicMock(spec=YFinanceFetcher)
    # Create a DataFrame with enough data for indicators and a clear trend/volatility
    dates = pd.date_range(start="2022-01-01", periods=300)
    prices = np.linspace(100, 200, 300)  # Simulate an uptrend
    data = pd.DataFrame(
        {
            "Open": prices - 1,
            "High": prices + 1,
            "Low": prices - 2,
            "Adjusted Close": prices,
            "Volume": np.random.randint(100000, 10000000, 300),
        },
        index=dates,
    )
    # Ensure at least 252 days for volatility calculations to be possible
    if len(data) < 252:
        raise ValueError("Mock data is too short for indicator calculations.")

    fetcher.fetch_daily_data.return_value = data
    return fetcher


@pytest.fixture
def mock_strategy():
    strategy = MagicMock(spec=TradingStrategy)

    # Mock apply_filters to return data with expected columns
    def mock_apply_filters(data_input):
        data_input["SMA_200d"] = pd.Series(150.0, index=data_input.index)
        data_input["Trend"] = "uptrend"
        data_input["Volatility_20d"] = "low"
        data_input["RSI"] = pd.Series(20.0, index=data_input.index)
        data_input["Z_Score"] = pd.Series(-2.0, index=data_input.index)
        return data_input

    strategy.apply_filters.side_effect = mock_apply_filters

    # Mock generate_signal to return specific actions
    strategy.generate_signal.return_value = pd.Series("BUY", index=[pd.Timestamp.now()])
    return strategy


def test_trading_engine_init(mock_data_fetcher, mock_strategy):
    engine = TradingEngine("TEST", 10000.0, 1.0)
    assert engine.symbol == "TEST"
    assert engine.capital == 10000.0
    assert engine.risk_per_trade == 1.0
    assert isinstance(engine.data_fetcher, YFinanceFetcher)
    assert isinstance(engine.strategy, TradingStrategy)


def test_run_engine_no_data(mock_data_fetcher, mock_strategy):
    mock_data_fetcher.fetch_daily_data.return_value = pd.DataFrame()  # No data
    engine = TradingEngine("TEST", 10000.0, 1.0)
    engine.data_fetcher = mock_data_fetcher  # Inject mock
    engine.strategy = mock_strategy  # Inject mock
    decision = engine.run_engine("2023-01-01", "2023-12-31")
    assert decision["action"] == "HOLD"
    assert decision["shares"] == 0


def test_run_engine_buy_decision(mock_data_fetcher, mock_strategy):
    # Configure mock strategy to return BUY
    mock_strategy.generate_signal.return_value = pd.Series("BUY", index=[pd.Timestamp.now()])

    engine = TradingEngine("TEST", 10000.0, 1.0)
    engine.data_fetcher = mock_data_fetcher
    engine.strategy = mock_strategy

    decision = engine.run_engine("2022-01-01", "2023-12-31")
    assert decision["action"] == "BUY"
    assert decision["shares"] > 0  # Should calculate some shares
    assert decision["entry_price"] > 0
    assert decision["stop_loss_price"] > 0
    assert decision["risk_amount"] == engine.capital * (engine.risk_per_trade / 100.0)


def test_run_engine_sell_decision(mock_data_fetcher, mock_strategy):
    # Configure mock strategy to return SELL
    mock_strategy.generate_signal.return_value = pd.Series("SELL", index=[pd.Timestamp.now()])

    engine = TradingEngine("TEST", 10000.0, 1.0)
    engine.data_fetcher = mock_data_fetcher
    engine.strategy = mock_strategy

    decision = engine.run_engine("2022-01-01", "2023-12-31")
    assert decision["action"] == "SELL"
    assert decision["shares"] > 0  # Should calculate some shares
    assert decision["entry_price"] > 0
    assert decision["stop_loss_price"] > 0  # For sell, stop loss should be higher than entry
    assert decision["stop_loss_price"] > decision["entry_price"]
    assert decision["risk_amount"] == engine.capital * (engine.risk_per_trade / 100.0)


def test_run_engine_hold_decision(mock_data_fetcher, mock_strategy):
    # Configure mock strategy to return HOLD
    mock_strategy.generate_signal.return_value = pd.Series("HOLD", index=[pd.Timestamp.now()])

    engine = TradingEngine("TEST", 10000.0, 1.0)
    engine.data_fetcher = mock_data_fetcher
    engine.strategy = mock_strategy

    decision = engine.run_engine("2022-01-01", "2023-12-31")
    assert decision["action"] == "HOLD"
    assert decision["shares"] == 0
    assert decision["entry_price"] >= 0
    assert decision["stop_loss_price"] >= 0
    assert decision["risk_amount"] == engine.capital * (engine.risk_per_trade / 100.0)


def test_run_engine_stop_distance_zero_or_negative(mock_data_fetcher, mock_strategy):
    # Mock a scenario where stop_distance would be <= 0
    mock_strategy.generate_signal.return_value = pd.Series(
        "BUY", index=[pd.Timestamp.now()]
    )  # Initial BUY signal

    # Manipulate mock_data_fetcher's return value to cause low volatility
    # and thus small stop_distance
    dates = pd.date_range(start="2022-01-01", periods=300)
    # Very flat prices to ensure low volatility, resulting in stop_distance <= 0
    prices_flat = np.full(300, 100.0)  # Perfectly flat prices
    data_flat = pd.DataFrame(
        {
            "Open": prices_flat,
            "High": prices_flat,
            "Low": prices_flat,
            "Adjusted Close": prices_flat,
            "Volume": np.random.randint(100000, 10000000, 300),
        },
        index=dates,
    )
    mock_data_fetcher.fetch_daily_data.return_value = data_flat

    engine = TradingEngine("TEST", 10000.0, 1.0)
    engine.data_fetcher = mock_data_fetcher
    engine.strategy = mock_strategy

    decision = engine.run_engine("2022-01-01", "2023-12-31")
    assert decision["action"] == "HOLD"  # Should become HOLD due to small stop_distance
    assert decision["shares"] == 0


def test_run_engine_insufficient_capital(mock_data_fetcher, mock_strategy):
    # Test scenario where capital is too low to buy even 1 share
    mock_strategy.generate_signal.return_value = pd.Series("BUY", index=[pd.Timestamp.now()])

    # Ensure mock_data_fetcher returns data where entry price is high
    dates = pd.date_range(start="2022-01-01", periods=300)
    prices_high = np.linspace(10000, 10000.1, 300)  # High price
    data_high = pd.DataFrame(
        {
            "Open": prices_high,
            "High": prices_high + 1,
            "Low": prices_high - 1,
            "Adjusted Close": prices_high,
            "Volume": np.random.randint(100000, 10000000, 300),
        },
        index=dates,
    )
    mock_data_fetcher.fetch_daily_data.return_value = data_high

    # Small capital, high risk, high price -> shares should be 0 or become HOLD
    engine = TradingEngine("TEST", 100.0, 10.0)  # 100 capital, 10% risk = 10 risk amount
    engine.data_fetcher = mock_data_fetcher
    engine.strategy = mock_strategy

    decision = engine.run_engine("2022-01-01", "2023-12-31")
    assert decision["action"] == "HOLD"  # Should become HOLD if no shares can be traded
    assert decision["shares"] == 0


def test_run_engine_end_to_end_integration():
    """
    Tests a full end-to-end run of the engine with real data fetching (mocked dates).
    This is more of an integration test for the orchestration.
    """
    # We need to patch yfinance.download to prevent actual network calls during testing
    # or ensure we have network access and a symbol that works.
    # For true integration, this should hit real yfinance or a test fixture for it.
    # For now, let's mock the yfinance.download within this specific test.

    with patch("src.data_fetcher.YFinanceFetcher.fetch_daily_data") as mock_fetch_daily_data:
        dates = pd.date_range(start="2022-01-01", periods=300)
        prices = np.linspace(100, 105, 300)  # Simulate a slight uptrend
        mock_data = pd.DataFrame(
            {
                "Open": prices - 0.5,
                "High": prices + 0.5,
                "Low": prices - 1,
                "Adjusted Close": prices,  # yfinance returns 'Close', auto_adjust makes it adjusted                "Volume": np.random.randint(100000, 10000000, 300),
            },
            index=dates,
        )
        mock_fetch_daily_data.return_value = mock_data

        engine = TradingEngine("QQQ", 10000.0, 1.0)
        # For integration test, we're NOT mocking engine.data_fetcher
        # Instead, we mock the underlying yfinance.download

        # Use a date range that ensures enough data for indicators
        decision = engine.run_engine("2022-01-01", "2023-12-31")

        # Basic assertions to check if a decision was made and calculations performed
        assert decision["action"] in ["BUY", "SELL", "HOLD"]
        assert decision["risk_amount"] == 10000.0 * (1.0 / 100.0)  # Should be 100.0
        assert decision["entry_price"] > 0
