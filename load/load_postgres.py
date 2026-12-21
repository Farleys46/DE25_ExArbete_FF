import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

GOLD_DIR = Path("data/gold")

# Load order men med FCT tabellerna sist. pga av foreign keys
LOAD_ORDER = [
    "dim_date",
    "dim_auction_house",
    "dim_distillery",
    "fact_auction_monthly",
    "fact_distillery_monthly",
    "fact_market_monthly",
]

# Ladda in gold datan till databasen i Postgres
def load_gold_to_postgres():
    load_dotenv()
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL saknas i .env")

    engine = create_engine(database_url)
    table_list = ", ".join(f"gold.{name}" for name in LOAD_ORDER)

    # TRUNCATE så jag kan köra scriptet igen utan att de blir duplicates. 
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE TABLE {table_list} CASCADE"))

        # Loopa igenom för att ladda in varje tabell
        for name in LOAD_ORDER:
            df = pd.read_parquet(GOLD_DIR / f"{name}.parquet")

            if "date_key" in df.columns:
                df["date_key"] = df["date_key"].dt.date

            # Skickar in raderna i chunks, 1000 rader åt gången.
            df.to_sql(
                name=name,
                con=conn,
                schema="gold",
                if_exists="append",
                index=False,
                method="multi",
                chunksize=1000,
            )
            print(f"gold.{name} laddad med ({len(df)} rader)")


if __name__ == "__main__":
    load_gold_to_postgres()