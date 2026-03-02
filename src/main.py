from src.extract import extract_fighters, extract_fights
from src.transform import transform_fighters, transform_fights
from src.load import get_connection, create_tables, load_fighters, load_fights

def main():
    """
    Orchestrates the full ETL pipeline:
    1. Extract raw data from CSVs
    2. Transform and clean the data
    3. Load into PostgreSQL
    """
    print("--- EXTRACT ---")
    raw_fighters = extract_fighters()
    raw_fights = extract_fights()

    print("\n--- TRANSFORM ---")
    clean_fighters = transform_fighters(raw_fighters)
    clean_fights = transform_fights(raw_fights)

    print("\n--- LOAD ---")
    conn = get_connection()
    create_tables(conn)
    load_fighters(conn, clean_fighters)
    load_fights(conn, clean_fights)
    conn.close()

    print("\nPipeline complete.")


if __name__ == "__main__":
    main()