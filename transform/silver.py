from pathlib import Path
import numpy as np
import pandas as pd

BRONZE_DIR = Path("data/bronze")
SILVER_DIR = Path("data/silver")

# Filtrera fram rätt tidsperiod
START_DATE = "2009-01-01"
END_DATE = "2024-11-01"

# Normalisera date, till timestamp i månadsformat. 
def normalize_date(series):
    return pd.to_datetime(series).dt.to_period("M").dt.to_timestamp()


# Filtrera fram rätt tidsperiod
def filter_dates(df):
    return df[(df["date_key"] >= START_DATE) & (df["date_key"] <= END_DATE)].copy()


# Valutakurser från Riksbanken
def clean_fx():
    gbp = pd.read_json(BRONZE_DIR / "swea_SEKGBPPMI.json")
    usd = pd.read_json(BRONZE_DIR / "swea_SEKUSDPMI.json")
    
    gbp["date_key"] = normalize_date(gbp["date"])
    usd["date_key"] = normalize_date(usd["date"])
    
    # Få fram en average på valuta kursen den månaden. Samt rename kolumnen
    gbp_monthly = gbp.groupby("date_key", as_index=False)["value"].mean()
    gbp_monthly = gbp_monthly.rename(columns={"value": "gbp_sek_avg"})
    
    usd_monthly = usd.groupby("date_key", as_index=False)["value"].mean()
    usd_monthly = usd_monthly.rename(columns={"value": "usd_sek_avg"})
    
    fx = pd.merge(gbp_monthly, usd_monthly, on="date_key", how="inner")
    fx = filter_dates(fx)
    return fx.sort_values("date_key").reset_index(drop=True)


# Börsdatan från yahoofinance, rename columns till mer lättlästa namn
# Filtrera fram rätt datum. 
def clean_market(fx):
    df = pd.read_json(BRONZE_DIR / "borsdata_monthly.json")
    df = df.rename(columns={
        "Date": "date_key",
        "^GSPC": "sp500_usd",
        "^OMX": "omxs30_sek",
    })
    df["date_key"] = normalize_date(df["date_key"])
    df = filter_dates(df)
    
    # Joina tabellerna
    df = pd.merge(df, fx, on="date_key", how= "inner")
    df["sp500_sek"] = df["sp500_usd"] * df["usd_sek_avg"]
    return df.sort_values("date_key").reset_index(drop=True)


def clean_auctions_info():
    df = pd.read_json(BRONZE_DIR / "wh_auctions_info.json")
    df = df.rename(columns={
        "slug": "auction_slug",
        "name": "auction_name",
        "buyers_fee": "buyers_fee_pct",
        "sellers_fee": "sellers_fee_pct",
    })
    df["base_currency"] = df["base_currency"].replace("N/A", np.nan)
    return df.sort_values("auction_slug").reset_index(drop=True)

def clean_auctions_data(fx):
    df = pd.read_json(BRONZE_DIR / "wh_auctions_data.json")
    df["date_key"] = normalize_date(df["dt"])
    df = filter_dates(df)
    
    # Droppa dessa kolumner för det var redundant data. 
    df = df.drop(columns=["dt", "auction_name", "all_auctions_lots_count"])
    df = df.rename(columns={
        "winning_bid_mean": "winning_bid_mean_gbp",
        "auction_trading_volume": "trading_volume_gbp",
        "auction_lots_count": "lots_count",
    })
    # Inner merge
    df = pd.merge(df, fx[["date_key", "gbp_sek_avg"]], on="date_key", how="inner")
    # Gör om till SEK
    df["winning_bid_mean_sek"] = df["winning_bid_mean_gbp"] * df["gbp_sek_avg"]
    df["trading_volume_sek"] = df["trading_volume_gbp"] * df["gbp_sek_avg"]
    df = df.drop(columns=["gbp_sek_avg"])
    
    return df.sort_values(["date_key", "auction_slug"]).reset_index(drop=True)

# Bara rename kolumner. 
def clean_distilleries_info():
    df = pd.read_json(BRONZE_DIR / "wh_distilleries_info.json")
    df = df.rename(columns={
        "slug": "distillery_slug",
        "name": "distillery_name",
    })
    
    return df.sort_values("distillery_slug").reset_index(drop=True)

# Normalisera datum, och rename kolumner. 
def clean_distilleries_data(fx):
    df = pd.read_json(BRONZE_DIR / "wh_distilleries_data.json")
    df["date_key"] = normalize_date(df["dt"])
    df = filter_dates(df)
    
    df = df.drop(columns=["dt", "name", "distillery_slug"])
    df = df.rename(columns={
        "slug": "distillery_slug",
        "winning_bid_min": "winning_bid_min_gbp",
        "winning_bid_mean": "winning_bid_mean_gbp",
        "winning_bid_max": "winning_bid_max_gbp",
        "trading_volume": "trading_volume_gbp",
    })
    
    df = df.drop_duplicates(subset=["date_key", "distillery_slug"])
    df["winning_bid_min_gbp"] = df["winning_bid_min_gbp"].replace(0, np.nan)
    
    df = pd.merge(df, fx[["date_key", "gbp_sek_avg"]], on="date_key", how="inner")
    df["winning_bid_min_sek"] = df["winning_bid_min_gbp"] * df["gbp_sek_avg"]
    df["winning_bid_mean_sek"] = df["winning_bid_mean_gbp"] * df["gbp_sek_avg"]
    df["winning_bid_max_sek"] = df["winning_bid_max_gbp"] * df["gbp_sek_avg"]
    df["trading_volume_sek"] = df["trading_volume_gbp"] * df["gbp_sek_avg"]
    df = df.drop(columns=["gbp_sek_avg"])
    
    return df.sort_values(["date_key", "distillery_slug"]).reset_index(drop=True)


def run_silver():
    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    
    fx = clean_fx()
    market = clean_market(fx)
    auctions_info = clean_auctions_info()
    auctions_data =clean_auctions_data(fx)
    distilleries_info = clean_distilleries_info()
    distilleries_data = clean_distilleries_data(fx)
    
    tables = {
        "fx_monthly": fx,
        "market_monthly": market,
        "auctions_info": auctions_info,
        "auctions_data": auctions_data,
        "distilleries_info": distilleries_info,
        "distilleries_data": distilleries_data,
    }
    
    for name, df in tables.items():
        df.to_parquet(SILVER_DIR / f"{name}.parquet", index=False)
        print(f"{name}.parquet har nu sparats med ({len(df)} rader)")
        
if __name__ == "__main__":
    run_silver()