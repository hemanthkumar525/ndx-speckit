# Data Model: Nasdaq Mean-Reversion Trading Engine

## Entities

### Symbol

*   **Description**: Represents the trading instrument (e.g., QQQ, SPY).
*   **Attributes**: 
    *   `ticker` (string, required): The trading symbol identifier.

### MarketData

*   **Description**: Daily OHLCV (Open, High, Low, Close, Volume) data, including auto-adjusted prices.
*   **Attributes**: 
    *   `date` (date, required)
    *   `open` (float, required)
    *   `high` (float, required)
    *   `low` (float, required)
    *   `close` (float, required)
    *   `volume` (integer, required)
    *   `adjusted_close` (float, required)

### TradingSignal

*   **Description**: Derived indicators used for decision making.
*   **Attributes**: 
    *   `symbol` (string, required)
    *   `date` (date, required)
    *   `z_score_20d` (float)
    *   `rsi_14d` (float)
    *   `trend_200d_sma` (string - e.g., "uptrend", "downtrend")
    *   `volatility_regime` (string - e.g., "low", "high")

### TradingDecision

*   **Description**: The output of the engine, including Action, Shares, Entry Price, Stop Loss, and Risk Amount.
*   **Attributes**: 
    *   `symbol` (string, required)
    *   `timestamp` (datetime, required)
    *   `action` (string - BUY/SELL/HOLD, required)
    *   `shares` (integer)
    *   `entry_price` (float)
    *   `stop_loss_price` (float)
    *   `risk_amount` (float)
    *   `portfolio_capital` (float)
    *   `risk_per_trade_percentage` (float)
