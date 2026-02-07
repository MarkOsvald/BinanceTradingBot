import logging

logger = logging.getLogger(__name__)


def calculate_sma(prices: list[float], period: int) -> float | None:
    """Calculate the Simple Moving Average for the most recent `period` prices.

    Args:
        prices: List of closing prices (oldest to newest).
        period: Number of data points to average.

    Returns:
        The SMA value as a float, or None if not enough data.
    """
    if len(prices) < period:
        logger.warning(
            "Not enough data to calculate SMA(%d): got %d prices.",
            period,
            len(prices),
        )
        return None
    return sum(prices[-period:]) / period


def check_signal(
    prices: list[float], short_period: int, long_period: int
) -> str | None:
    """Detect an SMA crossover signal.

    Requires at least `long_period + 1` prices so that both a current and
    previous SMA pair can be computed.

    Args:
        prices: List of closing prices (oldest to newest).
        short_period: Window size for the fast SMA.
        long_period: Window size for the slow SMA.

    Returns:
        "BUY"  if the short SMA just crossed above the long SMA,
        "SELL" if the short SMA just crossed below the long SMA,
        None   if there is no crossover or insufficient data.
    """
    if len(prices) < long_period + 1:
        logger.warning(
            "Not enough data for signal detection: need %d prices, got %d.",
            long_period + 1,
            len(prices),
        )
        return None

    # Current SMAs (using the full price list up to the latest candle)
    current_short_sma = calculate_sma(prices, short_period)
    current_long_sma = calculate_sma(prices, long_period)

    # Previous SMAs (exclude the latest candle)
    prev_prices = prices[:-1]
    prev_short_sma = calculate_sma(prev_prices, short_period)
    prev_long_sma = calculate_sma(prev_prices, long_period)

    if any(v is None for v in [current_short_sma, current_long_sma, prev_short_sma, prev_long_sma]):
        return None

    logger.info(
        "SMA(%d): %.2f -> %.2f | SMA(%d): %.2f -> %.2f",
        short_period,
        prev_short_sma,
        current_short_sma,
        long_period,
        prev_long_sma,
        current_long_sma,
    )

    # Bullish crossover: short SMA crosses above long SMA
    if prev_short_sma <= prev_long_sma and current_short_sma > current_long_sma:
        logger.info("BUY signal detected (bullish crossover).")
        return "BUY"

    # Bearish crossover: short SMA crosses below long SMA
    if prev_short_sma >= prev_long_sma and current_short_sma < current_long_sma:
        logger.info("SELL signal detected (bearish crossover).")
        return "SELL"

    return None
