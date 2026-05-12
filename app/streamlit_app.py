# =============================================================================
# AI Business Analyst Agent
# File: app/streamlit_app.py
# Purpose: Main entry point for the Streamlit web application.
# =============================================================================

import streamlit as st
import pandas as pd
import sys
import html
from pathlib import Path

# -----------------------------------------------------------------------------
# PATH SETUP
# Add the project root to Python's path so we can import from the src/ folder.
# -----------------------------------------------------------------------------
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.data_loader import load_data
from src.data_profiler import profile_data
from src.data_quality import check_data_quality
from src.data_cleaner import clean_data
from src.eda_engine import run_eda
from src.chart_engine import create_eda_charts
from src.insight_engine import generate_insights
from src.recommendation_engine import generate_recommendations
from src.report_generator import generate_excel_report
from src.schema_detector import detect_schema, schema_summary_to_dataframe
from src.smart_chart_engine import create_smart_charts
from src.ui_styles import load_custom_css, render_hero_section


# -----------------------------------------------------------------------------
# PAGE CONFIGURATION
# Must be the first Streamlit command.
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Business Analyst Agent",
    page_icon="📊",
    layout="wide"
)


# -----------------------------------------------------------------------------
# LOAD CUSTOM CSS
# -----------------------------------------------------------------------------
load_custom_css()


# -----------------------------------------------------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------------------------------------------------
st.sidebar.title("📂 Project Sections")

sidebar_sections = [
    "📤 Upload Data",
    "🔍 Data Profiling",
    "✅ Data Quality",
    "🧹 Data Cleaning Assistant",
    "🧠 Smart Schema Detection",
    "📈 Automated EDA",
    "💡 Business Insights",
    "🎯 Recommendations",
    "📥 Report Download"
]

selected_section = st.sidebar.radio(
    label="Navigate to:",
    options=sidebar_sections
)


# -----------------------------------------------------------------------------
# HELPER FUNCTION: Priority badge
# -----------------------------------------------------------------------------
def get_priority_badge(priority):
    badges = {
        "High": "🔴 High Priority",
        "Medium": "🟡 Medium Priority",
        "Low": "🔵 Low Priority"
    }
    return badges.get(priority, "⚪ Unknown Priority")


# -----------------------------------------------------------------------------
# HELPER FUNCTION: Escape text before placing inside HTML cards
# -----------------------------------------------------------------------------
def safe_text(value):
    """
    Escapes text before inserting it into custom HTML.
    This keeps the app safer when uploaded datasets contain unusual text.
    """
    return html.escape(str(value))


# -----------------------------------------------------------------------------
# HELPER FUNCTION: Quality label
# -----------------------------------------------------------------------------
def get_quality_label(quality):
    quality_grade = quality.get("quality_grade", "Unknown")

    if quality_grade == "Excellent":
        return "🟢 Excellent"
    elif quality_grade == "Good":
        return "🟢 Good"
    elif quality_grade == "Fair":
        return "🟡 Fair"
    elif quality_grade == "Poor":
        return "🟠 Poor"
    elif quality_grade == "Critical":
        return "🔴 Critical"
    else:
        return "⚪ Unknown"


