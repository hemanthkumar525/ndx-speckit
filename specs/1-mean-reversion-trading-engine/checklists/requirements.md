# Requirements Checklist — Nasdaq Mean Reversion Trading Engine

## Functional Requirements

### FR-001: Market Data Source
The system SHALL retrieve daily market data using the Yahoo Finance API via the `yfinance` library with auto-adjusted prices enabled.

### FR-002: Timeframe
The system SHALL operate exclusively on daily (1d) timeframe data.

### FR-003: Input Configuration
The system SHALL accept the following inputs:
- Symbol (string, default: QQQ)
- Portfolio capital (float, positive)
- Risk per trade percentage (float, 0 < R ≤ 5%)

### FR-004: Indicator Calculations
The system SHALL compute the following indicators:
- 20-day rolling mean and standard deviation
- Z-score using the 20-day window
- RSI using a 14-period calculation
- 200-day Simple Moving Average
- 20-day rolling volatility (std of daily returns)
- 252-day rolling mean of volatility

### FR-005: Trend Filter
The system SHALL define trend as follows:
- Uptrend: Closing price > 200-day SMA
- Downtrend: Closing price < 200-day SMA
The slope of the moving average SHALL NOT be used.

### FR-006: Volatility Regime
The system SHALL define low volatility as:
- 20-day rolling volatility < 252-day rolling mean of volatility

### FR-007: Buy Signal Conditions
The system SHALL generate a BUY signal when ALL of the following are true:
- Z-score < -2
- RSI < 30
- Closing price > 200-day SMA
- Volatility is in the low-volatility regime

### FR-008: Sell Signal Conditions
The system SHALL generate a SELL signal when ALL of the following are true:
- Z-score > +2
- RSI > 70
- Closing price < 200-day SMA
- Volatility is in the low-volatility regime

### FR-009: Hold Condition
The system SHALL return HOLD when neither BUY nor SELL conditions are met.

---

## Risk & Position Management Requirements

### FR-010: Risk Model
The system SHALL use a fixed fractional risk model.

### FR-011: Risk Amount
Risk amount SHALL be calculated as:
