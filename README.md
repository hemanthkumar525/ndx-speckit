# Nasdaq Mean-Reversion Trading Engine

## Overview

This project implements a mean-reversion trading decision engine for Nasdaq symbols. It takes specified inputs (symbol, portfolio capital, risk per trade), fetches daily market data, applies a strategy based on technical indicators (Z-score, RSI, trend, volatility filters), and outputs a trading action (BUY/SELL/HOLD) along with trade execution details.

## Features

- **Configurable Inputs**: Specify trading symbol (defaults to QQQ), portfolio capital, and risk percentage per trade.
- **Data Fetching**: Utilizes `yfinance` to fetch daily historical market data, with automatic adjustment for splits and dividends.
- **Technical Indicators**: Calculates 20-day Z-score, 14-day Relative Strength Index (RSI), 200-day Simple Moving Average (SMA) for trend filtering, and 20-day rolling volatility for regime filtering.
- **Trading Logic**: Generates BUY, SELL, or HOLD signals based on predefined conditions (oversold/overbought, trend, volatility regime).
- **Risk Management**: Incorporates checks for no leverage, prevents negative cash balances, and calculates stop-loss prices and share quantities based on fixed fractional risk.
- **Deterministic**: Ensures consistent outputs for identical inputs.

## Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/your-username/nasdaq-trading-engine.git
    cd nasdaq-trading-engine
    ```

2.  **Create and activate a Python virtual environment**:
    ```bash
    python -m venv .venv
    # On Windows:
    .venv\Scripts\activate
    # On macOS/Linux:
    source .venv/bin/activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -e .
    ```

## Usage

Run the trading engine from the command line:

```bash
.venv\Scripts\python.exe src/cli.py --capital <your_capital> --risk-per-trade <your_risk_percentage> [--symbol <your_symbol>]
```

**Example**:

```bash
.venv\Scripts\python.exe src/cli.py --capital 10000 --risk-per-trade 1.0 --symbol AAPL
```

This will output a trading decision with the action, shares, entry price, stop loss price, and risk amount.

## Project Structure

- `src/`: Contains the core logic of the trading engine.
    - `cli.py`: Command-line interface for running the engine.
    - `data_fetcher.py`: Handles fetching market data.
    - `indicators.py`: Implements technical indicator calculations.
    - `strategy.py`: Defines the trading strategy and decision logic.
    - `trading_engine.py`: Orchestrates the components and manages trade execution details.
- `tests/`: Contains unit tests for the modules.
- `pyproject.toml`: Project metadata and dependency management.

## Development

### Running Tests

Make sure your virtual environment is activated, then run:

```bash
.venv\Scripts\python.exe -m pytest tests/
```

### Linting and Formatting

This project uses `ruff` for linting and formatting, configured in `pyproject.toml`.

To run linting and formatting checks:

```bash
.venv\Scripts\python.exe -m ruff check .
.venv\Scripts\python.exe -m ruff format .
```

## License

[TODO: Add license information]


.venv\Scripts\python.exe src/cli.py --capital 10000 --risk-per-trade 1.0 --symbol QQQ 