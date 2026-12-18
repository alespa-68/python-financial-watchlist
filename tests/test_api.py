
from fastapi.testclient import TestClient

from financial_watchlist.api import app
from financial_watchlist import api


client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "application": "Financial Watchlist",
    }


def test_get_watchlist(monkeypatch):
    import pandas as pd

    def mock_load_watchlist():
        return pd.DataFrame([
            {"Ticker": "ENEL.MI", "Nome": "Enel"},
            {"Ticker": "ENI.MI", "Nome": "Eni"},
        ])

    monkeypatch.setattr(api, "load_watchlist", mock_load_watchlist)

    response = client.get("/watchlist")

    assert response.status_code == 200
    assert response.json() == {
        "count": 2,
        "items": [
            {"Ticker": "ENEL.MI", "Nome": "Enel"},
            {"Ticker": "ENI.MI", "Nome": "Eni"},
        ],
    }


def test_create_watchlist_item(monkeypatch):
    import pandas as pd

    def mock_add_ticker(ticker, name):
        return pd.DataFrame([
            {"Ticker": ticker, "Nome": name},
        ])

    monkeypatch.setattr(api, "add_ticker", mock_add_ticker)

    response = client.post(
        "/watchlist",
        json={
            "ticker": "BPER.MI",
            "name": "Banca BPER",
        },
    )

    assert response.status_code == 201
    assert response.json()["count"] == 1
    assert response.json()["items"][0] == {
        "Ticker": "BPER.MI",
        "Nome": "Banca BPER",
    }


def test_create_duplicate_ticker_returns_400(monkeypatch):
    def mock_add_ticker(ticker, name):
        raise ValueError(f"{ticker} è già presente nella Watchlist.")

    monkeypatch.setattr(api, "add_ticker", mock_add_ticker)

    response = client.post(
        "/watchlist",
        json={
            "ticker": "ENEL.MI",
            "name": "Enel",
        },
    )

    assert response.status_code == 400
    assert "già presente" in response.json()["detail"]


def test_create_empty_ticker_returns_400(monkeypatch):
    def mock_add_ticker(ticker, name):
        raise ValueError("Il ticker non può essere vuoto.")

    monkeypatch.setattr(api, "add_ticker", mock_add_ticker)

    response = client.post(
        "/watchlist",
        json={
            "ticker": "",
            "name": "Titolo senza ticker",
        },
    )

    assert response.status_code == 400
    assert "non può essere vuoto" in response.json()["detail"]



def test_delete_watchlist_item(monkeypatch):
    import pandas as pd

    def mock_remove_ticker(ticker):
        assert ticker == "BPER.MI"

        return pd.DataFrame([
            {"Ticker": "ENEL.MI", "Nome": "Enel"},
            {"Ticker": "ENI.MI", "Nome": "Eni"},
        ])

    monkeypatch.setattr(api, "remove_ticker", mock_remove_ticker)

    response = client.delete("/watchlist/BPER.MI")

    assert response.status_code == 200
    assert response.json()["count"] == 2
    assert all(
        item["Ticker"] != "BPER.MI"
        for item in response.json()["items"]
    )


def test_delete_missing_ticker_returns_404(monkeypatch):
    def mock_remove_ticker(ticker):
        raise ValueError(f"{ticker} non è presente nella Watchlist.")

    monkeypatch.setattr(api, "remove_ticker", mock_remove_ticker)

    response = client.delete("/watchlist/XYZ.MI")

    assert response.status_code == 404
    assert "non è presente" in response.json()["detail"]


def test_analyze_ticker(monkeypatch):
    import pandas as pd

    def mock_analyze_ticker(ticker):
        assert ticker == "ENEL.MI"

        analysis = pd.DataFrame([
            {
                "Close": 9.946,
                "SMA_20": 9.788,
                "SMA_50": 9.557,
                "SMA_200": 9.578,
                "RSI_14": 59.76,
                "MACD": 0.116,
                "MACD_SIGNAL": 0.123,
                "MACD_HIST": -0.006,
                "ATR_14": 0.142,
            }
        ])

        return {
            "ticker": "ENEL.MI",
            "judgment": "ATTENDERE CONFERMA",
            "message": "Condizioni ancora mancanti.",
            "score": 5,
            "analysis": analysis,
        }

    monkeypatch.setattr(
        api,
        "analyze_ticker",
        mock_analyze_ticker,
    )

    response = client.get("/analyze/ENEL.MI")

    assert response.status_code == 200

    data = response.json()

    assert data["ticker"] == "ENEL.MI"
    assert data["judgment"] == "ATTENDERE CONFERMA"
    assert data["score"] == 5
    assert data["indicators"]["Close"] == 9.946
    assert data["indicators"]["RSI_14"] == 59.76


def test_analyze_market_data_error_returns_502(monkeypatch):
    from financial_watchlist.data_provider import MarketDataError

    def mock_analyze_ticker(ticker):
        raise MarketDataError("Servizio dati temporaneamente non disponibile.")

    monkeypatch.setattr(api, "analyze_ticker", mock_analyze_ticker)

    response = client.get("/analyze/ENEL.MI")

    assert response.status_code == 502
    assert "Servizio dati" in response.json()["detail"]


def test_analyze_invalid_ticker_returns_400(monkeypatch):
    def mock_analyze_ticker(ticker):
        raise ValueError("Nessun dato storico disponibile per XYZ.MI")

    monkeypatch.setattr(api, "analyze_ticker", mock_analyze_ticker)

    response = client.get("/analyze/XYZ.MI")

    assert response.status_code == 400
    assert "Nessun dato storico" in response.json()["detail"]



def test_get_watchlist_report(monkeypatch):
    import pandas as pd

    def mock_run_watchlist():
        return pd.DataFrame([
            {
                "Ticker": "ENEL.MI",
                "Nome": "Enel",
                "Prezzo": 9.80,
                "Score": 5,
                "Giudizio": "ATTENDERE CONFERMA",
                "Stato": "OK",
            },
            {
                "Ticker": "BPER.MI",
                "Nome": "Banca BPER",
                "Prezzo": None,
                "Score": None,
                "Giudizio": "NON DISPONIBILE",
                "Stato": "ERRORE",
            },
        ])

    monkeypatch.setattr(
        api,
        "run_watchlist",
        mock_run_watchlist,
    )

    response = client.get("/report")

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 2
    assert data["items"][0]["Ticker"] == "ENEL.MI"
    assert data["items"][1]["Ticker"] == "BPER.MI"
    assert data["items"][1]["Prezzo"] is None
    assert data["items"][1]["Stato"] == "ERRORE"
