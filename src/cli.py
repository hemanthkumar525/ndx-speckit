import argparse
from datetime import datetime, timedelta

from .trading_engine import TradingEngine


def parse_arguments():
    """
    Parses command-line arguments for the trading engine.
    """
    parser = argparse.ArgumentParser(description="Nasdaq Mean-Reversion Trading Decision Engine")

    parser.add_argument(
        "--symbol", type=str, default="QQQ", help="Trading symbol (e.g., QQQ). Defaults to QQQ."
    )
    parser.add_argument(
        "--capital", type=float, required=True, help="Portfolio capital available for trading."
    )
    parser.add_argument(
        "--risk-per-trade",
        type=float,
        required=True,
        help="Percentage of portfolio capital to risk per trade.",
    )

    args = parser.parse_args()

    if args.capital <= 0:
        parser.error("Portfolio capital must be a positive number.")
    if not (0 < args.risk_per_trade <= 100):
        parser.error("Risk per trade percentage must be between 0 (exclusive) and 100 (inclusive).")

    return args


if __name__ == "__main__":
    args = parse_arguments()
    engine = TradingEngine(args.symbol, args.capital, args.risk_per_trade)

    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")

    decision = engine.run_engine(start_date=start_date, end_date=end_date)
    print("\n--- Trading Decision ---")
    print(f"Action: {decision['action']}")
    print(f"Shares: {decision['shares']}")
    print(f"Entry Price: {decision['entry_price']:.2f}")
    print(f"Stop Loss Price: {decision['stop_loss_price']:.2f}")
    print(f"Risk Amount: {decision['risk_amount']:.2f}")
