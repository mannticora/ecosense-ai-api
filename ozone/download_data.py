"""Download the two daily data files into the data folder."""
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/jamc88/Analisis-datos-atmosfericos/refs/heads/main/datos"

Path("data").mkdir(exist_ok=True)
for name in ["rama_2023_05.csv", "redmet_2023_05.csv"]:
    urllib.request.urlretrieve(f"{BASE}/{name}", f"data/{name}")
    print(f"Downloaded data/{name}")
