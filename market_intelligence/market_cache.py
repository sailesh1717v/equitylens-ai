from pathlib import Path
from datetime import datetime, timedelta, timezone
import pandas as pd

CACHE_DIR = Path("data/market/cache")
CACHE_TTL_HOURS = 24

def _get_cache_file(symbol):
    """Return a normalized cache file path for a stock symbol."""

    normalized_symbol = str(symbol).strip().upper().replace(".NS", "")

    if not normalized_symbol or "/" in normalized_symbol or "\\" in normalized_symbol:
        raise ValueError("Invalid stock symbol")

    return CACHE_DIR / f"{normalized_symbol}.csv"

def get_cached_history(symbol):
    """Load cached stock history if it exists and is still valid."""

    try:
        cache_file = _get_cache_file(symbol)
    except ValueError:
        return None

    if not cache_file.exists():
        return None

    modified_time = datetime.fromtimestamp(
        cache_file.stat().st_mtime,
        tz=timezone.utc,
    )

    if datetime.now(timezone.utc) - modified_time > timedelta(
        hours=CACHE_TTL_HOURS
    ):
        return None

    try:
        history = pd.read_csv(
            cache_file,
            index_col=0,
            parse_dates=True,
        )

        if history.empty or len(history.columns) == 0:
            return None

        if not isinstance(history.index, pd.DatetimeIndex):
            return None

        return history

    except (OSError, ValueError, pd.errors.ParserError):
        return None

def save_cached_history(symbol, history):
    """Save stock history safely using a temporary CSV file."""

    if history is None or history.empty:
        return

    try:
        cache_file = _get_cache_file(symbol)
    except ValueError:
        return

    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    temp_file = cache_file.with_suffix(".tmp")

    try:
        history.to_csv(temp_file)
        temp_file.replace(cache_file)

    except OSError:
        if temp_file.exists():
            temp_file.unlink()
        raise

def clear_market_cache():
    """Remove CSV market cache files."""

    if not CACHE_DIR.exists():
        return

    for cache_file in CACHE_DIR.glob("*.csv"):
        cache_file.unlink()
