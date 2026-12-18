from pathlib import Path
import pandas as pd

SILVER_DIR = Path("data/silver")
EXPECTED_MONTHS = 191 #Förväntade månader med data efter silver.py

# Kopplar alla filnamn till de kolumner som måste vara unika
PRIMARY_KEYS = {
    "fx_monthly": ["date_key"],
    "market_monthly": ["date_key"],
    "auctions_info": ["auction_slug"],
    "auctions_data": ["date_key", "auction_slug"], # Båda dessa kolumner måste i kombination vara unika.
    "distilleries_info": ["distillery_slug"],
    "distilleries_data": ["date_key", "distillery_slug"],
}

# Dessa kolumner får ha NaN i sig. 
NULLABLE_COLS = {
    "auctions_info": ["url", "base_currency"],
    "distilleries_data": ["winning_bid_min_gbp", "winning_bid_min_sek"],
}

# Kopplar varje faktatabell till respektive info-tabell via korrekt slug.
FACT_CHECKS = [
    ("auctions_data", "auctions_info", "auction_slug"),
    ("distilleries_data", "distilleries_info", "distillery_slug"),
]



def validate_silver():
    errors = [] # Samla errors så man ser alla errors innan den stoppas av första fel. 
    tables = {}

    for name in PRIMARY_KEYS:
        tables[name] = pd.read_parquet(SILVER_DIR / f"{name}.parquet") #Läs in alla parquet filer.

    # Checka att det är rätt antal månader...
    for name in ["fx_monthly", "market_monthly"]:
        if len(tables[name]) != EXPECTED_MONTHS:
            errors.append(f"{name} har {len(tables[name])} rader, förväntade {EXPECTED_MONTHS}")


    # Checka duplicates i PRIMARY_KEYS tabellerna. 
    for name, key_cols in PRIMARY_KEYS.items():
        df = tables[name]

        if df.duplicated(subset=key_cols).any():
            errors.append(f"{name} har dubbletter på {key_cols}")
            
        # Checka NaN fast utan att kolla i NULLABLE Columns. 
        check_df = df.drop(columns=NULLABLE_COLS.get(name, []))
        if check_df.isna().sum().sum() > 0:
            errors.append(f"{name} har saknade värden")

    # Kolla så att dessa 3 kolumners motsvarande slug finns med i andra info tabellen. 
    for fact_name, info_name, key_col in FACT_CHECKS:
        fact_df = tables[fact_name]
        info_df = tables[info_name]

        # If satsen ska bara köras om minst 1 slug saknas i info tabellen.
        if not fact_df[key_col].isin(info_df[key_col]).all():
            errors.append(f"{fact_name} har {key_col} som saknas i {info_name}")
        if (fact_df["lots_count"] <= 0).any():
            errors.append(f"{fact_name} har lots_count <= 0") # Lots count måste ha minst 1. 

    # Se till att N/A försvann efter silver.py
    if (tables["auctions_info"]["base_currency"] == "N/A").any():
        errors.append("auctions_info har kvar 'N/A' i base_currency")

    if (tables["distilleries_data"]["winning_bid_min_gbp"] == 0).any():
        errors.append("distilleries_data har kvar 0 i winning_bid_min_gbp")

    # Ifall det finns errors visa alla fel. 
    if errors:
        raise ValueError("Validering av Silver misslyckades:\n- " + "\n- ".join(errors))

    print("Alla valideringar för silver lyckades")


if __name__ == "__main__":
    validate_silver()