from pathlib import Path
import pandas as pd

SILVER_DIR = Path("data/silver")
GOLD_DIR = Path("data/gold")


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

