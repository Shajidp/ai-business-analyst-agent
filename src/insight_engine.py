# =============================================================================
# AI Business Analyst Agent
# File: src/insight_engine.py
# Purpose: Generates plain-language, rule-based business insights from the
#          uploaded dataset, EDA results, and data quality report.
#          No paid APIs or external AI services are used.
# =============================================================================

"""
insight_engine.py

This module generates rule-based business insights from an uploaded dataset.
It analyses EDA results and the data quality report to produce a list of
plain-language insight dictionaries, each with a title, description,
category, and priority level.

All logic is rule-based — no AI APIs or external LLM keys are used.
Insights are written in business-friendly language suitable for
non-technical stakeholders and portfolio presentations.

The output of this module is used by the Streamlit app to display the
Business Insights section.
"""

import pandas as pd


def generate_insights(df, eda_results, quality_report):
    """
    Generates a list of rule-based business insights from the dataset,
    EDA results, and data quality report.

    Parameters:
        df (pd.DataFrame): The uploaded business dataset.
        eda_results (dict): The dictionary returned by run_eda(df).
        quality_report (dict): The dictionary returned by check_data_quality(df).

    Returns:
        list: A list of insight dictionaries, each containing:
              - title (str)
              - description (str)
              - category (str)
              - priority (str): "High", "Medium", or "Low"
    """

    # Initialise an empty list to collect all insights
    insights = []

    # -------------------------------------------------------------------------
    # HELPER: Add an insight to the list cleanly
    # -------------------------------------------------------------------------
    def add_insight(title, description, category, priority):
        insights.append({
            "title": title,
            "description": description,
            "category": category,
            "priority": priority
        })

    # =========================================================================
    # BLOCK 1: DATA QUALITY INSIGHTS
    # Flag quality issues that could affect the reliability of analysis.
    # =========================================================================

    # --- Quality score below 80 ---
    quality_score = quality_report.get("quality_score", 100)
    if quality_score < 80:
        add_insight(
            title="Data Quality Needs Attention",
            description=(
                f"The dataset received a data quality score of {quality_score}/100. "
                "Lower scores indicate issues such as missing values, duplicates, or "
                "empty columns that may affect the reliability of any analysis or reporting."
            ),
            category="Data Quality",
            priority="High"
        )

    # --- Missing values warning ---
    total_missing = quality_report.get("total_missing", 0)
    missing_pct = quality_report.get("missing_percentage", 0)
    if total_missing > 0:
        add_insight(
            title="Missing Values Detected",
            description=(
                f"{total_missing} missing value(s) were found, representing "
                f"{missing_pct}% of all data cells. Missing data can lead to "
                "inaccurate aggregations and misleading business reports. "
                "Consider reviewing and cleaning these records before presenting results."
            ),
            category="Data Quality",
            priority="High" if missing_pct >= 5 else "Medium"
        )

    # --- Duplicate rows warning ---
    duplicate_count = quality_report.get("duplicate_count", 0)
    duplicate_pct = quality_report.get("duplicate_percentage", 0)
    if duplicate_count > 0:
        add_insight(
            title="Duplicate Rows Found",
            description=(
                f"{duplicate_count} duplicate row(s) were detected "
                f"({duplicate_pct}% of total rows). Duplicate records can inflate "
                "revenue totals, distort customer counts, and produce misleading KPIs. "
                "Removing duplicates is recommended before further analysis."
            ),
            category="Data Quality",
            priority="High" if duplicate_pct >= 5 else "Medium"
        )

    # =========================================================================
    # BLOCK 2: REVENUE INSIGHTS
    # Analyse revenue patterns across regions, categories, and time.
    # =========================================================================

    # --- Top revenue region ---
    revenue_by_region = eda_results.get("revenue_by_region")
    if revenue_by_region is not None and not revenue_by_region.empty:
        top_region = revenue_by_region.iloc[0]["Region"]
        top_region_revenue = revenue_by_region.iloc[0]["Total Revenue"]
        total_revenue = revenue_by_region["Total Revenue"].sum()
        region_share = round((top_region_revenue / total_revenue) * 100, 1) \
            if total_revenue > 0 else 0

        add_insight(
            title=f"Top Revenue Region: {top_region}",
            description=(
                f"The {top_region} region generates the highest revenue at "
                f"{top_region_revenue:,.2f}, accounting for {region_share}% of "
                "total revenue across all regions. This region represents a key "
                "market and may warrant increased investment or resource allocation."
            ),
            category="Revenue",
            priority="High"
        )

    # --- Top revenue product category ---
    revenue_by_category = eda_results.get("revenue_by_category")
    if revenue_by_category is not None and not revenue_by_category.empty:
        top_cat = revenue_by_category.iloc[0]["Product_Category"]
        top_cat_revenue = revenue_by_category.iloc[0]["Total Revenue"]
        total_revenue_cat = revenue_by_category["Total Revenue"].sum()
        cat_share = round((top_cat_revenue / total_revenue_cat) * 100, 1) \
            if total_revenue_cat > 0 else 0

        add_insight(
            title=f"Top Revenue Category: {top_cat}",
            description=(
                f"'{top_cat}' is the highest-revenue product category, generating "
                f"{top_cat_revenue:,.2f} and contributing {cat_share}% of total revenue. "
                "This category is a core revenue driver and should be closely monitored "
                "for performance trends."
            ),
            category="Revenue",
            priority="High"
        )

        # --- Revenue concentration warning ---
        # If one category drives more than 50% of revenue, flag dependency risk
        if cat_share >= 50:
            add_insight(
                title="Revenue Concentration Risk Detected",
                description=(
                    f"'{top_cat}' contributes {cat_share}% of total revenue, indicating "
                    "a high dependency on a single product category. This concentration "
                    "may pose a business risk if demand for this category declines. "
                    "Consider diversifying revenue streams across other categories."
                ),
                category="Revenue",
                priority="High"
            )

    # =========================================================================
    # BLOCK 3: PROFITABILITY INSIGHTS
    # =========================================================================

    # --- Top profit product category ---
    profit_by_category = eda_results.get("profit_by_category")
    if profit_by_category is not None and not profit_by_category.empty:
        top_profit_cat = profit_by_category.iloc[0]["Product_Category"]
        top_profit_val = profit_by_category.iloc[0]["Total Profit"]

        # Check if the least profitable category has negative or very low profit
        bottom_profit_cat = profit_by_category.iloc[-1]["Product_Category"]
        bottom_profit_val = profit_by_category.iloc[-1]["Total Profit"]

        add_insight(
            title=f"Most Profitable Category: {top_profit_cat}",
            description=(
                f"'{top_profit_cat}' delivers the highest total profit of "
                f"{top_profit_val:,.2f}. This category should be prioritised in "
                "sales, marketing, and inventory planning to maximise overall "
                "business profitability."
            ),
            category="Profitability",
            priority="High"
        )

        # Flag if bottom category has negative profit
        if bottom_profit_val < 0:
            add_insight(
                title=f"Loss-Making Category Detected: {bottom_profit_cat}",
                description=(
                    f"'{bottom_profit_cat}' is generating a negative profit of "
                    f"{bottom_profit_val:,.2f}. This may be caused by excessive "
                    "discounts, high costs, or low pricing. A strategic review of "
                    "this category's pricing and cost structure is recommended."
                ),
                category="Profitability",
                priority="High"
            )
        elif bottom_profit_val < top_profit_val * 0.2:
            add_insight(
                title=f"Low-Profit Category: {bottom_profit_cat}",
                description=(
                    f"'{bottom_profit_cat}' is the least profitable category with a "
                    f"total profit of {bottom_profit_val:,.2f}, which is significantly "
                    "lower than the top category. Reviewing pricing, discount levels, "
                    "and cost structure for this category could improve overall margins."
                ),
                category="Profitability",
                priority="Medium"
            )

    # =========================================================================
    # BLOCK 4: TIME TREND INSIGHTS
    # =========================================================================

    # --- Monthly revenue trend direction ---
    monthly_revenue = eda_results.get("monthly_revenue")
    if monthly_revenue is not None and len(monthly_revenue) >= 2:
        first_month_revenue = monthly_revenue.iloc[0]["Total Revenue"]
        last_month_revenue = monthly_revenue.iloc[-1]["Total Revenue"]
        num_months = len(monthly_revenue)

        if last_month_revenue > first_month_revenue:
            change_pct = round(
                ((last_month_revenue - first_month_revenue) / first_month_revenue) * 100, 1
            ) if first_month_revenue > 0 else 0
            add_insight(
                title="Revenue Trend: Positive Growth",
                description=(
                    f"Revenue has grown over the {num_months}-month period covered "
                    f"by this dataset, increasing by {change_pct}% from the first to "
                    "the most recent month. This positive trend suggests improving "
                    "sales performance or successful business initiatives."
                ),
                category="Time Trend",
                priority="High"
            )
        elif last_month_revenue < first_month_revenue:
            change_pct = round(
                ((first_month_revenue - last_month_revenue) / first_month_revenue) * 100, 1
            ) if first_month_revenue > 0 else 0
            add_insight(
                title="Revenue Trend: Declining",
                description=(
                    f"Revenue has declined over the {num_months}-month period, "
                    f"falling by {change_pct}% from the first to the most recent month. "
                    "This warrants further investigation into potential causes such as "
                    "reduced demand, seasonal effects, or competitive pressure."
                ),
                category="Time Trend",
                priority="High"
            )
        else:
            add_insight(
                title="Revenue Trend: Stable",
                description=(
                    f"Revenue has remained relatively stable across the {num_months} "
                    "months in this dataset. While stability is positive, exploring "
                    "growth opportunities in top-performing regions and categories "
                    "may help drive future revenue increases."
                ),
                category="Time Trend",
                priority="Medium"
            )

    # =========================================================================
    # BLOCK 5: DISCOUNT INSIGHTS
    # =========================================================================

    # --- High average discount warning ---
    if "Discount" in df.columns:
        avg_discount = df["Discount"].mean()
        avg_discount_pct = round(avg_discount * 100, 1) \
            if avg_discount <= 1 else round(avg_discount, 1)

        if avg_discount_pct >= 10:
            add_insight(
                title="High Average Discount Rate",
                description=(
                    f"The average discount across all orders is {avg_discount_pct}%. "
                    "High discount rates can significantly erode profit margins. "
                    "It is advisable to review the discounting strategy and evaluate "
                    "whether discounts are driving sufficient volume to justify the "
                    "reduction in margin."
                ),
                category="Profitability",
                priority="Medium"
            )

    # =========================================================================
    # BLOCK 6: CUSTOMER SEGMENT INSIGHTS
    # =========================================================================

    # --- Top customer segment by revenue ---
    if "Customer_Segment" in df.columns and "Revenue" in df.columns:
        segment_revenue = (
            df.groupby("Customer_Segment")["Revenue"]
            .sum()
            .reset_index()
            .rename(columns={"Revenue": "Total Revenue"})
            .sort_values(by="Total Revenue", ascending=False)
            .reset_index(drop=True)
        )

        if not segment_revenue.empty:
            top_segment = segment_revenue.iloc[0]["Customer_Segment"]
            top_segment_revenue = segment_revenue.iloc[0]["Total Revenue"]
            total_rev = segment_revenue["Total Revenue"].sum()
            segment_share = round((top_segment_revenue / total_rev) * 100, 1) \
                if total_rev > 0 else 0

            add_insight(
                title=f"Top Customer Segment: {top_segment}",
                description=(
                    f"The '{top_segment}' customer segment generates the highest revenue "
                    f"at {top_segment_revenue:,.2f}, representing {segment_share}% of "
                    "total revenue. Focusing retention, upselling, and service quality "
                    "efforts on this segment may yield the highest return."
                ),
                category="Customer / Segment",
                priority="Medium"
            )

    # =========================================================================
    # BLOCK 7: PRODUCT INSIGHTS
    # =========================================================================

    # --- Top selling product by units sold ---
    if "Product" in df.columns and "Units_Sold" in df.columns:
        product_units = (
            df.groupby("Product")["Units_Sold"]
            .sum()
            .reset_index()
            .sort_values(by="Units_Sold", ascending=False)
            .reset_index(drop=True)
        )

        if not product_units.empty:
            top_product = product_units.iloc[0]["Product"]
            top_product_units = int(product_units.iloc[0]["Units_Sold"])

            add_insight(
                title=f"Best-Selling Product: {top_product}",
                description=(
                    f"'{top_product}' is the best-selling product by volume, with "
                    f"{top_product_units:,} units sold. Ensuring consistent stock "
                    "availability, competitive pricing, and active promotion of this "
                    "product can help maintain and grow its sales performance."
                ),
                category="Product",
                priority="Medium"
            )

    # =========================================================================
    # FALLBACK: If no insights were generated
    # This handles datasets that do not contain standard business columns.
    # =========================================================================
    if not insights:
        add_insight(
            title="Dataset Loaded — Limited Business Columns Detected",
            description=(
                "The dataset was loaded successfully, but not enough standard business "
                "columns were found to generate specific insights. "
                "For richer analysis, consider uploading a dataset that includes columns "
                "such as Revenue, Profit, Region, Product_Category, Customer_Segment, "
                "Units_Sold, Discount, and Order_Date."
            ),
            category="Data Quality",
            priority="Low"
        )

    return insights