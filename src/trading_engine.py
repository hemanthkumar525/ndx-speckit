import logging

import numpy as np

from .data_fetcher import YFinanceFetcher
from .strategy import TradingStrategy

# Configure logging
logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s - %(message)s")


class TradingEngine:
    """
    Orchestrates data fetching, indicator calculation, strategy application, and trade execution.
    """

    def __init__(self, symbol: str, capital: float, risk_per_trade: float):
        self.symbol = symbol
        self.capital = capital
        self.risk_per_trade = risk_per_trade
        self.data_fetcher = YFinanceFetcher()
        self.strategy = TradingStrategy()
        logging.info(
            f"Initialized Trading Engine for symbol: {self.symbol}, "
            f"capital: {self.capital}, risk: {self.risk_per_trade}%"
        )

    def run_engine(self, start_date: str, end_date: str) -> dict:
        """
        Runs the trading engine to generate a trading decision.
        """
        logging.info(f"Running engine for {self.symbol} in period {start_date} to {end_date}")

        # Fetch data (FR-004)
        data = self.data_fetcher.fetch_daily_data(self.symbol, start_date, end_date)
        if data.empty:
            logging.warning(
                f"No data fetched for {self.symbol} in the period "
                f"{start_date} to {end_date}. Returning HOLD."
            )
            return {
                "action": "HOLD",
                "shares": 0,
                "entry_price": 0.0,
                "stop_loss_price": 0.0,
                "risk_amount": 0.0,
            }
        logging.info(f"Fetched {len(data)} daily data points for {self.symbol}.")
        logging.debug(f"Data index: {data.index}")
        logging.debug(f"Adjusted Close Series index: {data['Adjusted Close'].index}")

        # Apply strategy filters and calculate indicators (US4)
        processed_data = self.strategy.apply_filters(data.copy())
        if processed_data.empty or processed_data["Trend"].isnull().all():
            logging.warning("Insufficient data to calculate indicators or trend. Returning HOLD.")
            return {
                "action": "HOLD",
                "shares": 0,
                "entry_price": 0.0,
                "stop_loss_price": 0.0,
                "risk_amount": 0.0,
            }
        logging.info("Applied strategy filters and calculated indicators.")

        # Generate trading signal (US1, FR-009, FR-010, FR-011)
        latest_data = processed_data.iloc[[-1]]
        trading_action = self.strategy.generate_signal(latest_data).iloc[0]
        logging.info(f"Generated trading action: {trading_action}")

        shares = 0
        entry_price = (
            float(latest_data["Adjusted Close"].iloc[0])
            if "Adjusted Close" in latest_data.columns
            else 0.0
        )
        stop_loss_price = 0.0
        risk_amount = self.capital * (self.risk_per_trade / 100.0)

        if trading_action == "BUY" or trading_action == "SELL":
            current_price = latest_data["Adjusted Close"].iloc[0]
            if current_price > 0:
                full_returns = data["Adjusted Close"].pct_change()
                volatility_20d_for_stop = full_returns.rolling(window=20).std(ddof=0).iloc[
                    -1
                ] * np.sqrt(20)
                logging.debug(
                    f"Current Price: {current_price:.2f}, "
                    f"Volatility_20d for stop: {volatility_20d_for_stop:.4f}"
                )

                stop_distance = current_price * volatility_20d_for_stop * 2
                logging.debug(f"Calculated Stop Distance: {stop_distance:.2f}")

                if stop_distance <= 0:
                    logging.warning(
                        f"Stop distance ({stop_distance:.2f}) is not positive. "
                        "Changing action to HOLD."
                    )
                    trading_action = "HOLD"
                else:
                    if trading_action == "BUY":
                        stop_loss_price = current_price - stop_distance
                    elif trading_action == "SELL":
                        stop_loss_price = current_price + stop_distance
                    logging.info(f"Stop loss price calculated: {stop_loss_price:.2f}")

                    if stop_distance > 0:
                        shares = int((self.capital * (self.risk_per_trade / 100)) / stop_distance)
                        logging.debug(f"Initial shares calculated: {shares}")
                        if (shares * entry_price) > self.capital:
                            initial_shares = shares
                            shares = int(self.capital / entry_price)
                            if shares == 0:  # Check if even 1 share can be afforded
                                logging.warning(
                                    f"Not enough capital to trade even 1 share at "
                                    f"{entry_price:.2f}. Changing action to HOLD."
                                )
                                trading_action = "HOLD"
                            logging.info(
                                f"Reduced shares from {initial_shares} to {shares} "
                                "due to capital constraint."
                            )
                    else:
                        shares = 0
                        logging.warning("Stop distance not positive, shares set to 0.")
            else:
                logging.warning(
                    f"Current price is zero ({current_price:.2f}). Changing action to HOLD."
                )
                trading_action = "HOLD"

        final_decision = {
            "action": trading_action,
            "shares": shares,
            "entry_price": entry_price,
            "stop_loss_price": stop_loss_price,
            "risk_amount": risk_amount,
        }
        logging.info(f"Final decision: {final_decision}")
        return final_decision
