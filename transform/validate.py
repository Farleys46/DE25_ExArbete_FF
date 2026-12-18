from pathlib import Path
import pandas as pd

SILVER_DIR = Path("data/silver")
EXPECTED_MONTHS = 191 #Förväntade månader med data efter silver.py

# Kopplar alla filnamn till de kolumner som måste vara unika
PRIMARY_KEYS = {
    "fx_monthly": ["date_key"],
    "market_monthly": ["date_key"],
    "auctions_info": ["auction_slug"],
    "auctions_data": ["date_key", "auction_slug"],
    "distilleries_info": ["distillery_slug"],
    "distilleries_data": ["date_key", "distillery_slug"],
}

NULLABLE_COLS = {
    "auctions_info": ["url", "base_currency"],
    "distilleries_data": ["winning_bid_min_gbp", "winning_bid_min_sek"],
}

FACT_CHECKS = [
    ("auctions_data", "auctions_info", "auction_slug"),
    ("distilleries_data", "distilleries_info", "distillery_slug"),
]

