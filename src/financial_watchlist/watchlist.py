
import pandas as pd

from pathlib import Path

from financial_watchlist.config import FILE_INPUT

COLUMNS = ["Ticker", "Nome"]


def load_watchlist(path: Path = FILE_INPUT) -> pd.DataFrame:
    """
    Carica la Watchlist da CSV.

    Se il file non esiste, restituisce una Watchlist vuota.
    """

    path = Path(path)

    if not path.exists():
        return pd.DataFrame(columns=COLUMNS)

    data = pd.read_csv(path, dtype=str).fillna("")

    if "Ticker" not in data.columns:
        raise ValueError("Il CSV deve contenere la colonna Ticker.")

    if "Nome" not in data.columns:
        data["Nome"] = ""

    data = data[COLUMNS].copy()

    data["Ticker"] = data["Ticker"].str.strip().str.upper()
    data["Nome"] = data["Nome"].str.strip()

    data = data[data["Ticker"] != ""]

    if data["Ticker"].duplicated().any():
        raise ValueError("La Watchlist contiene ticker duplicati.")

    return data.reset_index(drop=True)


def save_watchlist(
    data: pd.DataFrame,
    path: Path = FILE_INPUT
) -> None:
    """Salva la Watchlist in formato CSV."""

    path = Path(path)

    if "Ticker" not in data.columns:
        raise ValueError("La Watchlist deve contenere la colonna Ticker.")

    if "Nome" not in data.columns:
        data = data.copy()
        data["Nome"] = ""

    data = data[COLUMNS].copy()

    data["Ticker"] = data["Ticker"].fillna("").str.strip().str.upper()
    data["Nome"] = data["Nome"].fillna("").str.strip()

    if (data["Ticker"] == "").any():
        raise ValueError("Non sono ammessi ticker vuoti.")

    if data["Ticker"].duplicated().any():
        raise ValueError("Non sono ammessi ticker duplicati.")

    path.parent.mkdir(parents=True, exist_ok=True)

    data.to_csv(path, index=False, encoding="utf-8-sig")


def add_ticker(
    ticker: str,
    name: str = "",
    path: Path = FILE_INPUT
) -> pd.DataFrame:
    """Aggiunge un titolo alla Watchlist."""

    ticker = ticker.strip().upper()
    name = name.strip()

    if not ticker:
        raise ValueError("Il ticker non può essere vuoto.")

    data = load_watchlist(path)

    if ticker in data["Ticker"].values:
        raise ValueError(f"{ticker} è già presente nella Watchlist.")

    new_row = pd.DataFrame([{
        "Ticker": ticker,
        "Nome": name,
    }])

    data = pd.concat([data, new_row], ignore_index=True)

    save_watchlist(data, path)

    return data


def remove_ticker(
    ticker: str,
    path: Path = FILE_INPUT
) -> pd.DataFrame:
    """Rimuove un titolo dalla Watchlist."""

    ticker = ticker.strip().upper()

    data = load_watchlist(path)

    if ticker not in data["Ticker"].values:
        raise ValueError(f"{ticker} non è presente nella Watchlist.")

    data = data[data["Ticker"] != ticker].reset_index(drop=True)

    save_watchlist(data, path)

    return data
