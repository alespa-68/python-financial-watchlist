# Financial Watchlist

Strumento Python per il monitoraggio e l'analisi tecnica di titoli azionari, con recupero dei dati di mercato, calcolo degli indicatori, valutazione dei segnali e generazione di report.

Il progetto nasce dal refactoring di uno script Python personale, con l'obiettivo di trasformarlo in un'applicazione modulare, manutenibile e verificabile attraverso test automatici.

## Funzionalità

- Gestione di una watchlist di titoli azionari tramite file CSV.
- Recupero dei dati storici di mercato tramite Yahoo Finance.
- Calcolo degli indicatori tecnici:
  - Simple Moving Average (SMA 20, 50 e 200).
  - Relative Strength Index (RSI 14).
  - Moving Average Convergence Divergence (MACD).
  - Average True Range (ATR 14).
- Valutazione tecnica basata su sette condizioni.
- Classificazione del quadro tecnico e produzione di una motivazione.
- Generazione di un report CSV consultabile anche con Excel.
- Gestione degli errori per singolo titolo, senza interrompere l'intera elaborazione.
- Test automatici con pytest.

## Architettura

Il codice è organizzato in moduli indipendenti all'interno della cartella `src`.

```text
src/
└── financial_watchlist/
    ├── __init__.py
    ├── config.py
    ├── data_provider.py
    ├── indicators.py
    ├── signals.py
    ├── analyzer.py
    ├── watchlist.py
    └── report.py

tests/
├── test_analyzer.py
├── test_indicators.py
├── test_report.py
├── test_signals.py
└── test_watchlist.py
```

### Principali moduli

| Modulo | Responsabilità |
|---|---|
| `config.py` | Parametri e percorsi del progetto |
| `data_provider.py` | Recupero dei dati di mercato |
| `indicators.py` | Calcolo degli indicatori tecnici |
| `signals.py` | Valutazione delle condizioni di acquisto |
| `analyzer.py` | Coordinamento dell'analisi del singolo titolo |
| `watchlist.py` | Lettura, aggiornamento e salvataggio della watchlist |
| `report.py` | Elaborazione della watchlist e generazione del report |

## Logica di valutazione

La valutazione tecnica utilizza sette condizioni:

1. Prezzo superiore alla SMA 20.
2. Prezzo superiore alla SMA 50.
3. SMA 50 superiore alla SMA 200.
4. Prezzo superiore alla SMA 200.
5. MACD superiore alla linea Signal.
6. RSI compreso tra 45 e 68.
7. RSI in miglioramento rispetto alla seduta precedente.

Il punteggio risultante varia da 0 a 7.

Le classificazioni prodotte sono:

- `POSSIBILE ACQUISTO - CONFERMARE`
- `ATTENDERE CONFERMA`
- `DEBOLE - NON ANTICIPARE`
- `NESSUN INGRESSO - MONITORARE`
- `DATI INSUFFICIENTI`

La valutazione è basata su condizioni tecniche e non costituisce una raccomandazione finanziaria.

## Requisiti

- Python 3.12 o superiore.
- Connessione Internet per il recupero dei dati di mercato.
- Dipendenze elencate in `requirements.txt`.

## Installazione

Clonare il repository:

```bash
git clone <repository-url>
cd python-financial-watchlist
```

Creare e attivare un ambiente virtuale.

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Installare le dipendenze:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Configurare il percorso dei moduli:

```powershell
$env:PYTHONPATH = "$PWD\src"
```

## Configurazione della watchlist

Modificare il file:

`data/watchlist.csv`

Esempio:

```csv
Ticker,Nome
ENEL.MI,Enel
ISP.MI,Intesa Sanpaolo
ENI.MI,Eni
```

I ticker devono essere compatibili con Yahoo Finance.

## Esecuzione

Dalla cartella principale del progetto:

```powershell
python main.py
```

Il programma analizza i titoli presenti nella watchlist e genera il report:

`data/valutazione_titoli.csv`

Il report contiene prezzi, indicatori tecnici, punteggi, giudizi e motivazioni.

## Test automatici

Per eseguire l'intera suite:

```powershell
python -m pytest -v
```

Il progetto dispone attualmente di **33 test automatici**, relativi a indicatori, segnali, analisi, watchlist e generazione dei report.

## Continuous Integration

Il progetto utilizza GitHub Actions per eseguire automaticamente i test a ogni push e pull request.

Il workflow è definito in:

`.github/workflows/tests.yml`

## Tecnologie utilizzate

- Python
- pandas
- NumPy
- yfinance
- pytest
- Git e GitHub
- GitHub Actions

## Limiti e sviluppi futuri

Il progetto è in evoluzione. Le funzionalità attuali sono focalizzate sull'analisi tecnica e sul monitoraggio di una watchlist.

Possibili sviluppi:

- Miglioramento della gestione e validazione dei dati.
- Estensione delle funzionalità di analisi.
- Introduzione di un'interfaccia API.
- Visualizzazione grafica dei risultati.
- Miglioramento della documentazione e della copertura dei test.

## Disclaimer

Questo software è un progetto personale a scopo didattico e sperimentale.

I dati forniti da Yahoo Finance possono essere soggetti a ritardi, limitazioni o variazioni di disponibilità. Le valutazioni generate si basano su regole tecniche e non garantiscono risultati futuri.

Il software non costituisce consulenza finanziaria né un sistema automatico di esecuzione degli ordini.
