
import pandas as pd

from financial_watchlist import report
from financial_watchlist.watchlist import save_watchlist


def create_fake_result(ticker):
    """Simula il risultato restituito da analyze_ticker."""

    history = pd.DataFrame({
        "Close": [10.0],
        "SMA_20": [9.8],
        "SMA_50": [9.5],
        "SMA_200": [9.2],
        "RSI_14": [60.0],
        "MACD": [0.12],
        "MACD_SIGNAL": [0.10],
        "MACD_HIST": [0.02],
        "ATR_14": [0.15],
    }, index=pd.to_datetime(["2026-12-17"]))

    return {
        "ticker": ticker,
        "info": {"longName": f"Società {ticker}"},
        "analysis": history,
        "judgment": "POSSIBILE ACQUISTO - CONFERMARE",
        "message": "Condizioni tecniche positive.",
        "score": 7,
    }


def test_run_watchlist_success(tmp_path, monkeypatch):
    input_path = tmp_path / "watchlist.csv"
    output_path = tmp_path / "report.csv"

    watchlist = pd.DataFrame([
        {"Ticker": "ENEL.MI", "Nome": "Enel"},
    ])

    save_watchlist(watchlist, input_path)

    monkeypatch.setattr(
        report,
        "analyze_ticker",
        create_fake_result,
    )

    result = report.run_watchlist(input_path, output_path)

    assert len(result) == 1
    assert result.iloc[0]["Ticker"] == "ENEL.MI"
    assert result.iloc[0]["Prezzo"] == 10.0
    assert result.iloc[0]["Score"] == 7
    assert result.iloc[0]["Stato"] == "OK"

    assert output_path.exists()

    saved_report = pd.read_csv(output_path)
    assert len(saved_report) == 1


def test_run_watchlist_continues_after_error(tmp_path, monkeypatch):
    input_path = tmp_path / "watchlist.csv"
    output_path = tmp_path / "report.csv"

    watchlist = pd.DataFrame([
        {"Ticker": "ENEL.MI", "Nome": "Enel"},
        {"Ticker": "BAD.MI", "Nome": "Titolo non valido"},
        {"Ticker": "ENI.MI", "Nome": "Eni"},
    ])

    save_watchlist(watchlist, input_path)

    def fake_analyze(ticker):
        if ticker == "BAD.MI":
            raise ValueError("Dati non disponibili")

        return create_fake_result(ticker)

    monkeypatch.setattr(
        report,
        "analyze_ticker",
        fake_analyze,
    )

    result = report.run_watchlist(input_path, output_path)

    assert len(result) == 3
    assert result.iloc[0]["Stato"] == "OK"
    assert result.iloc[1]["Stato"] == "ERRORE"
    assert result.iloc[2]["Stato"] == "OK"

    assert output_path.exists()


def test_run_empty_watchlist(tmp_path):
    input_path = tmp_path / "watchlist.csv"
    output_path = tmp_path / "report.csv"

    save_watchlist(
        pd.DataFrame(columns=["Ticker", "Nome"]),
        input_path,
    )

    result = report.run_watchlist(input_path, output_path)

    assert result.empty
    assert output_path.exists()
