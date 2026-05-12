# =============================================================================
# AI Business Analyst Agent
# File: src/smart_chart_engine.py
# Purpose: Creates flexible Plotly charts using detected schema roles.
# =============================================================================

"""
smart_chart_engine.py

This module creates flexible charts for different business datasets.

Unlike chart_engine.py, which focuses on sales-style columns such as Revenue,
Region, Product_Category, and Order_Date, this module uses schema detection to
build charts from whatever business roles are detected.

Example:
- Purchase_Value by Country_Code
- Purchase_Value by Device_Type
- Average Rating by Device_Type
- Average Session_Duration by Device_Type
- Active_Status breakdown
- Monthly Purchase_Value trend

No paid APIs or external AI services are used.
"""

import pandas as pd
import plotly.express as px


def create_smart_charts(df, schema):
    """
    Creates flexible Plotly charts based on detected schema roles.

    Parameters:
        df (pd.DataFrame): The active analysis dataset.
        schema (dict): Output from detect_schema(df).

    Returns:
        dict: Dictionary of Plotly figures or None values.
    """

    charts = {
        "value_by_location_chart": None,
        "value_by_device_chart": None,
        "rating_by_device_chart": None,
        "duration_by_device_chart": None,
        "status_breakdown_chart": None,
        "monthly_value_trend_chart": None,
        "top_categories_chart": None
    }

    value_col = schema.get("value_col")
    location_col = schema.get("location_col")
    device_col = schema.get("device_col")
    rating_col = schema.get("rating_col")
    duration_col = schema.get("duration_col")
    status_col = schema.get("status_col")
    date_col = schema.get("date_col")
    category_col = schema.get("category_col")

    # -------------------------------------------------------------------------
    # CHART 1: Value by location
    # Example: Purchase_Value by Country_Code
    # -------------------------------------------------------------------------
    if value_col and location_col and value_col in df.columns and location_col in df.columns:
        try:
            chart_df = (
                df.groupby(location_col)[value_col]
                .sum()
                .reset_index()
                .rename(columns={value_col: "Total Value"})
                .sort_values(by="Total Value", ascending=False)
                .head(15)
            )

            charts["value_by_location_chart"] = px.bar(
                chart_df,
                x=location_col,
                y="Total Value",
                title=f"Total {value_col} by {location_col}",
                text="Total Value",
                color=location_col,
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            charts["value_by_location_chart"].update_traces(
                texttemplate="%{text:,.2f}",
                textposition="outside"
            )

            charts["value_by_location_chart"].update_layout(
                xaxis_title=location_col,
                yaxis_title=f"Total {value_col}",
                showlegend=False,
                title_x=0.5
            )

        except Exception:
            charts["value_by_location_chart"] = None

    # -------------------------------------------------------------------------
    # CHART 2: Value by device/channel
    # Example: Purchase_Value by Device_Type
    # -------------------------------------------------------------------------
    if value_col and device_col and value_col in df.columns and device_col in df.columns:
        try:
            chart_df = (
                df.groupby(device_col)[value_col]
                .sum()
                .reset_index()
                .rename(columns={value_col: "Total Value"})
                .sort_values(by="Total Value", ascending=False)
                .head(15)
            )

            charts["value_by_device_chart"] = px.bar(
                chart_df,
                x=device_col,
                y="Total Value",
                title=f"Total {value_col} by {device_col}",
                text="Total Value",
                color=device_col,
                color_discrete_sequence=px.colors.qualitative.Pastel
            )

            charts["value_by_device_chart"].update_traces(
                texttemplate="%{text:,.2f}",
                textposition="outside"
            )

            charts["value_by_device_chart"].update_layout(
                xaxis_title=device_col,
                yaxis_title=f"Total {value_col}",
                showlegend=False,
                title_x=0.5
            )

        except Exception:
            charts["value_by_device_chart"] = None

    # -------------------------------------------------------------------------
    # CHART 3: Average rating by device/channel
    # Example: Rating by Device_Type
    # -------------------------------------------------------------------------
    if rating_col and device_col and rating_col in df.columns and device_col in df.columns:
        try:
            chart_df = (
                df.groupby(device_col)[rating_col]
                .mean()
                .round(2)
                .reset_index()
                .rename(columns={rating_col: "Average Rating"})
                .sort_values(by="Average Rating", ascending=False)
            )

            charts["rating_by_device_chart"] = px.bar(
                chart_df,
                x=device_col,
                y="Average Rating",
                title=f"Average {rating_col} by {device_col}",
                text="Average Rating",
                color=device_col,
                color_discrete_sequence=px.colors.qualitative.Safe
            )

            charts["rating_by_device_chart"].update_traces(
                texttemplate="%{text:.2f}",
                textposition="outside"
            )

            charts["rating_by_device_chart"].update_layout(
                xaxis_title=device_col,
                yaxis_title=f"Average {rating_col}",
                showlegend=False,
                title_x=0.5
            )

        except Exception:
            charts["rating_by_device_chart"] = None

    # -------------------------------------------------------------------------
    # CHART 4: Average duration by device/channel
    # Example: Session_Duration by Device_Type
    # -------------------------------------------------------------------------
    if duration_col and device_col and duration_col in df.columns and device_col in df.columns:
        try:
            chart_df = (
                df.groupby(device_col)[duration_col]
                .mean()
                .round(2)
                .reset_index()
                .rename(columns={duration_col: "Average Duration"})
                .sort_values(by="Average Duration", ascending=False)
            )

            charts["duration_by_device_chart"] = px.bar(
                chart_df,
                x=device_col,
                y="Average Duration",
                title=f"Average {duration_col} by {device_col}",
                text="Average Duration",
                color=device_col,
                color_discrete_sequence=px.colors.qualitative.Set3
            )

            charts["duration_by_device_chart"].update_traces(
                texttemplate="%{text:,.2f}",
                textposition="outside"
            )

            charts["duration_by_device_chart"].update_layout(
                xaxis_title=device_col,
                yaxis_title=f"Average {duration_col}",
                showlegend=False,
                title_x=0.5
            )

        except Exception:
            charts["duration_by_device_chart"] = None

    # -------------------------------------------------------------------------
    # CHART 5: Status breakdown
    # Example: Active_Status distribution
    # -------------------------------------------------------------------------
    if status_col and status_col in df.columns:
        try:
            chart_df = (
                df[status_col]
                .value_counts(dropna=True)
                .reset_index()
            )

            chart_df.columns = [status_col, "Count"]

            charts["status_breakdown_chart"] = px.pie(
                chart_df,
                names=status_col,
                values="Count",
                title=f"{status_col} Breakdown",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )

            charts["status_breakdown_chart"].update_layout(
                title_x=0.5
            )

        except Exception:
            charts["status_breakdown_chart"] = None

    # -------------------------------------------------------------------------
    # CHART 6: Monthly value trend
    # Example: Monthly Purchase_Value trend from Timestamp
    # -------------------------------------------------------------------------
    if date_col and value_col and date_col in df.columns and value_col in df.columns:
        try:
            trend_df = df[[date_col, value_col]].copy()

            trend_df[date_col] = pd.to_datetime(
                trend_df[date_col],
                errors="coerce"
            )

            trend_df = trend_df.dropna(subset=[date_col])

            if not trend_df.empty:
                trend_df["Month"] = trend_df[date_col].dt.to_period("M").astype(str)

                chart_df = (
                    trend_df.groupby("Month")[value_col]
                    .sum()
                    .round(2)
                    .reset_index()
                    .rename(columns={value_col: "Total Value"})
                    .sort_values(by="Month")
                )

                charts["monthly_value_trend_chart"] = px.line(
                    chart_df,
                    x="Month",
                    y="Total Value",
                    title=f"Monthly {value_col} Trend",
                    markers=True,
                    color_discrete_sequence=["#2E86AB"]
                )

                charts["monthly_value_trend_chart"].update_traces(
                    line=dict(width=2.5),
                    marker=dict(size=8)
                )

                charts["monthly_value_trend_chart"].update_layout(
                    xaxis_title="Month",
                    yaxis_title=f"Total {value_col}",
                    title_x=0.5,
                    xaxis=dict(tickangle=45)
                )

        except Exception:
            charts["monthly_value_trend_chart"] = None

    # -------------------------------------------------------------------------
    # CHART 7: Value by category
    # General fallback for category columns.
    # -------------------------------------------------------------------------
    if value_col and category_col and value_col in df.columns and category_col in df.columns:
        try:
            chart_df = (
                df.groupby(category_col)[value_col]
                .sum()
                .reset_index()
                .rename(columns={value_col: "Total Value"})
                .sort_values(by="Total Value", ascending=False)
                .head(15)
            )

            charts["top_categories_chart"] = px.bar(
                chart_df,
                x=category_col,
                y="Total Value",
                title=f"Total {value_col} by {category_col}",
                text="Total Value",
                color=category_col,
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            charts["top_categories_chart"].update_traces(
                texttemplate="%{text:,.2f}",
                textposition="outside"
            )

            charts["top_categories_chart"].update_layout(
                xaxis_title=category_col,
                yaxis_title=f"Total {value_col}",
                showlegend=False,
                title_x=0.5
            )

        except Exception:
            charts["top_categories_chart"] = None

    return charts