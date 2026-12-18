from pathlib import Path
import pandas as pd

SILVER_DIR = Path("data/silver")
GOLD_DIR = Path("data/gold")

# Skapar datum tabellen, flaggar för hela kalenderår. Eftersom alla år har 12 månaders data förutom 2024 som har 11.
def build_dim_date(market):
    df = market[["date_key"]].drop_duplicates().sort_values("date_key").reset_index(drop=True)
    df["year"] = df["date_key"].dt.year
    df["quarter"] = df["date_key"].dt.quarter
    df["quarter_label"] = "Q" + df["quarter"].astype(str)
    df["year_quarter"] = df["year"].astype(str) + "-" + df["quarter_label"]
    df["month"] = df["date_key"].dt.month
    df["month_name"] = df["date_key"].dt.month_name()
    df["year_month"] = df["date_key"].dt.strftime("%Y-%m")
    df["is_complete_year"] = df["year"] < 2024
    return df

# Sortera de 31 auction houses, skapa ID nyckel för varje AH också. 
def build_dim_auction_house(auctions_info):
    df = auctions_info.sort_values("auction_slug").reset_index(drop=True).copy()
    df.insert(0, "auction_house_key", range(1, len(df) + 1))
    cols = [
        "auction_house_key",
        "auction_slug",
        "auction_name",
        "url",
        "buyers_fee_pct",
        "sellers_fee_pct",
        "reserve_fee",
        "listing_fee",
        "base_currency",
    ]
    return df[cols]

# Igen skapar Unik ID key för varje distilleri, Räknar ut hur många aktiva månader det distilleri harhaft försäljning. 
def build_dim_distillery(distilleries_info, distilleries_data):
    active_months = (
        distilleries_data.groupby("distillery_slug")["date_key"]
        .nunique()
        .reset_index(name="active_months_count")
    )
    df = distilleries_info.merge(active_months, on="distillery_slug", how="left")
    df["active_months_count"] = df["active_months_count"].fillna(0).astype(int)
    df = df.sort_values("distillery_slug").reset_index(drop=True)
    df.insert(0, "distillery_key", range(1, len(df) + 1))
    cols = [
        "distillery_key",
        "distillery_slug",
        "distillery_name",
        "country",
        "active_months_count",
    ]
    return df[cols]

# Byter ut string baserade "auctions_slug" till int baserad key istället. Sorterar kolumnerna. 
def build_fact_auction_monthly(auctions_data, dim_auction_house):
    key_map = dim_auction_house[["auction_slug", "auction_house_key"]]
    df = auctions_data.merge(key_map, on="auction_slug", how="inner")
    cols = [
        "date_key",
        "auction_house_key",
        "winning_bid_mean_gbp",
        "winning_bid_mean_sek",
        "trading_volume_gbp",
        "trading_volume_sek",
        "lots_count",
    ]
    return df[cols].sort_values(["date_key", "auction_house_key"]).reset_index(drop=True)

# Gör samma här, kopplar distillery_key och tar bort "slug", sorterar. 
def build_fact_distillery_monthly(distilleries_data, dim_distillery):
    key_map = dim_distillery[["distillery_slug", "distillery_key"]]
    df = distilleries_data.merge(key_map, on="distillery_slug", how="inner")
    cols = [
        "date_key",
        "distillery_key",
        "winning_bid_min_gbp",
        "winning_bid_mean_gbp",
        "winning_bid_max_gbp",
        "trading_volume_gbp",
        "winning_bid_min_sek",
        "winning_bid_mean_sek",
        "winning_bid_max_sek",
        "trading_volume_sek",
        "lots_count",
    ]
    return df[cols].sort_values(["date_key", "distillery_key"]).reset_index(drop=True)

# Skapar en total månadsomsättning för auktionshusen, antal lots samt viktat snittpris för whisky marknaden. 
def build_fact_market_monthly(market, auctions_data):
    whisky_monthly = (
        auctions_data.groupby("date_key", as_index=False)
        .agg(
            whisky_total_volume_gbp=("trading_volume_gbp", "sum"),
            whisky_total_volume_sek=("trading_volume_sek", "sum"),
            whisky_total_lots_count=("lots_count", "sum"),
        )
    )
    whisky_monthly["whisky_weighted_mean_gbp"] = (
        whisky_monthly["whisky_total_volume_gbp"] / whisky_monthly["whisky_total_lots_count"]
    )
    whisky_monthly["whisky_weighted_mean_sek"] = (
        whisky_monthly["whisky_total_volume_sek"] / whisky_monthly["whisky_total_lots_count"]
    )
    # Joinar med börsdatan och valuta datan. 
    df = market.merge(whisky_monthly, on="date_key", how="inner")
    df = df.sort_values("date_key").reset_index(drop=True)

    # Skapar ett bas-index för börsen och whisky marknaden. 
    df["omxs30_index_100"] = (df["omxs30_sek"] / df["omxs30_sek"].iloc[0]) * 100
    df["sp500_sek_index_100"] = (df["sp500_sek"] / df["sp500_sek"].iloc[0]) * 100
    df["whisky_sek_index_100"] = (
        df["whisky_weighted_mean_sek"] / df["whisky_weighted_mean_sek"].iloc[0]
    ) * 100

    cols = [
        "date_key",
        "gbp_sek_avg",
        "usd_sek_avg",
        "omxs30_sek",
        "sp500_usd",
        "sp500_sek",
        "whisky_weighted_mean_gbp",
        "whisky_weighted_mean_sek",
        "whisky_total_volume_sek",
        "whisky_total_lots_count",
        "omxs30_index_100",
        "sp500_sek_index_100",
        "whisky_sek_index_100",
    ]
    return df[cols]

# Läser in silver datan och sen kör alla funktioner i gold.py och spara i GOLD_DIR
def run_gold():
    GOLD_DIR.mkdir(parents=True, exist_ok=True)

    market = pd.read_parquet(SILVER_DIR / "market_monthly.parquet")
    auctions_info = pd.read_parquet(SILVER_DIR / "auctions_info.parquet")
    auctions_data = pd.read_parquet(SILVER_DIR / "auctions_data.parquet")
    distilleries_info = pd.read_parquet(SILVER_DIR / "distilleries_info.parquet")
    distilleries_data = pd.read_parquet(SILVER_DIR / "distilleries_data.parquet")

    dim_date = build_dim_date(market)
    dim_auction_house = build_dim_auction_house(auctions_info)
    dim_distillery = build_dim_distillery(distilleries_info, distilleries_data)
    fact_auction_monthly = build_fact_auction_monthly(auctions_data, dim_auction_house)
    fact_distillery_monthly = build_fact_distillery_monthly(distilleries_data, dim_distillery)
    fact_market_monthly = build_fact_market_monthly(market, auctions_data)

    tables = {
        "dim_date": dim_date,
        "dim_auction_house": dim_auction_house,
        "dim_distillery": dim_distillery,
        "fact_auction_monthly": fact_auction_monthly,
        "fact_distillery_monthly": fact_distillery_monthly,
        "fact_market_monthly": fact_market_monthly,
    }

    for name, df in tables.items():
        df.to_parquet(GOLD_DIR / f"{name}.parquet", index=False)
        print(f"{name}.parquet har sparats med ({len(df)} rader)")


if __name__ == "__main__":
    run_gold()