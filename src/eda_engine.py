# =============================================================================
# AI Business Analyst Agent
# File: src/eda_engine.py
# Purpose: Performs automated exploratory data analysis on an uploaded dataset.
# =============================================================================

"""
eda_engine.py

This module runs automated Exploratory Data Analysis, also called EDA.

It creates:
- numeric summaries
- categorical summaries
- top category counts
- correlation matrix
- revenue by region
- revenue by product category
- profit by product category
- monthly revenue trend

This file only prepares the analysis results.
Charts will be added later in the Streamlit app.
"""

import pandas as pd
import numpy as np


def run_eda(df):
    """
    Run automated EDA on a pandas DataFrame.

    Parameters:
        df (pd.DataFrame): The uploaded dataset.

    Returns:
        dict: EDA results that can be displayed in Streamlit.
    """

    # Detect numeric columns
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()

    # Numeric summary
    if numeric_cols:
        numeric_summary = df[numeric_cols].describe().round(2)
    else:
        numeric_summary = pd.DataFrame()

    # Detect categorical/text columns
    categorical_cols = df.select_dtypes(include=["object"]).columns.tolist()

    # Categorical summary
    categorical_summary_rows = []

    for col in categorical_cols:
        value_counts = df[col].value_counts(dropna=True)

        if not value_counts.empty:
            most_common_value = value_counts.index[0]
            most_common_count = int(value_counts.iloc[0])
        else:
            most_common_value = "N/A"
            most_common_count = 0

        categorical_summary_rows.append({
            "Column": col,
            "Unique Values": int(df[col].nunique(dropna=True)),
            "Most Common Value": most_common_value,
            "Frequency": most_common_count
        })

    categorical_summary = pd.DataFrame(categorical_summary_rows)

    # Top 5 categories for each categorical column
    top_categories = {}

    for col in categorical_cols:
        top_5 = df[col].value_counts(dropna=True).head(5)

        top_categories[col] = pd.DataFrame({
            "Value": top_5.index,
            "Count": top_5.values
        }).reset_index(drop=True)

    # Correlation matrix for numeric columns
    if len(numeric_cols) >= 2:
        correlation_matrix = df[numeric_cols].corr().round(2)
    else:
        correlation_matrix = pd.DataFrame()

    # Revenue by region
    revenue_by_region = pd.DataFrame()

    if "Region" in df.columns and "Revenue" in df.columns:
        revenue_by_region = (
            df.groupby("Region")["Revenue"]
            .sum()
            .round(2)
            .reset_index()
            .rename(columns={"Revenue": "Total Revenue"})
            .sort_values(by="Total Revenue", ascending=False)
            .reset_index(drop=True)
        )

    # Profit by product category
    profit_by_category = pd.DataFrame()

    if "Product_Category" in df.columns and "Profit" in df.columns:
        profit_by_category = (
            df.groupby("Product_Category")["Profit"]
            .sum()
            .round(2)
            .reset_index()
            .rename(columns={"Profit": "Total Profit"})
            .sort_values(by="Total Profit", ascending=False)
            .reset_index(drop=True)
        )

    # Revenue by product category
    revenue_by_category = pd.DataFrame()

    if "Product_Category" in df.columns and "Revenue" in df.columns:
        revenue_by_category = (
            df.groupby("Product_Category")["Revenue"]
            .sum()
            .round(2)
            .reset_index()
            .rename(columns={"Revenue": "Total Revenue"})
            .sort_values(by="Total Revenue", ascending=False)
            .reset_index(drop=True)
        )

    # Monthly revenue trend
    monthly_revenue = pd.DataFrame()

    if "Order_Date" in df.columns and "Revenue" in df.columns:
        try:
            df_dates = df.copy()

            df_dates["Order_Date"] = pd.to_datetime(
                df_dates["Order_Date"],
                errors="coerce"
            )

            df_dates = df_dates.dropna(subset=["Order_Date"])

            df_dates["Month"] = df_dates["Order_Date"].dt.to_period("M").astype(str)

            monthly_revenue = (
                df_dates.groupby("Month")["Revenue"]
                .sum()
                .round(2)
                .reset_index()
                .rename(columns={"Revenue": "Total Revenue"})
                .sort_values(by="Month")
                .reset_index(drop=True)
            )

        except Exception:
            monthly_revenue = pd.DataFrame()

    # Store all EDA results in one dictionary
    eda_results = {
        "numeric_summary": numeric_summary,
        "categorical_summary": categorical_summary,
        "top_categories": top_categories,
        "correlation_matrix": correlation_matrix,
        "revenue_by_region": revenue_by_region,
        "profit_by_category": profit_by_category,
        "revenue_by_category": revenue_by_category,
        "monthly_revenue": monthly_revenue
    }

    return eda_results