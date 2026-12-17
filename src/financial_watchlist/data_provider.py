import logging

import pandas as pd
import yfinance as yf

from financial_watchlist.config import PERIODO_STORICO

logger = logging.getLogger(__name__)


def get_market_data(ticker: str) -> tuple[pd.DataFrame, dict]:
    """Recupera prezzi storici e informazioni fondamentali."""

    ticker = ticker.strip().upper()

    if not ticker:
        raise ValueError("Il ticker non può essere vuoto.")

    logger.info("Recupero dati per %s", ticker)

    asset = yf.Ticker(ticker)

    history = asset.history(
        period=PERIODO_STORICO,
        auto_adjust=False
    )

    if history.empty:
        raise ValueError(f"Nessun dato storico disponibile per {ticker}")

    history = history.dropna(subset=["Close"])

    if history.empty:
        raise ValueError(f"Prezzi di chiusura non disponibili per {ticker}")

    try:
        info = asset.get_info()
    except Exception:
        logger.warning(
            "Informazioni fondamentali non disponibili per %s",
            ticker,
            exc_info=True
        )
        info = {}

    return history, info
