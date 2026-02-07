import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

import config

logger = logging.getLogger(__name__)


class BinanceTrader:
    """Wrapper around the python-binance Client for Binance Spot Testnet."""

    def __init__(self):
        """Initialize the Binance client connected to the Spot Testnet."""
        self.client = Client(
            api_key=config.API_KEY,
            api_secret=config.API_SECRET,
            testnet=True,
        )
        logger.info("Binance Testnet client initialized.")

    def get_historical_klines(self, limit: int) -> list[float]:
        """Fetch recent closing prices for the configured symbol.

        Args:
            limit: Number of candlesticks to retrieve.

        Returns:
            A list of closing prices as floats, ordered oldest to newest.
        """
        try:
            klines = self.client.get_klines(
                symbol=config.SYMBOL,
                interval=config.KLINE_INTERVAL,
                limit=limit,
            )
            # Each kline is a list; index 4 is the closing price
            closing_prices = [float(kline[4]) for kline in klines]
            logger.debug(
                "Fetched %d closing prices for %s.", len(closing_prices), config.SYMBOL
            )
            return closing_prices
        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error("Failed to fetch klines: %s", e)
            return []

    def get_account_balance(self, asset: str) -> float:
        """Get the free (available) balance for a specific asset.

        Args:
            asset: The asset symbol, e.g. 'BTC' or 'USDT'.

        Returns:
            The available balance as a float, or 0.0 on error.
        """
        try:
            balance_info = self.client.get_asset_balance(asset=asset)
            if balance_info is None:
                logger.warning("No balance info returned for %s.", asset)
                return 0.0
            free_balance = float(balance_info["free"])
            logger.debug("%s available balance: %s", asset, free_balance)
            return free_balance
        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error("Failed to get %s balance: %s", asset, e)
            return 0.0

    def place_buy_order(self, quantity: float) -> dict | None:
        """Place a market buy order.

        Args:
            quantity: Amount of the base asset to buy.

        Returns:
            The order response dict on success, or None on failure.
        """
        try:
            order = self.client.order_market_buy(
                symbol=config.SYMBOL,
                quantity=quantity,
            )
            logger.info(
                "BUY order placed: %s %s @ market price. Order ID: %s",
                quantity,
                config.SYMBOL,
                order["orderId"],
            )
            return order
        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error("Failed to place BUY order: %s", e)
            return None

    def place_sell_order(self, quantity: float) -> dict | None:
        """Place a market sell order.

        Args:
            quantity: Amount of the base asset to sell.

        Returns:
            The order response dict on success, or None on failure.
        """
        try:
            order = self.client.order_market_sell(
                symbol=config.SYMBOL,
                quantity=quantity,
            )
            logger.info(
                "SELL order placed: %s %s @ market price. Order ID: %s",
                quantity,
                config.SYMBOL,
                order["orderId"],
            )
            return order
        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error("Failed to place SELL order: %s", e)
            return None
