import json
from pathlib import Path

WATCHLIST_FILE = Path("data/watchlist.json")

def load_watchlist():
    WATCHLIST_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not WATCHLIST_FILE.exists():
        return []

    try:
        with WATCHLIST_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []

def save_watchlist(symbols):
    WATCHLIST_FILE.parent.mkdir(parents=True, exist_ok=True)

    with WATCHLIST_FILE.open("w", encoding="utf-8") as file:
        json.dump(symbols, file, indent=4)

def add_company(symbol):
    symbol = symbol.strip().upper()

    if not symbol:
        return False

    watchlist = load_watchlist()

    if symbol in watchlist:
        return False

    watchlist.append(symbol)
    save_watchlist(watchlist)
    return True

def remove_company(symbol):
    symbol = symbol.strip().upper()
    watchlist = load_watchlist()

    if symbol not in watchlist:
        return False

    watchlist.remove(symbol)
    save_watchlist(watchlist)
    return True