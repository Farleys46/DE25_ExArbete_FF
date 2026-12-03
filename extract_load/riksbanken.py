import json
from pathlib import Path
import requests

BRONZE_DIR = Path(__file__).resolve().parent.parent / "data" / "bronze"

def extract_riksbanken() -> None:
    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    series = ["SEKGBPPMI", "SEKUSDPMI"]

    for serie in series:
        url = f"https://api.riksbank.se/swea/v1/Observations/{serie}/2005-11-01" # Fanns data i Whiskey Hunter API:et från 2005. 
        res = requests.get(url, timeout=30)
        if res.ok:
            data = res.json()
            (BRONZE_DIR / f"swea_{serie}.json").write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            print(f"[Riksbanken] SWEA_{serie}.json ({len(data)} poster)")
        else:
            print(f"[Riksbanken] felmdedelande {serie}: HTTP {res.status_code}")


if __name__ == "__main__":
    extract_riksbanken()