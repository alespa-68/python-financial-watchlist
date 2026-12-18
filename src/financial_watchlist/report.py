
import logging
from pathlib import Path

import pandas as pd

from financial_watchlist.analyzer import analyze_ticker
from financial_watchlist.config import FILE_INPUT, FILE_REPORT
from financial_watchlist.watchlist import load_watchlist

logger = logging.getLogger(__name__)

REPORT_COLUMNS = [
    "Ticker",
    "Nome",
    "Data",
    "Prezzo",
    "SMA20",
    "SMA50",
    "SMA200",
    "RSI14",
    "MACD",
    "MACD_SIGNAL",
    "MACD_HIST",
    "ATR14",
    "Score",
    "Giudizio",
    "Motivazione",
    "Stato",
]


def run_watchlist(
    input_path: Path = FILE_INPUT,
    output_path: Path = FILE_REPORT,
) -> pd.DataFrame:
    """
    Analizza tutti i titoli della Watchlist e genera un report CSV.

    Gli errori relativi a un singolo ticker non interrompono
    l'elaborazione degli altri titoli.
    """

    watchlist = load_watchlist(input_path)

    results = []

    for _, item in watchlist.iterrows():

        ticker = item["Ticker"]
        name = item["Nome"]

        logger.info("Elaborazione ticker %s", ticker)

        try:
            result = analyze_ticker(ticker)

            analysis = result["analysis"]

            if analysis.empty:
                raise ValueError("Nessun dato disponibile per l'analisi.")

            latest = analysis.iloc[-1]

            info = result["info"]

            row = {
                "Ticker": ticker,
                "Nome": name or info.get("longName", ""),
                "Data": str(analysis.index[-1]),
                "Prezzo": latest["Close"],
                "SMA20": latest["SMA_20"],
                "SMA50": latest["SMA_50"],
                "SMA200": latest["SMA_200"],
                "RSI14": latest["RSI_14"],
                "MACD": latest["MACD"],
                "MACD_SIGNAL": latest["MACD_SIGNAL"],
                "MACD_HIST": latest["MACD_HIST"],
                "ATR14": latest["ATR_14"],
                "Score": result["score"],
                "Giudizio": result["judgment"],
                "Motivazione": result["message"],
                "Stato": "OK",
            }

            logger.info(
                "Analisi completata per %s: %s (%s/7)",
                ticker,
                result["judgment"],
                result["score"],
            )

        except Exception as error:

            logger.exception("Errore durante l'analisi di %s", ticker)

            row = {
                "Ticker": ticker,
                "Nome": name,
                "Data": "",
                "Prezzo": None,
                "SMA20": None,
                "SMA50": None,
                "SMA200": None,
                "RSI14": None,
                "MACD": None,
                "MACD_SIGNAL": None,
                "MACD_HIST": None,
                "ATR14": None,
                "Score": None,
                "Giudizio": "NON DISPONIBILE",
                "Motivazione": str(error),
                "Stato": "ERRORE",
            }

        results.append(row)

    report = pd.DataFrame(results, columns=REPORT_COLUMNS)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    report.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
    )

    logger.info(
        "Report salvato in %s. Titoli elaborati: %d",
        output_path,
        len(report),
    )

    return report

