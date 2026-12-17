
from pathlib import Path

# Cartella principale del progetto
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Cartella dati
DATA_DIR = PROJECT_ROOT / "data"

# File di input e output
FILE_INPUT = DATA_DIR / "watchlist.csv"
FILE_REPORT = DATA_DIR / "valutazione_titoli.csv"

# Parametri finanziari
CAPITALE_WATCHLIST = 500.0
COMMISSIONE_DEFAULT = 2.95

MOLTIPLICATORE_ATR = 2.5
TARGET_1_R = 1.5
TARGET_2_R = 2.5

SOGLIA_SCORE_ACQUISTO = 70
SOGLIA_SCORE_ATTENDERE = 55

# Dati storici
PERIODO_STORICO = "5y"