# -----------------------------------------------------------------------------
# HELPER FUNCTION: Render quality report section
# -----------------------------------------------------------------------------
def render_quality_report(quality):
    score = quality["quality_score"]
    score_label = get_quality_label(quality)

    qcol1, qcol2, qcol3, qcol4 = st.columns(4)

    with qcol1:
        st.metric(
            label="🏅 Quality Score",
            value=f"{score} / 100",
            delta=score_label,
            delta_color="off"
        )

    with qcol2:
        st.metric(
            label="❓ Missing Data",
            value=f"{quality['missing_percentage']}%"
        )

    with qcol3:
        st.metric(
            label="♻️ Duplicate Rows",
            value=f"{quality['duplicate_percentage']}%"
        )

    with qcol4:
        st.metric(
            label="🗑️ Empty Columns",
            value=len(quality["empty_cols"])
        )

    st.divider()

    st.markdown("#### 🔎 Detailed Findings")

    left_col, right_col = st.columns(2)

    with left_col:
        st.markdown("**🗑️ Empty Columns**")
        if quality["empty_cols"]:
            st.warning(", ".join(quality["empty_cols"]))
        else:
            st.success("✅ None detected.")

        st.markdown("**➖ Numeric Columns with Negative Values**")
        if quality["negative_value_cols"]:
            st.warning(", ".join(quality["negative_value_cols"]))
        else:
            st.success("✅ None detected.")

    with right_col:
        st.markdown("**1️⃣ Single-Value Columns**")
        if quality["single_value_cols"]:
            st.warning(", ".join(quality["single_value_cols"]))
        else:
            st.success("✅ None detected.")

        st.markdown("**📉 Columns with 30%+ Missing Values**")
        if quality["high_missing_cols"]:
            for item in quality["high_missing_cols"]:
                st.warning(
                    f"{item['column']} — {item['missing_percentage']}% missing"
                )
        else:
            st.success("✅ None detected.")

    st.divider()

    st.markdown("#### 🧪 Real-World Quality Flags")

    rw_col1, rw_col2 = st.columns(2)

    with rw_col1:
        st.markdown("**Duplicate Transaction IDs**")
        duplicate_id_count = quality.get("duplicate_id_count", 0)
        if duplicate_id_count > 0:
            st.warning(f"{duplicate_id_count} duplicate transaction-level ID value(s) detected.")
        else:
            st.success("✅ None detected.")

        st.markdown("**Repeated Entity IDs**")
        repeated_entity_id_count = quality.get("repeated_entity_id_count", 0)
        if repeated_entity_id_count > 0:
            st.info(
                f"{repeated_entity_id_count} repeated user/customer ID value(s) detected. "
                "This may be normal for event-level or session-level datasets."
            )
        else:
            st.success("✅ None detected.")

        st.markdown("**Invalid Date/Time Columns**")
        invalid_date_columns = quality.get("invalid_date_columns", [])
        if invalid_date_columns:
            for item in invalid_date_columns:
                st.warning(
                    f"{item['column']}: {item['invalid_count']} invalid value(s), "
                    f"{item['invalid_percentage']}%."
                )
        else:
            st.success("✅ None detected.")

    with rw_col2:
        st.markdown("**Critical Negative Business Columns**")
        critical_negative_columns = quality.get("critical_negative_columns", [])
        if critical_negative_columns:
            for item in critical_negative_columns:
                st.warning(
                    f"{item['column']}: {item['negative_count']} negative value(s)."
                )
        else:
            st.success("✅ None detected.")

        st.markdown("**Numeric-Looking Text Columns**")
        numeric_like_text_columns = quality.get("numeric_like_text_columns", [])
        if numeric_like_text_columns:
            for item in numeric_like_text_columns:
                st.warning(
                    f"{item['column']}: {item['conversion_rate']}% convertible, "
                    f"{item['invalid_count']} invalid value(s)."
                )
        else:
            st.success("✅ None detected.")

        st.markdown("**Missing Important Business Fields**")
        missing_important_columns = quality.get("missing_important_columns", [])
        if missing_important_columns:
            for item in missing_important_columns:
                st.warning(
                    f"{item['column']}: {item['missing_count']} missing "
                    f"({item['missing_percentage']}%)."
                )
        else:
            st.success("✅ None detected.")

    st.divider()

    st.markdown("#### ⚠️ Quality Warnings")

    for warning in quality["warnings"]:
        if "No major data quality issues" in warning:
            st.success(warning)
        else:
            st.warning(warning)


# -----------------------------------------------------------------------------
# HERO SECTION
# -----------------------------------------------------------------------------
render_hero_section()


# -----------------------------------------------------------------------------
# FILE UPLOAD SECTION
# -----------------------------------------------------------------------------
st.subheader("📤 Upload Your Business Dataset")

