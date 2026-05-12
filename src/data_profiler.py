# =============================================================================
# AI Business Analyst Agent
# File: src/data_profiler.py
# Purpose: Profiles an uploaded dataset and returns summary information.
# =============================================================================

"""
data_profiler.py

This module creates a simple profile of a pandas DataFrame.

It checks:
- number of rows
- number of columns
- column names
- column data types
- numeric columns
- categorical/text columns
- date-like columns
- missing values
- duplicate rows

The output is returned as a dictionary so it can be displayed in Streamlit.
"""

import pandas as pd


def profile_data(df):
    """
    Profile a pandas DataFrame.

    Parameters:
        df (pd.DataFrame): The uploaded dataset.

    Returns:
        dict: Summary information about the dataset.
    """

    # Basic dataset size
    num_rows, num_cols = df.shape

    # Column names
    column_names = df.columns.tolist()

    # Data types for each column
    column_dtypes = {
        col: str(df[col].dtype)
        for col in df.columns
    }

    # Detect numeric columns
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()

    # Detect text/object columns
    object_cols = df.select_dtypes(include=["object"]).columns.tolist()

    # Detect columns already stored as datetime
    existing_datetime_cols = df.select_dtypes(include=["datetime"]).columns.tolist()

    # Try to detect date-like columns from text/object columns
    date_like_cols = []
    categorical_cols = []

    for col in object_cols:
        try:
            converted = pd.to_datetime(df[col], errors="coerce")

            if len(df) > 0:
                success_rate = converted.notna().sum() / len(df)
            else:
                success_rate = 0

            if success_rate >= 0.8:
                date_like_cols.append(col)
            else:
                categorical_cols.append(col)

        except Exception:
            categorical_cols.append(col)

    # Add existing datetime columns to the date-like list
    for col in existing_datetime_cols:
        if col not in date_like_cols:
            date_like_cols.append(col)

    # Count missing values for every column
    missing_values = {
        col: int(df[col].isnull().sum())
        for col in df.columns
    }

    # Total missing values in the whole dataset
    total_missing = int(df.isnull().sum().sum())

    # Count duplicate rows
    duplicate_count = int(df.duplicated().sum())

    # Store everything in one dictionary
    profile = {
        "num_rows": num_rows,
        "num_cols": num_cols,
        "column_names": column_names,
        "column_dtypes": column_dtypes,
        "numeric_cols": numeric_cols,
        "num_numeric_cols": len(numeric_cols),
        "categorical_cols": categorical_cols,
        "num_categorical_cols": len(categorical_cols),
        "date_like_cols": date_like_cols,
        "num_date_like_cols": len(date_like_cols),
        "missing_values": missing_values,
        "total_missing": total_missing,
        "duplicate_count": duplicate_count
    }

    return profile