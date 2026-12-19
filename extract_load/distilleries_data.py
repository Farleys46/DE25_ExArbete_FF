import json
import time
from pathlib import Path
import requests

BRONZE_DIR = Path(__file__).resolve().parent.parent / "data" / "bronze"


def extract_distilleries_data() -> None:
    info_path = BRONZE_DIR / "wh_distilleries_info.json"
    if not info_path.exists():
        raise FileNotFoundError(
            "Hittar inte wh_distilleries_info.json. Kör whisky_hunter.py först."
        )

    distilleries = json.loads(info_path.read_text(encoding="utf-8"))
    all_rows = []
    failed = []

    with requests.Session() as session:
        for i, d in enumerate(distilleries, start=1):
            slug = d["slug"]
            url = f"https://whiskyhunter.net/api/distillery_data/{slug}/"
            try:
                res = session.get(url, timeout=30)
                if res.ok:
                    rows = res.json()
                    for r in rows:
                        r["distillery_slug"] = slug  # FK mot dim_distillery
                    all_rows.extend(rows)
                else:
                    failed.append((slug, res.status_code))
            except requests.RequestException as e:
                failed.append((slug, str(e)))

            time.sleep(0.3)

    out_path = BRONZE_DIR / "wh_distilleries_data.json"
    out_path.write_text(
        json.dumps(all_rows, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[Whisky Hunter] Sparade {out_path.name} ({len(all_rows)} poster)")


if __name__ == "__main__":
    extract_distilleries_data()