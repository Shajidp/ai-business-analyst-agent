# =============================================================================
# AI Business Analyst Agent
# File: src/chart_engine.py
# Purpose: Creates Plotly charts from the EDA results.
# =============================================================================

"""
chart_engine.py

This module creates interactive Plotly charts for the AI Business Analyst Agent.

It uses the EDA results from src/eda_engine.py and turns them into charts that
can later be displayed in the Streamlit app.

Charts created:
- Revenue by Region
- Revenue by Product Category
- Profit by Product Category
- Monthly Revenue Trend
"""

import plotly.express as px


def create_eda_charts(eda_results):
    """
    Create Plotly charts from EDA results.

    Parameters:
        eda_results (dict): Dictionary returned by run_eda(df).

    Returns:
        dict: Dictionary containing Plotly charts or None if unavailable.
    """

    charts = {
        "revenue_by_region_chart": None,
        "revenue_by_category_chart": None,
        "profit_by_category_chart": None,
        "monthly_revenue_chart": None
    }

    # -------------------------------------------------------------------------
    # Chart 1: Revenue by Region
    # -------------------------------------------------------------------------
    try:
        revenue_by_region = eda_results.get("revenue_by_region")

        if revenue_by_region is not None and not revenue_by_region.empty:
            fig = px.bar(
                revenue_by_region,
                x="Region",
                y="Total Revenue",
                title="Revenue by Region",
                text="Total Revenue",
                color="Region",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            fig.update_traces(
                texttemplate="%{text:,.2f}",
                textposition="outside"
            )

            fig.update_layout(
                title_x=0.5,
                xaxis_title="Region",
                yaxis_title="Total Revenue",
                showlegend=False,
                height=450
            )

            charts["revenue_by_region_chart"] = fig

    except Exception:
        charts["revenue_by_region_chart"] = None

    # -------------------------------------------------------------------------
    # Chart 2: Revenue by Product Category
    # -------------------------------------------------------------------------
    try:
        revenue_by_category = eda_results.get("revenue_by_category")

        if revenue_by_category is not None and not revenue_by_category.empty:
            fig = px.bar(
                revenue_by_category,
                x="Product_Category",
                y="Total Revenue",
                title="Revenue by Product Category",
                text="Total Revenue",
                color="Product_Category",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )

            fig.update_traces(
                texttemplate="%{text:,.2f}",
                textposition="outside"
            )

            fig.update_layout(
                title_x=0.5,
                xaxis_title="Product Category",
                yaxis_title="Total Revenue",
                showlegend=False,
                height=450
            )

            charts["revenue_by_category_chart"] = fig

    except Exception:
        charts["revenue_by_category_chart"] = None

    # -------------------------------------------------------------------------
    # Chart 3: Profit by Product Category
    # -------------------------------------------------------------------------
    try:
        profit_by_category = eda_results.get("profit_by_category")

        if profit_by_category is not None and not profit_by_category.empty:
            fig = px.bar(
                profit_by_category,
                x="Product_Category",
                y="Total Profit",
                title="Profit by Product Category",
                text="Total Profit",
                color="Product_Category",
                color_discrete_sequence=px.colors.qualitative.Safe
            )

            fig.update_traces(
                texttemplate="%{text:,.2f}",
                textposition="outside"
            )

            fig.update_layout(
                title_x=0.5,
                xaxis_title="Product Category",
                yaxis_title="Total Profit",
                showlegend=False,
                height=450
            )

            charts["profit_by_category_chart"] = fig

    except Exception:
        charts["profit_by_category_chart"] = None

    # -------------------------------------------------------------------------
    # Chart 4: Monthly Revenue Trend
    # -------------------------------------------------------------------------
    try:
        monthly_revenue = eda_results.get("monthly_revenue")

        if monthly_revenue is not None and not monthly_revenue.empty:
            fig = px.line(
                monthly_revenue,
                x="Month",
                y="Total Revenue",
                title="Monthly Revenue Trend",
                markers=True,
                color_discrete_sequence=["#2563EB"]
            )

            fig.update_traces(
                line=dict(width=3),
                marker=dict(size=8)
            )

            fig.update_layout(
                title_x=0.5,
                xaxis_title="Month",
                yaxis_title="Total Revenue",
                height=450
            )

            charts["monthly_revenue_chart"] = fig

    except Exception:
        charts["monthly_revenue_chart"] = None

    return charts