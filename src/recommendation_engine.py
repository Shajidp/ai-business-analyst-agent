# =============================================================================
# AI Business Analyst Agent
# File: src/recommendation_engine.py
# Purpose: Generates rule-based business recommendations from the insights
#          list produced by insight_engine.py and the data quality report
#          from data_quality.py. No paid APIs or external AI services used.
# =============================================================================

"""
recommendation_engine.py

This module generates actionable, rule-based business recommendations based
on the insights produced by insight_engine.py and the data quality report
from data_quality.py.

Each recommendation includes a title, a specific action to take, the reason
behind the recommendation, a business category, and a priority level.

All logic is rule-based — no AI APIs or external LLM keys are used.
Recommendations are written in business-friendly language suitable for
non-technical stakeholders, analysts, and portfolio presentations.

The output of this module is used by the Streamlit app to display the
Recommendations section.
"""


def generate_recommendations(insights, quality_report):
    """
    Generates a list of rule-based business recommendations.

    Parameters:
        insights (list): List of insight dictionaries from generate_insights().
                         Each dict has: title, description, category, priority.
        quality_report (dict): Dictionary from check_data_quality().
                               Expected keys: quality_score, total_missing,
                               duplicate_count, missing_percentage,
                               duplicate_percentage.

    Returns:
        list: A list of recommendation dictionaries, each containing:
              - title    (str)
              - action   (str): The specific step to take
              - reason   (str): Why this action is recommended
              - category (str)
              - priority (str): "High", "Medium", or "Low"
    """

    # Initialise empty list for recommendations
    recommendations = []

    # Keep track of titles already added to avoid duplicates
    added_titles = set()

    # -------------------------------------------------------------------------
    # HELPER: Add a recommendation only if its title has not been added before
    # -------------------------------------------------------------------------
    def add_recommendation(title, action, reason, category, priority):
        if title not in added_titles:
            recommendations.append({
                "title":    title,
                "action":   action,
                "reason":   reason,
                "category": category,
                "priority": priority
            })
            added_titles.add(title)

    # =========================================================================
    # BLOCK 1: DATA QUALITY RECOMMENDATIONS
    # Based directly on the quality report, not on insight categories.
    # =========================================================================

    quality_score    = quality_report.get("quality_score", 100)
    total_missing    = quality_report.get("total_missing", 0)
    missing_pct      = quality_report.get("missing_percentage", 0)
    duplicate_count  = quality_report.get("duplicate_count", 0)
    duplicate_pct    = quality_report.get("duplicate_percentage", 0)

    # --- Low quality score ---
    if quality_score < 80:
        add_recommendation(
            title="Clean the Dataset Before Making Business Decisions",
            action=(
                "Conduct a full data cleaning exercise before using this dataset "
                "for reporting, forecasting, or strategic decision-making."
            ),
            reason=(
                f"The dataset received a quality score of {quality_score}/100. "
                "Decisions based on low-quality data risk being inaccurate or "
                "misleading. Establishing a clean baseline is essential for "
                "reliable analysis."
            ),
            category="Data Quality",
            priority="High"
        )

    # --- Missing values ---
    if total_missing > 0:
        add_recommendation(
            title="Review and Resolve Incomplete Records",
            action=(
                "Identify the source of missing values, then either fill them "
                "using appropriate methods (e.g. averages, defaults) or remove "
                "the affected rows if they cannot be recovered."
            ),
            reason=(
                f"{total_missing} missing value(s) were found ({missing_pct}% of "
                "all data cells). Incomplete records can skew aggregations such as "
                "total revenue, average order value, and customer counts."
            ),
            category="Data Quality",
            priority="High" if missing_pct >= 5 else "Medium"
        )

    # --- Duplicate rows ---
    if duplicate_count > 0:
        add_recommendation(
            title="Remove Duplicate Rows to Ensure Accurate Reporting",
            action=(
                "Audit the dataset for fully duplicated rows and remove them. "
                "Investigate the upstream data pipeline to understand why duplicates "
                "are being introduced."
            ),
            reason=(
                f"{duplicate_count} duplicate row(s) were found ({duplicate_pct}% "
                "of total rows). Duplicate records inflate metrics such as total "
                "revenue and units sold, which can lead to overestimated KPIs."
            ),
            category="Data Quality",
            priority="High" if duplicate_pct >= 5 else "Medium"
        )

    # =========================================================================
    # BLOCK 2: RECOMMENDATIONS DERIVED FROM INSIGHT CATEGORIES
    # Loop through each insight and map its category to a recommendation.
    # =========================================================================

    for insight in insights:

        category    = insight.get("category", "")
        priority    = insight.get("priority", "Low")
        title_text  = insight.get("title", "")
        description = insight.get("description", "")

        # ---------------------------------------------------------------------
        # REVENUE INSIGHTS → Revenue Growth recommendation
        # ---------------------------------------------------------------------
        if category == "Revenue" and priority == "High":
            add_recommendation(
                title="Protect and Grow Top Revenue Drivers",
                action=(
                    "Allocate additional marketing budget, sales resources, and "
                    "inventory capacity toward the highest-revenue regions and "
                    "product categories identified in the analysis."
                ),
                reason=(
                    "The analysis identified clear leaders in revenue by region and "
                    "product category. Reinforcing strength in these areas is the "
                    "fastest path to sustaining and growing overall revenue performance."
                ),
                category="Revenue Growth",
                priority="High"
            )

        # ---------------------------------------------------------------------
        # REVENUE CONCENTRATION RISK → Diversification recommendation
        # ---------------------------------------------------------------------
        if category == "Revenue" and "concentration" in title_text.lower():
            add_recommendation(
                title="Diversify Revenue Streams to Reduce Concentration Risk",
                action=(
                    "Develop and invest in underperforming product categories or "
                    "regions to reduce over-reliance on a single revenue source. "
                    "Consider promotions, partnerships, or new product lines."
                ),
                reason=(
                    "A high share of revenue from a single category or region "
                    "creates business vulnerability. If that segment underperforms, "
                    "overall business revenue will be disproportionately impacted."
                ),
                category="Risk Management",
                priority="High"
            )

        # ---------------------------------------------------------------------
        # PROFITABILITY INSIGHTS → Margin and pricing review recommendation
        # ---------------------------------------------------------------------
        if category == "Profitability" and "loss" in title_text.lower():
            add_recommendation(
                title="Conduct a Pricing and Cost Review for Loss-Making Categories",
                action=(
                    "Review the pricing strategy, discount levels, and cost of goods "
                    "for any product categories generating negative profit. "
                    "Consider price increases, cost reduction, or discontinuation."
                ),
                reason=(
                    "One or more product categories are generating negative profit. "
                    "Continuing to sell at a loss without intervention will erode "
                    "overall business margins and reduce financial sustainability."
                ),
                category="Profitability",
                priority="High"
            )

        if category == "Profitability" and "low-profit" in title_text.lower():
            add_recommendation(
                title="Improve Margins in Low-Profit Categories",
                action=(
                    "Analyse the cost structure and pricing of low-profit categories. "
                    "Test margin improvement strategies such as reducing discounts, "
                    "renegotiating supplier costs, or adjusting retail prices."
                ),
                reason=(
                    "Low-profit categories are underperforming relative to top "
                    "categories. Improving their margins — even incrementally — can "
                    "have a meaningful impact on overall business profitability."
                ),
                category="Profitability",
                priority="Medium"
            )

        # ---------------------------------------------------------------------
        # HIGH DISCOUNT RATE → Discount strategy review recommendation
        # ---------------------------------------------------------------------
        if category == "Profitability" and "discount" in title_text.lower():
            add_recommendation(
                title="Review and Optimise the Discounting Strategy",
                action=(
                    "Analyse which products, regions, or customer segments are "
                    "receiving the highest discounts. Set discount caps by category "
                    "and evaluate whether discounts are generating sufficient "
                    "incremental volume to justify the margin reduction."
                ),
                reason=(
                    "A high average discount rate is compressing profit margins. "
                    "Without a clear return on discounting (e.g. volume uplift or "
                    "customer acquisition), excessive discounts represent a direct "
                    "loss of profitability."
                ),
                category="Profitability",
                priority="Medium"
            )

        # ---------------------------------------------------------------------
        # CUSTOMER SEGMENT INSIGHTS → Retention and upsell recommendation
        # ---------------------------------------------------------------------
        if category == "Customer / Segment":
            add_recommendation(
                title="Focus Retention and Upselling on the Top Customer Segment",
                action=(
                    "Design targeted retention programmes, loyalty incentives, and "
                    "upselling campaigns specifically for the highest-revenue customer "
                    "segment identified in the analysis."
                ),
                reason=(
                    "The top customer segment contributes a significant share of "
                    "total revenue. Retaining these customers and increasing their "
                    "average order value is more cost-effective than acquiring new "
                    "customers and directly supports revenue growth."
                ),
                category="Customer Strategy",
                priority="Medium"
            )

        # ---------------------------------------------------------------------
        # PRODUCT INSIGHTS → Stock and promotion recommendation
        # ---------------------------------------------------------------------
        if category == "Product":
            add_recommendation(
                title="Prioritise Stock and Promotion for Best-Selling Products",
                action=(
                    "Ensure consistent stock availability for top-selling products. "
                    "Create targeted promotions or bundles featuring these products "
                    "to maximise their sales potential."
                ),
                reason=(
                    "Best-selling products by volume represent proven demand. "
                    "Stockouts or under-promotion of these products directly "
                    "translates to missed revenue opportunities."
                ),
                category="Product Strategy",
                priority="Medium"
            )

        # ---------------------------------------------------------------------
        # TIME TREND INSIGHTS → Trend investigation recommendation
        # ---------------------------------------------------------------------
        if category == "Time Trend" and priority == "High":

            if "declining" in title_text.lower():
                add_recommendation(
                    title="Investigate and Address the Declining Revenue Trend",
                    action=(
                        "Conduct a root cause analysis of the revenue decline by "
                        "examining performance across regions, product categories, "
                        "and customer segments. Develop a recovery plan with clear "
                        "targets and timelines."
                    ),
                    reason=(
                        "A sustained revenue decline is a critical business signal. "
                        "Early identification of the root cause — whether seasonal, "
                        "competitive, or operational — is essential to prevent "
                        "further deterioration."
                    ),
                    category="Risk Management",
                    priority="High"
                )

            elif "positive" in title_text.lower() or "growth" in title_text.lower():
                add_recommendation(
                    title="Capitalise on Positive Revenue Momentum",
                    action=(
                        "Identify the specific regions, products, or campaigns driving "
                        "revenue growth and scale those activities. Set stretch targets "
                        "for the next period to sustain the upward trend."
                    ),
                    reason=(
                        "Positive revenue momentum signals that current strategies "
                        "are working. Doubling down on successful drivers while the "
                        "trend is favourable will compound growth and strengthen "
                        "competitive position."
                    ),
                    category="Revenue Growth",
                    priority="High"
                )

    # =========================================================================
    # FALLBACK: If no recommendations were generated
    # =========================================================================
    if not recommendations:
        add_recommendation(
            title="Upload a Richer Dataset for Tailored Recommendations",
            action=(
                "Re-upload a dataset that includes standard business columns such as "
                "Revenue, Profit, Region, Product_Category, Customer_Segment, "
                "Units_Sold, Discount, and Order_Date."
            ),
            reason=(
                "The current dataset did not contain enough standard business columns "
                "to trigger specific recommendations. A more complete dataset will "
                "enable the engine to generate targeted, actionable guidance."
            ),
            category="Data Quality",
            priority="Low"
        )

    return recommendations