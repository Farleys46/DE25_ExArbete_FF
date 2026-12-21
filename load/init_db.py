import os
from pathlib import Path
import psycopg
from dotenv import load_dotenv

SCHEMA_PATH = Path("sql/schema.sql")

def init_db():
    load_dotenv()
    database_url = os.getenv("DATABASE_URL")
    
    if not database_url:
        raise ValueError("DATABASE_URL saknas elr är fel i .env")
    
    # Tar bort SQLAlchemy prefix så samma URL från env används.
    psycopg_url = database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    
    # Connecta till postgres DB
    with psycopg.connect(psycopg_url) as conn:
        conn.execute(schema_sql)
        
    print("DataBase schema created successfully.")
    
if __name__ == "__main__":
    init_db()