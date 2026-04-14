import pandas as pd


def parse_height(h: str) -> float | None:
    """
    Parse UFC height string to total inches.
    
    Expected input format: "5' 11\"" (feet and inches)
    Output unit: total inches as float
    Returns None if format is unexpected or value is missing.
    """
    try:
        cleaned = str(h).replace('"', '').strip()
        parts = cleaned.split("'")
        if len(parts) != 2:
            return None
        feet = int(parts[0].strip())
        inches = int(parts[1].strip())
        return float(feet * 12 + inches)
    except (ValueError, IndexError):
        return None


def parse_reach(r: str) -> float | None:
    """
    Parse UFC reach string to inches as float.
    
    Expected input format: "72\"" (inches with quote symbol)
    Output unit: inches as float
    Returns None if format is unexpected or value is missing.
    """
    try:
        return float(str(r).replace('"', '').strip())
    except ValueError:
        return None


def parse_weight(w: str) -> float | None:
    """
    Parse UFC weight string to pounds as float.
    
    Expected input format: "155 lbs." 
    Output unit: pounds as float
    Returns None if format is unexpected or value is missing.
    """
    try:
        return float(str(w).replace('lbs.', '').strip())
    except ValueError:
        return None


def transform_fighters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and standardize raw fighter details DataFrame.

    Transformations applied:
    - Column names lowercased and spaces replaced with underscores
    - Rows with missing fighter name dropped
    - Height parsed from feet/inches string to total inches (float)
    - Reach parsed from inches string to float
    - Weight parsed from lbs string to float
    - DOB parsed to datetime

    Args:
        df: Raw fighter details DataFrame from extract layer

    Returns:
        Cleaned DataFrame with standardized columns and parsed values
    """
    df = df.copy()

    df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]

    df = df.dropna(subset=['fighter_name'])

    df['height_in'] = df['height'].apply(parse_height)
    df['reach_in'] = df['reach'].apply(parse_reach)
    df['weight_lbs'] = df['weight'].apply(parse_weight)
    df['dob'] = pd.to_datetime(df['dob'], errors='coerce')

    null_heights = df['height_in'].isna().sum()
    null_reaches = df['reach_in'].isna().sum()
    null_weights = df['weight_lbs'].isna().sum()

    print(f"Transformed {len(df)} fighter records")
    print(f"  Nulls after parsing — height: {null_heights}, reach: {null_reaches}, weight: {null_weights}")

    return df


def transform_fights(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and standardize raw fight data DataFrame.

    Transformations applied:
    - Column names lowercased and spaces replaced with underscores
    - Date parsed to datetime
    - Rows missing both fighter names dropped

    Args:
        df: Raw fight data DataFrame from extract layer

    Returns:
        Cleaned DataFrame with standardized columns and parsed dates
    """
    df = df.copy()

    df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]

    df['date'] = pd.to_datetime(df['date'], errors='coerce')

    if 'title_bout' in df.columns:
        df['title_bout'] = df['title_bout'].str.strip().str.lower().map({'t': True, 'f': False})

    df = df.dropna(subset=['r_fighter', 'b_fighter'])

    print(f"Transformed {len(df)} fight records")

    return df