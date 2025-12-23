import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "data")

HWDAYS_DIR        = os.path.join(DATA_DIR, "HWdays") # EuroHEAT metodoloģijā aprēķināto karstuma viļņu dienu skaita faili
HWI_OBS_DIR       = os.path.join(DATA_DIR, "HWI") # XCLIM aprēķināto karstuma viļņu indeksu faili (novērojumu dati)
HWI_ENSEMBLES_DIR = os.path.join(DATA_DIR, "HWI_ENSEMBLES") # XCLIM aprēķināto karstuma viļņu indeksu faili (modeļu ansambļu dati)

HWI_LEVELS = ["yellow", "orange", "red"] # karstuma viļņu brīdinājuma līmeņi (XCLIM)
SCENARIOS  = ["observations", "historical", "ssp126", "ssp245", "ssp370"] # klimata scenāriju un novērojumu dati

# Izmantotā krāsu skala karšu vizualizācijām
PALE_YELLOW_TO_RED = [
    [0.00, "#fffde7"],
    [0.15, "#fff3c4"],
    [0.30, "#ffe082"],
    [0.45, "#ffca28"],
    [0.60, "#ff9800"],
    [0.75, "#ff7043"],
    [0.90, "#f4511e"],
    [1.00, "#c62828"],
]
