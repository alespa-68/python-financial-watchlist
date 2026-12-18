import logging
import pandas as pd
logger = logging.getLogger(__name__)

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from financial_watchlist.watchlist import (
    load_watchlist,
    add_ticker,
    remove_ticker,
)

from financial_watchlist.analyzer import analyze_ticker
from financial_watchlist.data_provider import MarketDataError
from financial_watchlist.report import run_watchlist

app = FastAPI(
    title="Financial Watchlist API",
    description="REST API for stock market monitoring and technical analysis.",
    version="0.1.0",
)


class WatchlistItem(BaseModel):
    ticker: str
    name: str = ""


@app.get("/health", tags=["System"])
def health_check() -> dict:
    """
    Verifica che il servizio API sia operativo.
    """

    return {
        "status": "ok",
        "application": "Financial Watchlist",
    }


@app.get("/watchlist", tags=["Watchlist"])
def get_watchlist() -> dict:
    """
    Restituisce tutti i titoli presenti nella Watchlist.
    """

    data = load_watchlist()

    return {
        "count": len(data),
        "items": data.to_dict(orient="records"),
    }


@app.post("/watchlist", tags=["Watchlist"], status_code=201)
def create_watchlist_item(item: WatchlistItem) -> dict:
    """
    Aggiunge un titolo alla Watchlist.
    """

    try:
        data = add_ticker(
            ticker=item.ticker,
            name=item.name,
        )

        return {
            "message": "Titolo aggiunto alla Watchlist.",
            "count": len(data),
            "items": data.to_dict(orient="records"),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.delete("/watchlist/{ticker}", tags=["Watchlist"])
def delete_watchlist_item(ticker: str) -> dict:
    """
    Rimuove un titolo dalla Watchlist.
    """

    try:
        data = remove_ticker(ticker)

        return {
            "message": f"{ticker.upper()} rimosso dalla Watchlist.",
            "count": len(data),
            "items": data.to_dict(orient="records"),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )




@app.get("/analyze/{ticker}", tags=["Analysis"])
def get_ticker_analysis(ticker: str) -> dict:
    """
    Esegue l'analisi tecnica di un titolo.
    """

    try:
        result = analyze_ticker(ticker)

        analysis = result["analysis"]

        latest = analysis.iloc[-1].to_dict()

        return {
            "ticker": result["ticker"],
            "judgment": result["judgment"],
            "message": result["message"],
            "score": result["score"],
            "indicators": {
                key: (
                    float(value)
                    if value is not None and value == value
                    else None
                )
                for key, value in latest.items()
            },
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except MarketDataError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )




@app.get("/report", tags=["Analysis"])
def get_watchlist_report() -> dict:
    """
    Esegue l'analisi completa della Watchlist
    e restituisce il report in formato JSON.
    """

    try:
        report = run_watchlist()

        # Sostituisce i valori NaN con None,
        # compatibili con la serializzazione JSON.
        report = report.astype(object).where(
            pd.notna(report),
            None,
        )

        return {
            "count": len(report),
            "items": report.to_dict(orient="records"),
        }

    except Exception:
        logger.exception("Errore durante la generazione del report")

        raise HTTPException(
            status_code=500,
            detail="Errore durante la generazione del report.",
        )
