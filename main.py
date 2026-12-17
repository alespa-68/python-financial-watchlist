
import logging

from financial_watchlist.config import FILE_INPUT, FILE_REPORT
from financial_watchlist.report import run_watchlist


def main():
    """Avvia l'analisi completa della Watchlist."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    logger = logging.getLogger(__name__)

    print("\n" + "=" * 65)
    print("          FINANCIAL WATCHLIST - ANALISI TITOLI")
    print("=" * 65)

    print(f"\nFile Watchlist: {FILE_INPUT}")
    print("Avvio elaborazione...\n")

    try:
        report = run_watchlist()

        if report.empty:
            print("La Watchlist è vuota. Nessun titolo da analizzare.")
            return

        print("\n" + "=" * 65)
        print("RISULTATO ANALISI")
        print("=" * 65)

        columns = [
            "Ticker",
            "Nome",
            "Prezzo",
            "Score",
            "Giudizio",
            "Stato",
        ]

        print(report[columns].to_string(index=False))

        successful = (report["Stato"] == "OK").sum()
        errors = (report["Stato"] == "ERRORE").sum()

        print("\n" + "-" * 65)
        print(f"Titoli elaborati: {len(report)}")
        print(f"Analisi completate: {successful}")
        print(f"Errori: {errors}")
        print(f"\nReport salvato in:\n{FILE_REPORT}")
        print("=" * 65)

    except Exception:
        logger.exception("Errore durante l'esecuzione del programma")
        raise


if __name__ == "__main__":
    main()
