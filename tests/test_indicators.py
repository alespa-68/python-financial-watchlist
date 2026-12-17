
import pandas as pd
import pytest

from financial_watchlist.indicators import calculate_indicators


def create_sample_data():
    """Crea dati finanziari sintetici e ripetibili."""

    close = pd.Series(
        [100 + i * 0.5 for i in range(250)]
    )

    return pd.DataFrame({
        "Open": close,
        "High": close + 1,
        "Low": close - 1,
        "Close": close,
        "Volume": 100000
    })


def test_indicators_columns_exist():
    data = create_sample_data()

    result = calculate_indicators(data)

    expected_columns = [
        "SMA_20",
        "SMA_50",
        "RSI_14",
        "MACD",
        "MACD_SIGNAL",
        "MACD_HIST",
        "ATR_14"
    ]

    for column in expected_columns:
        assert column in result.columns


def test_indicators_have_valid_values():
    data = create_sample_data()

    result = calculate_indicators(data)

    last = result.iloc[-1]

    assert not pd.isna(last["SMA_20"])
    assert not pd.isna(last["SMA_50"])
    assert not pd.isna(last["RSI_14"])
    assert not pd.isna(last["MACD"])
    assert not pd.isna(last["ATR_14"])
    assert not pd.isna(last["SMA_200"])


def test_sma_20_calculation():
    data = create_sample_data()

    result = calculate_indicators(data)

    expected = data["Close"].tail(20).mean()

    assert result.iloc[-1]["SMA_20"] == pytest.approx(expected)


def test_rsi_in_rising_market():
    data = create_sample_data()

    result = calculate_indicators(data)

    assert result.iloc[-1]["RSI_14"] == pytest.approx(100)


def test_atr_calculation():
    data = create_sample_data()

    result = calculate_indicators(data)

    assert result.iloc[-1]["ATR_14"] == pytest.approx(2)


def test_missing_columns_raise_error():
    data = pd.DataFrame({
        "Close": [10, 11, 12]
    })

    with pytest.raises(ValueError):
        calculate_indicators(data)

def test_sma_200_calculation():
    data = create_sample_data()

    result = calculate_indicators(data)

    expected = data["Close"].tail(200).mean()

    assert result.iloc[-1]["SMA_200"] == pytest.approx(expected)