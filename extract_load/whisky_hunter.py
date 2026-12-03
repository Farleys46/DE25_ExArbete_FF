import json
from pathlib import Path
import requests

BRONZE_DIR = Path(__file__).resolve().parent.parent / "data" / "bronze"

def extract_whisky_hunter() -> None:
    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    base_url = "https://whiskyhunter.net/api"
    endpoints = {
        "wh_auctions_info.json": f"{base_url}/auctions_info",
        "wh_auctions_data.json": f"{base_url}/auctions_data/",
        "wh_distilleries_info.json": f"{base_url}/distilleries_info/",
    }

    for filename, url in endpoints.items():
        res = requests.get(url, timeout=30)
        res.raise_for_status()
        data = res.json()
        (BRONZE_DIR / filename).write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f" [Whisky Hunter] Sparade {filename} : {len(data)}")


if __name__ == "__main__":
    extract_whisky_hunter()