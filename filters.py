"""Data load, cleaning aur filtering ke functions."""
from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).parent / "data"


def load_data():
    """data folder ki pehli CSV file parhta hai."""
    return pd.read_csv(sorted(DATA_DIR.glob("*.csv"))[0])


def clean_data(df):
    df = df.copy()

    # 1. Missing values
    for col, value in {"children": 0, "country": "Unknown", "agent": 0, "company": 0}.items():
        if col in df.columns:
            df[col] = df[col].fillna(value)

    # 2. Ghalat rows: negative ya bohat bari price, aur bina guest wali booking
    if "adr" in df.columns:
        df = df[(df["adr"] >= 0) & (df["adr"] < 1000)]
    guests = [c for c in ["adults", "children", "babies"] if c in df.columns]
    if guests:
        df = df[df[guests].sum(axis=1) > 0]

    # 3. Year, month, day ko mila kar aik date column
    parts = ["arrival_date_year", "arrival_date_month", "arrival_date_day_of_month"]
    if all(c in df.columns for c in parts):
        text = df[parts[0]].astype(str) + "-" + df[parts[1]].astype(str) + "-" + df[parts[2]].astype(str)
        df["arrival_date"] = pd.to_datetime(text, format="%Y-%B-%d")

    # Doosre dataset ke liye: jis column ke naam mein "date" ho usay date banao
    for col in df.columns:
        if "date" in col.lower() and not col.startswith("arrival_date_") and not pd.api.types.is_numeric_dtype(df[col]):
            converted = pd.to_datetime(df[col], errors="coerce")
            if converted.notna().mean() > 0.8:
                df[col] = converted
    return df.reset_index(drop=True)


def column_types(df):
    """Columns ko number, category aur date mein taqseem karta hai."""
    numbers = df.select_dtypes(include="number").columns.tolist()
    dates = df.select_dtypes(include="datetime").columns.tolist()
    categories = [c for c in df.columns if c not in numbers + dates]
    return numbers, categories, dates


def apply_filters(df, date_col=None, date_range=None, cat_col=None, cat_values=None,
                  num_col=None, num_range=None, multi_col=None, multi_values=None, search=""):
    """Har filter se aik True/False mask banta hai, aur sab ko & se jora jata hai."""
    mask = np.ones(len(df), dtype=bool)

    if date_col and date_range and len(date_range) == 2:
        start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
        mask &= df[date_col].between(start, end).to_numpy()
    if cat_col and cat_values:
        mask &= df[cat_col].isin(cat_values).to_numpy()
    if num_col and num_range:
        low, high = num_range
        # Slider poori range par ho to kuch filter na karo
        if low > df[num_col].min() or high < df[num_col].max():
            mask &= df[num_col].between(low, high).to_numpy()
    if multi_col and multi_values:
        mask &= df[multi_col].isin(multi_values).to_numpy()
    if search:
        _, categories, _ = column_types(df)
        found = np.zeros(len(df), dtype=bool)
        for col in categories:
            found |= df[col].astype(str).str.contains(search, case=False, regex=False).to_numpy()
        mask &= found
    return df[mask]
