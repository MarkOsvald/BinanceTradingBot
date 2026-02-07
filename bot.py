import logging
import sys
import time

import config
from strategy import check_signal
from trader import BinanceTrader

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("bot")


def run_bot() -> None:
    """Main loop for the SMA crossover trading bot."""

    # --- Pre-flight checks ---
    if not config.API_KEY or not config.API_SECRET:
        logger.error(
            "API keys not set. Copy .env.example to .env and fill in your "
            "Binance Testnet API key and secret."
        )
        sys.exit(1)

    trader = BinanceTrader()

    # We need at least SMA_LONG_PERIOD + 1 candles to detect a crossover,
    # but request a couple extra for safety.
    kline_limit = config.SMA_LONG_PERIOD + 2

    logger.info("=" * 60)
    logger.info("Binance SMA Crossover Bot started")
    logger.info("Symbol:        %s", config.SYMBOL)
    logger.info("Interval:      %s", config.KLINE_INTERVAL)
    logger.info("SMA Short:     %d", config.SMA_SHORT_PERIOD)
    logger.info("SMA Long:      %d", config.SMA_LONG_PERIOD)
    logger.info("Trade Qty:     %s", config.TRADE_QUANTITY)
    logger.info("Check every:   %d seconds", config.CHECK_INTERVAL)
    logger.info("=" * 60)

    while True:
        try:
            # 1. Fetch closing prices
            prices = trader.get_historical_klines(limit=kline_limit)
            if not prices:
                logger.warning("No price data received. Retrying next cycle.")
                time.sleep(config.CHECK_INTERVAL)
                continue

            current_price = prices[-1]
            logger.info("Current %s price: %.2f", config.SYMBOL, current_price)

            # 2. Check for crossover signal
            signal = check_signal(
                prices,
                short_period=config.SMA_SHORT_PERIOD,
                long_period=config.SMA_LONG_PERIOD,
            )

            # 3. Act on the signal
            if signal == "BUY":
                usdt_balance = trader.get_account_balance("USDT")
                cost_estimate = current_price * config.TRADE_QUANTITY
                if usdt_balance >= cost_estimate:
                    trader.place_buy_order(config.TRADE_QUANTITY)
                else:
                    logger.warning(
                        "Insufficient USDT balance (%.2f) to buy %.4f %s (~%.2f USDT).",
                        usdt_balance,
                        config.TRADE_QUANTITY,
                        config.SYMBOL,
                        cost_estimate,
                    )

            elif signal == "SELL":
                btc_balance = trader.get_account_balance("BTC")
                if btc_balance >= config.TRADE_QUANTITY:
                    trader.place_sell_order(config.TRADE_QUANTITY)
                else:
                    logger.warning(
                        "Insufficient BTC balance (%.6f) to sell %.4f.",
                        btc_balance,
                        config.TRADE_QUANTITY,
                    )

            else:
                logger.info("No signal. Waiting for next cycle.")

        except KeyboardInterrupt:
            raise  # Let the outer handler deal with graceful shutdown
        except Exception:
            logger.exception("Unexpected error during bot cycle.")

        # Wait for the next cycle
        time.sleep(config.CHECK_INTERVAL)


if __name__ == "__main__":
    try:
        run_bot()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user (Ctrl+C). Goodbye!")
        sys.exit(0)
