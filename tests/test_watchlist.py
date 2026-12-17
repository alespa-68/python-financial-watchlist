
import pandas as pd
import pytest

from financial_watchlist.watchlist import (
    load_watchlist,
    save_watchlist,
    add_ticker,
    remove_ticker,
)


def test_load_missing_watchlist(tmp_path):
    path = tmp_path / "watchlist.csv"

    result = load_watchlist(path)

    assert list(result.columns) == ["Ticker", "Nome"]
    assert result.empty


def test_add_ticker(tmp_path):
    path = tmp_path / "watchlist.csv"

    result = add_ticker(" enel.mi ", "Enel", path)

    assert len(result) == 1
    assert result.iloc[0]["Ticker"] == "ENEL.MI"
    assert result.iloc[0]["Nome"] == "Enel"


def test_duplicate_ticker_raises_error(tmp_path):
    path = tmp_path / "watchlist.csv"

    add_ticker("ENEL.MI", "Enel", path)

    with pytest.raises(ValueError, match="già presente"):
        add_ticker("enel.mi", "Enel", path)


def test_remove_ticker(tmp_path):
    path = tmp_path / "watchlist.csv"

    add_ticker("ENEL.MI", "Enel", path)
    add_ticker("ENI.MI", "Eni", path)

    result = remove_ticker("ENEL.MI", path)

    assert len(result) == 1
    assert result.iloc[0]["Ticker"] == "ENI.MI"


def test_remove_missing_ticker_raises_error(tmp_path):
    path = tmp_path / "watchlist.csv"

    with pytest.raises(ValueError, match="non è presente"):
        remove_ticker("ENEL.MI", path)


def test_save_and_reload_watchlist(tmp_path):
    path = tmp_path / "watchlist.csv"

    data = pd.DataFrame([
        {"Ticker": "ENEL.MI", "Nome": "Enel"},
        {"Ticker": "ENI.MI", "Nome": "Eni"},
    ])

    save_watchlist(data, path)
    result = load_watchlist(path)

    assert len(result) == 2
    assert result["Ticker"].tolist() == ["ENEL.MI", "ENI.MI"]
