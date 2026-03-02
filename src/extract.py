import pandas as pd
import os

RAW_DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'raw_fighter_details.csv')
RAW_FIGHTS_PATH = os.path.join(os.path.dirname(__file__), '..', 'raw_total_fight_data.csv')

def extract_fighters() -> pd.DataFrame:
    df = pd.read_csv(RAW_DATA_PATH)
    print(f"Extracted {len(df)} fighter records")
    return df

def extract_fights() -> pd.DataFrame:
    df = pd.read_csv(RAW_FIGHTS_PATH, sep=';')
    print(f"Extracted {len(df)} fight records")
    return df