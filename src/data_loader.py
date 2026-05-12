# =============================================================================
# AI Business Analyst Agent
# File: src/data_loader.py
# Purpose: Handles file upload detection and loading for CSV and Excel files.
# =============================================================================

"""
data_loader.py

This module loads uploaded business data files into the app.

It supports:
- CSV files
- Excel files

The loaded data is returned as a pandas DataFrame.
"""

import pandas as pd


def load_data(uploaded_file):
    """
    Detect the uploaded file type and load it into a pandas DataFrame.

    Parameters:
        uploaded_file: File uploaded through Streamlit.

    Returns:
        pandas.DataFrame: Loaded dataset.

    Raises:
        ValueError: If the uploaded file type is not supported.
    """

    file_name = uploaded_file.name
    file_extension = file_name.split(".")[-1].lower()

    if file_extension == "csv":
        df = pd.read_csv(uploaded_file)

    elif file_extension in ["xlsx", "xls"]:
        df = pd.read_excel(uploaded_file)

    else:
        raise ValueError(
            f"Unsupported file type: '.{file_extension}'. "
            "Please upload a CSV, XLSX, or XLS file."
        )

    return df