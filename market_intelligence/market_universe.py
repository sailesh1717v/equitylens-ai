from pathlib import Path
import pandas as pd

DEFAULT_UNIVERSE_PATH = Path("data/market/nse_equity_universe.csv")

def load_market_universe(file_path=DEFAULT_UNIVERSE_PATH):
    """
    Load and clean the NSE equity stock universe from CSV.
    Keeps regular EQ series stocks only.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"NSE universe file not found: {file_path}"
        )
    data = pd.read_csv(file_path)
    data.columns = data.columns.str.strip().str.upper()
    data = data.rename(columns={
        "NAME OF COMPANY": "NAME"
    })

    required_columns = {"SYMBOL", "NAME", "SERIES"}
    missing_columns = required_columns - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    data["SYMBOL"] = (
        data["SYMBOL"].astype(str).str.strip().str.upper()
    )

    data["NAME"] = (
        data["NAME"].astype(str).str.strip()
    )

    data["SERIES"] = (
        data["SERIES"].astype(str).str.strip().str.upper()
    )

    data = data[data["SERIES"] == "EQ"].copy()
    data = data[
        (data["SYMBOL"] != "")
        & (data["NAME"] != "")
        & (data["SYMBOL"] != "NAN")
    ]
    data = data.drop_duplicates(subset=["SYMBOL"])

    return (
        data[["SYMBOL", "NAME", "SERIES"]]
        .sort_values("SYMBOL")
        .reset_index(drop=True)
    )

def get_market_symbols(file_path=DEFAULT_UNIVERSE_PATH):
    """Return NSE symbols in Yahoo Finance format."""

    universe = load_market_universe(file_path)

    return [
        f"{symbol}.NS"
        for symbol in universe["SYMBOL"].tolist()
    ]


def get_universe_summary(file_path=DEFAULT_UNIVERSE_PATH):
    """Return a summary of the loaded NSE stock universe."""

    universe = load_market_universe(file_path)

    return {
        "total_stocks": len(universe),
        "series": "EQ",
        "source_file": str(file_path),
        "symbols": universe["SYMBOL"].tolist(),
    }