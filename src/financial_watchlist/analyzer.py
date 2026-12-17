
import logging

from financial_watchlist.data_provider import get_market_data
from financial_watchlist.indicators import calculate_indicators
from financial_watchlist.signals import evaluate_buy_signal

logger = logging.getLogger(__name__)


def analyze_ticker(ticker: str) -> dict:
    """
    Esegue l'analisi completa di un titolo.

    Sequenza:
    1. Recupera i dati di mercato.
    2. Calcola gli indicatori tecnici.
    3. Valuta il segnale di acquisto.

    Restituisce un dizionario con i risultati.
    """

    ticker = ticker.strip().upper()

    logger.info("Avvio analisi completa di %s", ticker)

    # 1. Recupero dati di mercato
    history, info = get_market_data(ticker)

    # 2. Calcolo indicatori tecnici
    analysis = calculate_indicators(history)

    # 3. Valutazione segnale di acquisto
    judgment, message, score = evaluate_buy_signal(analysis)

    result = {
        "ticker": ticker,
        "info": info,
        "analysis": analysis,
        "judgment": judgment,
        "message": message,
        "score": int(score),
    }

    logger.info(
        "Analisi completata per %s: %s (score %s/7)",
        ticker,
        judgment,
        score,
    )

    return result
