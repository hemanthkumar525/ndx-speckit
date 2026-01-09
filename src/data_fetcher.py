import pandas as pd
import yfinance as yf


class YFinanceFetcher:
    """
    Handles fetching and abstracting market data from Yahoo Finance.
    """

    def fetch_daily_data(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Fetches daily historical market data for a given symbol.
        Uses auto-adjusted prices.

        Args:
            symbol (str): The stock symbol (e.g., 'QQQ').
            start_date (str): Start date in 'YYYY-MM-DD' format.
            end_date (str): End date in 'YYYY-MM-DD' format.

        Returns:
            pd.DataFrame: A DataFrame with daily market data, including 'Adj Close'.
                          Returns an empty DataFrame if data is not available.
        """
        try:
            # Fetch data with auto_adjust=True to get adjusted prices
            data = yf.download(symbol, start=start_date, end=end_date, auto_adjust=True)
            if not data.empty:
                # Ensure a clean DatetimeIndex
                data = data.reset_index()
                data["Date"] = pd.to_datetime(data["Date"])
                data = data.set_index("Date")

                # Rename 'Close' to 'Adjusted Close' for clarity,
                # as auto_adjust makes 'Close' the adjusted one
                data.rename(columns={"Close": "Adjusted Close"}, inplace=True)
                return data[["Open", "High", "Low", "Adjusted Close", "Volume"]]
            return pd.DataFrame()
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return pd.DataFrame()
