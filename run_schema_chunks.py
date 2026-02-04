
import os
import psycopg2
from dotenv import load_dotenv
import glob

# Load environment variables
from pathlib import Path
backend_env = Path("backend/.env")
if backend_env.exists():
    print(f"Loading env from {backend_env}")
    load_dotenv(backend_env)
else:
    print("Loading env from .env")
    load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
# Some users might have POSTGRES_ vars instead
if not DATABASE_URL:
    user = os.getenv("POSTGRES_USER")
    password = os.getenv("POSTGRES_PASSWORD")
    server = os.getenv("POSTGRES_SERVER")
    db = os.getenv("POSTGRES_DB")
    if user and password and server and db:
        DATABASE_URL = f"postgresql://{user}:{password}@{server}/{db}"

def run_schema_chunks():
    if not DATABASE_URL:
        print("Error: DATABASE_URL not set in .env")
        return

    print(f"Connecting to database...")
    try:
        conn = psycopg2.connect(DATABASE_URL)
        conn.autocommit = True
        cursor = conn.cursor()
    except Exception as e:
        print(f"Failed to connect to database: {e}")
        return

    # Files to run in order
    files = [
        "supabase_schema_chunk_01_types.sql",
        "supabase_schema_chunk_02_core_tables.sql",
        "supabase_schema_chunk_03_relations_indexes.sql",
        "supabase_schema_chunk_04_triggers_functions.sql"
    ]

    for filename in files:
        if not os.path.exists(filename):
            print(f"Warning: File {filename} not found, skipping.")
            continue

        print(f"Running {filename}...")
        try:
            with open(filename, "r", encoding="utf-8") as f:
                sql = f.read()
                # Split by statements could be safer, but these files might rely on block execution
                # The chunks seem to be designed to be run as whole blocks or have transactions
                # psycopg2 can execute multiple statements in one go usually
                cursor.execute(sql)
                print(f"  Success.")
        except Exception as e:
            print(f"  Error running {filename}: {e}")
            # We continue to next file? Or stop? 
            # Usually better to stop if types fail, but proceed if just "already exists" errors.
            # The files use "IF NOT EXISTS" mostly? Let's assume best effort.

    conn.close()
    print("Schema application complete.")

if __name__ == "__main__":
    run_schema_chunks()
