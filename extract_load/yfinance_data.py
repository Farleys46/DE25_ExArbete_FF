from pathlib import Path
import yfinance as yf

BRONZE_DIR = Path(__file__).resolve().parent.parent / "data" / "bronze"

def extract_yfinance() -> None:
    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    tickers = ["^OMX", "^GSPC"]
    df = yf.download(tickers, start="2005-11-01", interval="1mo", progress=False, threads=False)["Close"] # La till 2005 här med pga WH API. 
    df = df.reset_index()

    out_path = BRONZE_DIR / "borsdata_monthly.json"
    df.to_json(out_path, orient="records", date_format="iso", indent=2)
    print(f"[yfinance] Sparade {out_path.name} ({len(df)} rader)")


if __name__ == "__main__":
    extract_yfinance()