uploaded_file = st.file_uploader(
    label="Upload a CSV or Excel file to get started:",
    type=["csv", "xlsx", "xls"]
)


# -----------------------------------------------------------------------------
# FILE PROCESSING AND DISPLAY
# -----------------------------------------------------------------------------
if uploaded_file is not None:

    try:
        # Reset cleaning result when a new file is uploaded
        file_size = getattr(uploaded_file, "size", "unknown")
        file_signature = f"{uploaded_file.name}_{file_size}"

        if st.session_state.get("last_uploaded_file_signature") != file_signature:
            st.session_state["last_uploaded_file_signature"] = file_signature
            st.session_state["cleaning_result"] = None
            if "use_cleaned_for_analysis" in st.session_state:
                del st.session_state["use_cleaned_for_analysis"]

        # Load the uploaded file into a pandas DataFrame
        raw_df = load_data(uploaded_file)

        # Generate raw data outputs first
        raw_profile = profile_data(raw_df)
        raw_quality = check_data_quality(raw_df)

        # Show upload success message
        st.success(f"✅ File uploaded successfully: **{uploaded_file.name}**")

        # =====================================================================
        # SECTION 1: RAW DATASET PREVIEW
        # =====================================================================
        st.subheader("👀 Dataset Preview")
        st.markdown(f"Showing the first 10 rows of **{uploaded_file.name}**:")
        st.dataframe(raw_df.head(10), use_container_width=True)

        st.divider()

        # =====================================================================
        # SECTION 2: RAW DATA PROFILE SUMMARY
        # =====================================================================
        st.subheader("🔍 Data Profile Summary")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(label="📋 Total Rows", value=raw_profile["num_rows"])

        with col2:
            st.metric(label="📐 Total Columns", value=raw_profile["num_cols"])

        with col3:
            st.metric(label="🔢 Numeric Columns", value=raw_profile["num_numeric_cols"])

        with col4:
            st.metric(label="🔤 Categorical Columns", value=raw_profile["num_categorical_cols"])

        col5, col6, col7, col8 = st.columns(4)

        with col5:
            st.metric(label="📅 Date-like Columns", value=raw_profile["num_date_like_cols"])

        with col6:
            st.metric(label="♻️ Duplicate Rows", value=raw_profile["duplicate_count"])

        with col7:
            st.metric(label="❓ Total Missing Values", value=raw_profile["total_missing"])

        with col8:
            st.metric(
                label="🧮 Columns Detected",
                value=(
                    raw_profile["num_numeric_cols"]
                    + raw_profile["num_categorical_cols"]
                    + raw_profile["num_date_like_cols"]
                )
            )

        st.divider()

        # ---------------------------------------------------------------------
        # RAW COLUMN DATA TYPES TABLE
        # ---------------------------------------------------------------------
        st.subheader("🗂️ Column Data Types")
        st.markdown("A breakdown of each column and its detected data type:")

        dtype_df = pd.DataFrame(
            list(raw_profile["column_dtypes"].items()),
            columns=["Column Name", "Data Type"]
        )

        st.dataframe(dtype_df, use_container_width=True)

        st.divider()

        # ---------------------------------------------------------------------
        # RAW MISSING VALUES TABLE
        # ---------------------------------------------------------------------
        st.subheader("❓ Missing Values by Column")

        missing_df = pd.DataFrame(
            list(raw_profile["missing_values"].items()),
            columns=["Column Name", "Missing Values"]
        )

        if not missing_df.empty:
            missing_df = missing_df.sort_values(
                by="Missing Values",
                ascending=False
            ).reset_index(drop=True)

        if raw_profile["total_missing"] == 0:
            st.success("✅ No missing values found in this dataset.")
        else:
            st.warning(
                f"⚠️ {raw_profile['total_missing']} missing value(s) found "
                f"across {len(raw_profile['missing_values'])} column(s)."
            )

        st.dataframe(missing_df, use_container_width=True)

        st.divider()

        # =====================================================================
        # SECTION 3: RAW DATA QUALITY REPORT
        # =====================================================================
        st.subheader("✅ Data Quality Report")
        render_quality_report(raw_quality)

        st.divider()

        # =====================================================================
        # SECTION 4: DATA CLEANING ASSISTANT
        # =====================================================================
        st.subheader("🧹 Data Cleaning Assistant")

        st.markdown(
            """
            This section applies **safe rule-based cleaning** to a copy of your dataset.

            The app does **not** overwrite your original uploaded data. It creates a cleaned
            version and keeps a log of every cleaning action.

            Safe cleaning can:
            - remove exact duplicate rows
            - trim text spaces
            - standardise text casing
            - convert numeric-looking text columns
            - convert date/time columns
            - set invalid negative values to missing
            - flag uncertain issues for manual review

            Important: the cleaner does not invent missing business data such as missing
            user IDs, timestamps, or unresolved pending values.
            """
        )

        run_cleaning = st.button("🧹 Run Safe Data Cleaning")

        if run_cleaning:
            with st.spinner("Cleaning dataset... This may take a little time for large files."):
                st.session_state["cleaning_result"] = clean_data(raw_df)

        cleaning_result = st.session_state.get("cleaning_result")

        use_cleaned_for_analysis = False

        if cleaning_result is None:
            st.info(
                "Click the button above to create a cleaned copy of the dataset. "
                "For very large files, this may take some time."
            )
        else:
            cleaned_df = cleaning_result["cleaned_df"]
            cleaning_log = cleaning_result["cleaning_log"]
            manual_review_items = cleaning_result["manual_review_items"]
            cleaning_summary = cleaning_result["summary"]

            cleaned_quality = check_data_quality(cleaned_df)

            st.success("Cleaning completed. A cleaned copy of the dataset is ready.")

            st.markdown("#### Before vs After Cleaning")

            clean_col1, clean_col2, clean_col3, clean_col4 = st.columns(4)

            with clean_col1:
                st.metric(
                    "Original Rows",
                    cleaning_summary["original_rows"]
                )

            with clean_col2:
                st.metric(
                    "Cleaned Rows",
                    cleaning_summary["cleaned_rows"],
                    delta=f"-{cleaning_summary['rows_removed']}"
                )

            with clean_col3:
                st.metric(
                    "Original Quality",
                    f"{raw_quality['quality_score']} / 100",
                    delta=raw_quality.get("quality_grade", "Unknown"),
                    delta_color="off"
                )

            with clean_col4:
                st.metric(
                    "Cleaned Quality",
                    f"{cleaned_quality['quality_score']} / 100",
                    delta=cleaned_quality.get("quality_grade", "Unknown"),
                    delta_color="off"
                )

            clean_col5, clean_col6, clean_col7 = st.columns(3)

            with clean_col5:
                st.metric(
                    "Original Missing Values",
                    cleaning_summary["original_missing_values"]
                )

            with clean_col6:
                st.metric(
                    "Cleaned Missing Values",
                    cleaning_summary["cleaned_missing_values"]
                )

            with clean_col7:
                st.metric(
                    "Automatic Cleaning Actions",
                    cleaning_summary["automatic_actions_count"]
                )

            st.info(
                "Note: cleaned missing values may increase because invalid values such as "
                "negative durations or non-numeric text are converted to missing instead of being guessed."
            )

            st.divider()

            st.markdown("#### Automatic Cleaning Log")

            if cleaning_log:
                cleaning_log_df = pd.DataFrame(cleaning_log)
                st.dataframe(cleaning_log_df, use_container_width=True)
            else:
                st.success("No automatic cleaning actions were needed.")

            st.divider()

            st.markdown("#### Manual Review Items")

            if manual_review_items:
                manual_review_df = pd.DataFrame(manual_review_items)
                st.warning(
                    "Some issues need human/business review because they cannot be fixed safely by rules alone."
                )
                st.dataframe(manual_review_df, use_container_width=True)
            else:
                st.success("No manual review items were detected.")

            st.divider()

            st.markdown("#### Cleaned Dataset Preview")
            st.dataframe(cleaned_df.head(10), use_container_width=True)

            cleaned_csv = cleaned_df.to_csv(index=False).encode("utf-8")

            st.download_button(
                label="📥 Download Cleaned Dataset as CSV",
                data=cleaned_csv,
                file_name="cleaned_dataset.csv",
                mime="text/csv",
                key="download_cleaned_dataset"
            )

            st.divider()

            use_cleaned_for_analysis = st.checkbox(
                "✅ Use cleaned dataset for the analysis sections below",
                value=True,
                key="use_cleaned_for_analysis"
            )

        st.divider()

        # =====================================================================
        # SELECT ACTIVE DATASET FOR ANALYSIS BELOW
        # =====================================================================
        if cleaning_result is not None and use_cleaned_for_analysis:
            analysis_df = cleaning_result["cleaned_df"]
            analysis_mode = "Cleaned Dataset"
            analysis_badge = "🧹 Using cleaned dataset for EDA, insights, recommendations, and report."
        else:
            analysis_df = raw_df
            analysis_mode = "Raw Uploaded Dataset"
            analysis_badge = "📌 Using raw uploaded dataset for EDA, insights, recommendations, and report."

        analysis_profile = profile_data(analysis_df)
        analysis_quality = check_data_quality(analysis_df)
        analysis_eda = run_eda(analysis_df)
        analysis_charts = create_eda_charts(analysis_eda)
        analysis_insights = generate_insights(analysis_df, analysis_eda, analysis_quality)
        analysis_recommendations = generate_recommendations(analysis_insights, analysis_quality)

        # Detect the business meaning of columns in the active analysis dataset
        analysis_schema = detect_schema(analysis_df)
        analysis_schema_df = schema_summary_to_dataframe(analysis_schema)

        # Create flexible charts using the detected schema
        analysis_smart_charts = create_smart_charts(analysis_df, analysis_schema)

        excel_report = generate_excel_report(
            analysis_df,
            analysis_profile,
            analysis_quality,
            analysis_eda,
            analysis_insights,
            analysis_recommendations
        )

        st.subheader("📌 Active Analysis Dataset")
        st.info(analysis_badge)

        active_col1, active_col2, active_col3, active_col4 = st.columns(4)

        with active_col1:
            st.metric("Dataset Mode", analysis_mode)

        with active_col2:
            st.metric("Rows Analysed", analysis_profile["num_rows"])

        with active_col3:
            st.metric("Numeric Columns", analysis_profile["num_numeric_cols"])

        with active_col4:
            st.metric(
                "Quality Score",
                f"{analysis_quality['quality_score']} / 100",
                delta=analysis_quality.get("quality_grade", "Unknown"),
                delta_color="off"
            )

        st.divider()

        # =====================================================================
        # SECTION 5: SMART SCHEMA DETECTION
        # =====================================================================
        st.subheader("🧠 Smart Schema Detection")

        st.markdown(
            f"""
            This section detects the likely business meaning of columns in the
            **{analysis_mode}**.

            This helps the app understand datasets that do not use standard sales
            column names such as `Revenue`, `Region`, or `Product_Category`.
            """
        )

        st.info(
            f"Detected dataset type: **{analysis_schema.get('dataset_type', 'General Business Dataset')}**"
        )

        st.dataframe(analysis_schema_df, use_container_width=True)

        st.divider()

        # =====================================================================
        # SECTION 6: AUTOMATED EDA — TABLES
        # =====================================================================
        st.subheader("📈 Automated EDA")
        st.markdown(
            f"Key statistical and categorical patterns found in the **{analysis_mode}**."
        )

        st.markdown("#### 🔢 Numeric Summary")

        if not analysis_eda["numeric_summary"].empty:
            st.dataframe(analysis_eda["numeric_summary"], use_container_width=True)
        else:
            st.info("ℹ️ Not available — no numeric columns detected.")

        st.divider()

        st.markdown("#### 🔤 Categorical Summary")

        if not analysis_eda["categorical_summary"].empty:
            st.dataframe(analysis_eda["categorical_summary"], use_container_width=True)
        else:
            st.info("ℹ️ Not available — no categorical columns detected.")

        st.divider()

        st.markdown("#### 🔗 Correlation Matrix")
        st.markdown(
            "Values close to **+1** indicate a strong positive relationship. "
            "Values close to **-1** indicate a strong negative relationship. "
            "Values near **0** suggest little or no relationship."
        )

        if not analysis_eda["correlation_matrix"].empty:
            st.dataframe(analysis_eda["correlation_matrix"], use_container_width=True)
        else:
            st.info("ℹ️ Not available — at least 2 numeric columns are needed.")

        st.divider()

        st.markdown("#### 📊 Business Aggregations")

        agg_col1, agg_col2 = st.columns(2)

        with agg_col1:
            st.markdown("**🌍 Revenue by Region**")
            if not analysis_eda["revenue_by_region"].empty:
                st.dataframe(analysis_eda["revenue_by_region"], use_container_width=True)
            else:
                st.info("ℹ️ Requires 'Region' and 'Revenue' columns.")

        with agg_col2:
            st.markdown("**🛍️ Revenue by Product Category**")
            if not analysis_eda["revenue_by_category"].empty:
                st.dataframe(analysis_eda["revenue_by_category"], use_container_width=True)
            else:
                st.info("ℹ️ Requires 'Product_Category' and 'Revenue' columns.")

        agg_col3, agg_col4 = st.columns(2)

        with agg_col3:
            st.markdown("**💰 Profit by Product Category**")
            if not analysis_eda["profit_by_category"].empty:
                st.dataframe(analysis_eda["profit_by_category"], use_container_width=True)
            else:
                st.info("ℹ️ Requires 'Product_Category' and 'Profit' columns.")

        with agg_col4:
            st.markdown("**📅 Monthly Revenue Trend**")
            if not analysis_eda["monthly_revenue"].empty:
                st.dataframe(analysis_eda["monthly_revenue"], use_container_width=True)
            else:
                st.info("ℹ️ Requires 'Order_Date' and 'Revenue' columns.")

        st.divider()

        # =====================================================================
        # SECTION 7: VISUAL ANALYSIS DASHBOARD
              # =====================================================================
        # SECTION 7: SMART VISUAL ANALYSIS DASHBOARD
        # =====================================================================
        st.subheader("📊 Smart Visual Analysis Dashboard")

        st.markdown(
            f"""
            These charts are generated from the **{analysis_mode}** using the
            detected schema. This allows the app to work with non-sales datasets
            such as user behaviour, product usage, customer feedback, or session data.
            """
        )

        smart_chart_count = sum(
            chart is not None for chart in analysis_smart_charts.values()
        )

        if smart_chart_count == 0:
            st.info(
                "No smart charts could be generated for this dataset. "
                "This usually means the app could not find enough matching numeric, "
                "categorical, date, or value columns."
            )
        else:
            st.success(f"{smart_chart_count} smart chart(s) generated from the detected schema.")

        # ---------------------------------------------------------------------
        # Row 1: Value by Location | Value by Device
        # ---------------------------------------------------------------------
        smart_col1, smart_col2 = st.columns(2)

        with smart_col1:
            st.markdown("**🌍 Value by Location**")
            if analysis_smart_charts["value_by_location_chart"] is not None:
                st.plotly_chart(
                    analysis_smart_charts["value_by_location_chart"],
                    use_container_width=True
                )
            else:
                st.info("ℹ️ Not available — requires a value column and location column.")

        with smart_col2:
            st.markdown("**💻 Value by Device / Channel**")
            if analysis_smart_charts["value_by_device_chart"] is not None:
                st.plotly_chart(
                    analysis_smart_charts["value_by_device_chart"],
                    use_container_width=True
                )
            else:
                st.info("ℹ️ Not available — requires a value column and device/channel column.")

        # ---------------------------------------------------------------------
        # Row 2: Rating by Device | Duration by Device
        # ---------------------------------------------------------------------
        smart_col3, smart_col4 = st.columns(2)

        with smart_col3:
            st.markdown("**⭐ Average Rating by Device / Channel**")
            if analysis_smart_charts["rating_by_device_chart"] is not None:
                st.plotly_chart(
                    analysis_smart_charts["rating_by_device_chart"],
                    use_container_width=True
                )
            else:
                st.info("ℹ️ Not available — requires a rating column and device/channel column.")

        with smart_col4:
            st.markdown("**⏱️ Average Duration by Device / Channel**")
            if analysis_smart_charts["duration_by_device_chart"] is not None:
                st.plotly_chart(
                    analysis_smart_charts["duration_by_device_chart"],
                    use_container_width=True
                )
            else:
                st.info("ℹ️ Not available — requires a duration column and device/channel column.")

        # ---------------------------------------------------------------------
        # Row 3: Status Breakdown | Monthly Value Trend
        # ---------------------------------------------------------------------
        smart_col5, smart_col6 = st.columns(2)

        with smart_col5:
            st.markdown("**✅ Status Breakdown**")
            if analysis_smart_charts["status_breakdown_chart"] is not None:
                st.plotly_chart(
                    analysis_smart_charts["status_breakdown_chart"],
                    use_container_width=True
                )
            else:
                st.info("ℹ️ Not available — requires a status column.")

        with smart_col6:
            st.markdown("**📅 Monthly Value Trend**")
            if analysis_smart_charts["monthly_value_trend_chart"] is not None:
                st.plotly_chart(
                    analysis_smart_charts["monthly_value_trend_chart"],
                    use_container_width=True
                )
            else:
                st.info("ℹ️ Not available — requires a date/time column and value column.")

        # ---------------------------------------------------------------------
        # Row 4: Value by Category fallback
        # ---------------------------------------------------------------------
        st.markdown("**📦 Value by Category**")
        if analysis_smart_charts["top_categories_chart"] is not None:
            st.plotly_chart(
                analysis_smart_charts["top_categories_chart"],
                use_container_width=True
            )
        else:
            st.info("ℹ️ Not available — requires a value column and category column.")

        st.divider()
        # =====================================================================
        # SECTION 8: BUSINESS INSIGHTS
        # =====================================================================
        st.subheader("💡 Business Insights")

        st.markdown(
            f"""
            The following insights were automatically generated from the
            **{analysis_mode}** using rule-based analysis.
            """
        )

        st.markdown(f"**{len(analysis_insights)} insight(s) generated from your dataset.**")
        st.divider()

        for i, insight in enumerate(analysis_insights, start=1):

            title = insight.get("title", "Untitled Insight")
            description = insight.get("description", "No description available.")
            category = insight.get("category", "General")
            priority = insight.get("priority", "Low")
            badge = get_priority_badge(priority)

            priority_class = {
                "High": "priority-high",
                "Medium": "priority-medium",
                "Low": "priority-low"
            }.get(priority, "priority-low")

            badge_class = {
                "High": "badge-high",
                "Medium": "badge-medium",
                "Low": "badge-low"
            }.get(priority, "badge-low")

            st.markdown(
                f"""
                <div class="insight-card {priority_class}">
                    <div style="margin-bottom: 0.5rem;">
                        <span style="font-size: 0.8rem; color: #6B7FA3; font-weight: 600;">
                            INSIGHT {i} OF {len(analysis_insights)}
                        </span>
                        &nbsp;&nbsp;
                        <span class="{badge_class}">{safe_text(badge)}</span>
                        &nbsp;&nbsp;
                        <span style="font-size: 0.8rem; color: #6B7FA3;">
                            🏷️ {safe_text(category)}
                        </span>
                    </div>
                    <div style="font-size: 1.08rem; font-weight: 700;
                                color: #1C2B4A; margin-bottom: 0.6rem;">
                        {safe_text(title)}
                    </div>
                    <div style="font-size: 0.93rem; color: #3D4F6E; line-height: 1.6;">
                        {safe_text(description)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.divider()

        # =====================================================================
        # SECTION 9: RECOMMENDATIONS
        # =====================================================================
        st.subheader("🎯 Recommendations")

        st.markdown(
            f"""
            The following recommendations have been generated based on the
            **{analysis_mode}** insights and data quality findings.
            """
        )

        st.markdown(
            f"**{len(analysis_recommendations)} recommendation(s) generated from your dataset.**"
        )
        st.divider()

        for i, rec in enumerate(analysis_recommendations, start=1):

            rec_title = rec.get("title", "Untitled Recommendation")
            action = rec.get("action", "No action specified.")
            reason = rec.get("reason", "No reason provided.")
            rec_category = rec.get("category", "General")
            rec_priority = rec.get("priority", "Low")
            rec_badge = get_priority_badge(rec_priority)

            priority_class = {
                "High": "priority-high",
                "Medium": "priority-medium",
                "Low": "priority-low"
            }.get(rec_priority, "priority-low")

            badge_class = {
                "High": "badge-high",
                "Medium": "badge-medium",
                "Low": "badge-low"
            }.get(rec_priority, "badge-low")

            st.markdown(
                f"""
                <div class="insight-card {priority_class}">
                    <div style="margin-bottom: 0.5rem;">
                        <span style="font-size: 0.8rem; color: #6B7FA3; font-weight: 600;">
                            RECOMMENDATION {i} OF {len(analysis_recommendations)}
                        </span>
                        &nbsp;&nbsp;
                        <span class="{badge_class}">{safe_text(rec_badge)}</span>
                        &nbsp;&nbsp;
                        <span style="font-size: 0.8rem; color: #6B7FA3;">
                            🏷️ {safe_text(rec_category)}
                        </span>
                    </div>
                    <div style="font-size: 1.08rem; font-weight: 700;
                                color: #1C2B4A; margin-bottom: 0.6rem;">
                        {safe_text(rec_title)}
                    </div>
                    <div style="font-size: 0.93rem; color: #3D4F6E;
                                line-height: 1.6; margin-bottom: 0.5rem;">
                        <strong>✅ Recommended Action:</strong><br>{safe_text(action)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            with st.expander(f"💬 Why is this recommended? — {rec_title}"):
                st.markdown(reason)

            st.markdown("")

        st.divider()

        # =====================================================================
        # SECTION 10: REPORT DOWNLOAD
        # =====================================================================
        st.subheader("📥 Report Download")

        st.markdown(
            f"""
            Your full business analysis report is ready to download as an Excel file.

            **Current report source:** `{analysis_mode}`

            The report includes:
            - dataset preview
            - data profile
            - data quality report
            - EDA summaries
            - business insights
            - recommendations
            """
        )

        report_file_name = (
            "ai_business_analysis_report_cleaned.xlsx"
            if analysis_mode == "Cleaned Dataset"
            else "ai_business_analysis_report_raw.xlsx"
        )

        st.download_button(
            label="📥 Download Excel Report",
            data=excel_report,
            file_name=report_file_name,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            help="Click to download your full business analysis report as an Excel file."
        )

        st.success("✅ Your report is ready. Click the button above to download it.")

    except ValueError as ve:
        st.error(f"❌ File type error: {ve}")

    except Exception as e:
        st.error(f"❌ An unexpected error occurred: {e}")

else:
    st.info("📁 Please upload a CSV (.csv) or Excel (.xlsx or .xls) file to get started.")