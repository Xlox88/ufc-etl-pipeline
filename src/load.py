import psycopg2
import pandas as pd
from psycopg2.extras import execute_values
import os
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """
    Create and return a PostgreSQL connection using credentials from .env.

    Returns:
        psycopg2 connection object
    """
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def create_tables(conn):
    """
    Create fighters and fights tables if they don't already exist.

    Args:
        conn: active psycopg2 connection
    """
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS fighters (
                fighter_name TEXT PRIMARY KEY,
                height_in FLOAT,
                reach_in FLOAT,
                weight_lbs FLOAT,
                stance TEXT,
                dob DATE
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS fights (
                id SERIAL PRIMARY KEY,
                r_fighter TEXT,
                b_fighter TEXT,
                winner TEXT,
                date DATE,
                location TEXT,
                title_bout BOOLEAN
            );
        """)
        conn.commit()
    print("Tables created or already exist")


def load_fighters(conn, df: pd.DataFrame):
    """
    Insert transformed fighter records into the fighters table.
    Skips duplicates on conflict.

    Args:
        conn: active psycopg2 connection
        df: transformed fighters DataFrame
    """
    rows = [
        (
            row['fighter_name'],
            row['height_in'] if pd.notna(row['height_in']) else None,
            row['reach_in'] if pd.notna(row['reach_in']) else None,
            row['weight_lbs'] if pd.notna(row['weight_lbs']) else None,
            row['stance'] if pd.notna(row['stance']) else None,
            row['dob'] if pd.notna(row['dob']) else None,
        )
        for _, row in df.iterrows()
    ]

    with conn.cursor() as cur:
        execute_values(cur, """
            INSERT INTO fighters (fighter_name, height_in, reach_in, weight_lbs, stance, dob)
            VALUES %s
            ON CONFLICT (fighter_name) DO NOTHING;
        """, rows)
        conn.commit()
    print(f"Loaded {len(rows)} fighter records")


def load_fights(conn, df: pd.DataFrame):
    """
    Insert transformed fight records into the fights table.

    Args:
        conn: active psycopg2 connection
        df: transformed fights DataFrame
    """
    df = df.copy()
    cols = [c.lower() for c in df.columns]
    df.columns = cols

    df['title_bout'] = df['fight_type'].str.contains('Title', na=False)

    # Replace NaN (float or string) with None so psycopg2 inserts NULL
    for col in ('winner', 'location'):
        if col in df.columns:
            df[col] = df[col].where(df[col].notna() & (df[col] != 'NaN'), other=None)
    df['date'] = df['date'].where(df['date'].notna(), None)

    rows = list(zip(
        df['r_fighter'],
        df['b_fighter'],
        [None if pd.isna(v) else v for v in df['winner']] if 'winner' in df.columns else [None] * len(df),
        [None if pd.isna(v) else v for v in df['date']],
        [None if pd.isna(v) else v for v in df['location']] if 'location' in df.columns else [None] * len(df),
        df['title_bout'],
    ))

    with conn.cursor() as cur:
        cur.execute("DELETE FROM fights;")
        execute_values(cur, """
            INSERT INTO fights (r_fighter, b_fighter, winner, date, location, title_bout)
            VALUES %s;
        """, rows)
        conn.commit()
    print(f"Loaded {len(rows)} fight records")