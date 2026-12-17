
import pandas as pd
import pytest

from financial_watchlist.analyzer import analyze_ticker


def create_market_history():
    """Crea 250 sedute di dati di mercato sintetici."""

    close = pd.Series(
        [100 + i * 0.1 + (i % 7) * 0.2 for i in range(250)]
    )

    return pd.DataFrame({
        "Open": close - 0.1,
        "High": close + 1.0,
        "Low": close - 1.0,
        "Close": close,
        "Volume": 100000,
    })


def test_analyze_ticker_integration(monkeypatch):
    """Verifica il collegamento tra provider, indicatori e segnali."""

    history = create_market_history()
    expected_info = {
        "longName": "Enel S.p.A.",
        "sector": "Utilities",
    }

    received_tickers = []

    def fake_get_market_data(ticker):
        received_tickers.append(ticker)
        return history.copy(), expected_info

    monkeypatch.setattr(
        "financial_watchlist.analyzer.get_market_data",
        fake_get_market_data,
    )

    result = analyze_ticker(" enel.mi ")

    # Verifica normalizzazione ticker e chiamata al provider
    assert received_tickers == ["ENEL.MI"]

    # Verifica struttura del risultato
    assert result["ticker"] == "ENEL.MI"
    assert result["info"] == expected_info
    assert isinstance(result["analysis"], pd.DataFrame)

    # Verifica presenza degli indicatori
    expected_columns = [
        "SMA_20",
        "SMA_50",
        "SMA_200",
        "RSI_14",
        "MACD",
        "MACD_SIGNAL",
        "MACD_HIST",
        "ATR_14",
    ]

    for column in expected_columns:
        assert column in result["analysis"].columns

    # Verifica risultato del motore segnali
    assert result["judgment"] in [
        "POSSIBILE ACQUISTO - CONFERMARE",
        "ATTENDERE CONFERMA",
        "DEBOLE - NON ANTICIPARE",
        "NESSUN INGRESSO - MONITORARE",
        "DATI INSUFFICIENTI",
    ]

    assert isinstance(result["message"], str)
    assert isinstance(result["score"], int)
    assert 0 <= result["score"] <= 7


def test_analyze_ticker_propagates_provider_error(monkeypatch):
    """Verifica che gli errori del provider non vengano nascosti."""

    def fake_get_market_data(ticker):
        raise ValueError("Dati di mercato non disponibili")

    monkeypatch.setattr(
        "financial_watchlist.analyzer.get_market_data",
        fake_get_market_data,
    )

    with pytest.raises(
        ValueError,
        match="Dati di mercato non disponibili",
    ):
        analyze_ticker("ENEL.MI")
