import warnings
from pathlib import Path

import pandas as pd


def load_csv(path: str) -> pd.DataFrame:
    """Load a CSV, handling common encoding issues and date columns."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    try:
        df = pd.read_csv(path, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding="latin-1")  # many Kaggle files need this

    df.columns = df.columns.str.strip()
    return _parse_dates(df)


def _parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Convert columns that look like dates (by name) into datetimes."""
    for col in df.columns:
        if not pd.api.types.is_numeric_dtype(df[col]) and any(
            hint in col.lower() for hint in ("date", "time")
        ):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                parsed = pd.to_datetime(df[col], errors="coerce")
            if parsed.notna().mean() > 0.9:  # only convert if most values parse
                df[col] = parsed
    return df


def profile_dataframe(df: pd.DataFrame, max_categories: int = 8) -> str:
    """Return a compact text summary of the dataframe for the LLM."""
    lines = [f"Rows: {len(df)}, Columns: {len(df.columns)}", "Columns:"]

    for col in df.columns:
        series = df[col]
        nulls = int(series.isna().sum())
        dtype = str(series.dtype)

        if pd.api.types.is_datetime64_any_dtype(series):
            detail = f"{series.min().date()} to {series.max().date()}"
        elif pd.api.types.is_numeric_dtype(series):
            detail = (
                f"min={series.min():.2f}, max={series.max():.2f}, "
                f"mean={series.mean():.2f}"
            )
        else:
            uniques = series.dropna().unique()
            if len(uniques) <= max_categories:
                detail = f"{len(uniques)} unique: {list(uniques)}"
            else:
                detail = f"{len(uniques)} unique, e.g. {list(uniques[:3])}"

        lines.append(f"- {col} ({dtype}): {detail}, nulls={nulls}")

    return "\n".join(lines)