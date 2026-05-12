# =============================================================================
# AI Business Analyst Agent
# File: src/report_generator.py
# Purpose: Generates a downloadable multi-sheet Excel business analysis report
#          from the uploaded dataset, profile, quality report, EDA results,
#          insights, and recommendations.
# =============================================================================

"""
report_generator.py

This module creates a formatted, multi-sheet Excel report summarising the
full analysis produced by the AI Business Analyst Agent.

The report is returned as an in-memory BytesIO object so it can be offered
as a direct download inside the Streamlit app without saving to disk.

Sheets included:
    1.  Dataset Preview
    2.  Data Profile
    3.  Data Quality
    4.  Numeric Summary
    5.  Categorical Summary
    6.  Revenue by Region
    7.  Revenue by Category
    8.  Profit by Category
    9.  Monthly Revenue
    10. Business Insights
    11. Recommendations

Uses pandas ExcelWriter with the openpyxl engine for formatting support.
No paid APIs or external AI services are used.
"""

import pandas as pd
from io import BytesIO


def generate_excel_report(df, profile, quality, eda, insights, recommendations):
    """
    Generates a multi-sheet Excel report from all analysis outputs.

    Parameters:
        df              (pd.DataFrame): The uploaded business dataset.
        profile         (dict):         Output from profile_data().
        quality         (dict):         Output from check_data_quality().
        eda             (dict):         Output from run_eda().
        insights        (list):         Output from generate_insights().
        recommendations (list):         Output from generate_recommendations().

    Returns:
        BytesIO: An in-memory Excel file ready for download via Streamlit.
    """

    # -------------------------------------------------------------------------
    # Create an in-memory buffer to hold the Excel file.
    # BytesIO lets us write the file to memory instead of saving to disk,
    # which is essential for Streamlit Cloud deployment.
    # -------------------------------------------------------------------------
    output = BytesIO()

    # -------------------------------------------------------------------------
    # Open an ExcelWriter using the openpyxl engine.
    # All sheets are written inside this context manager.
    # -------------------------------------------------------------------------
    with pd.ExcelWriter(output, engine="openpyxl") as writer:

        # =====================================================================
        # SHEET 1: DATASET PREVIEW
        # First 100 rows of the uploaded dataset so the report is self-contained.
        # =====================================================================
        df_preview = df.head(100).copy()
        df_preview.to_excel(writer, sheet_name="Dataset Preview", index=False)
        _format_sheet(writer, "Dataset Preview", df_preview)

        # =====================================================================
        # SHEET 2: DATA PROFILE
        # Key structural information about the dataset.
        # We convert the relevant profile fields into a two-column table.
        # =====================================================================
        profile_rows = [
            ("Total Rows",               profile.get("num_rows", "N/A")),
            ("Total Columns",            profile.get("num_cols", "N/A")),
            ("Numeric Columns",          profile.get("num_numeric_cols", "N/A")),
            ("Categorical Columns",      profile.get("num_categorical_cols", "N/A")),
            ("Date-like Columns",        profile.get("num_date_like_cols", "N/A")),
            ("Total Missing Values",     profile.get("total_missing", "N/A")),
            ("Duplicate Rows",           profile.get("duplicate_count", "N/A")),
            ("Numeric Column Names",     ", ".join(profile.get("numeric_cols", []))),
            ("Categorical Column Names", ", ".join(profile.get("categorical_cols", []))),
            ("Date-like Column Names",   ", ".join(profile.get("date_like_cols", []))),
        ]

        # Add per-column data type rows
        for col, dtype in profile.get("column_dtypes", {}).items():
            profile_rows.append((f"Column — {col}", dtype))

        profile_df = pd.DataFrame(profile_rows, columns=["Metric", "Value"])
        profile_df.to_excel(writer, sheet_name="Data Profile", index=False)
        _format_sheet(writer, "Data Profile", profile_df)

        # =====================================================================
        # SHEET 3: DATA QUALITY
        # Quality score, missing values, duplicate info, and all warnings.
        # =====================================================================
        quality_rows = [
            ("Quality Score (0–100)",        quality.get("quality_score", "N/A")),
            ("Total Missing Values",          quality.get("total_missing", "N/A")),
            ("Missing Value Percentage",      f"{quality.get('missing_percentage', 0)}%"),
            ("Duplicate Row Count",           quality.get("duplicate_count", "N/A")),
            ("Duplicate Row Percentage",      f"{quality.get('duplicate_percentage', 0)}%"),
            ("Empty Columns",
             ", ".join(quality.get("empty_cols", [])) or "None"),
            ("Single-Value Columns",
             ", ".join(quality.get("single_value_cols", [])) or "None"),
            ("Numeric Columns with Negatives",
             ", ".join(quality.get("negative_value_cols", [])) or "None"),
        ]

        # Add high-missing columns as individual rows
        high_missing = quality.get("high_missing_cols", [])
        if high_missing:
            for item in high_missing:
                quality_rows.append((
                    f"High Missing — {item['column']}",
                    f"{item['missing_percentage']}% missing"
                ))
        else:
            quality_rows.append(("High Missing Columns (≥30%)", "None"))

        # Add quality warnings
        for i, warning in enumerate(quality.get("warnings", []), start=1):
            # Strip emoji prefixes for cleaner Excel output
            clean_warning = warning.replace("⚠️ ", "").replace("✅ ", "")
            quality_rows.append((f"Warning {i}", clean_warning))

        quality_df = pd.DataFrame(quality_rows, columns=["Metric", "Value"])
        quality_df.to_excel(writer, sheet_name="Data Quality", index=False)
        _format_sheet(writer, "Data Quality", quality_df)

        # =====================================================================
        # SHEET 4: NUMERIC SUMMARY
        # Descriptive statistics (count, mean, std, min, max) for numeric cols.
        # =====================================================================
        numeric_summary = eda.get("numeric_summary")
        if numeric_summary is not None and not numeric_summary.empty:
            # Reset index so the statistic name (count, mean etc.) becomes a column
            numeric_export = numeric_summary.reset_index()
            numeric_export.rename(columns={"index": "Statistic"}, inplace=True)
            numeric_export.to_excel(writer, sheet_name="Numeric Summary", index=False)
            _format_sheet(writer, "Numeric Summary", numeric_export)
        else:
            _write_placeholder(writer, "Numeric Summary",
                               "No numeric columns found in this dataset.")

        # =====================================================================
        # SHEET 5: CATEGORICAL SUMMARY
        # Unique value counts and most common values for categorical columns.
        # =====================================================================
        categorical_summary = eda.get("categorical_summary")
        if categorical_summary is not None and not categorical_summary.empty:
            categorical_summary.to_excel(
                writer, sheet_name="Categorical Summary", index=False
            )
            _format_sheet(writer, "Categorical Summary", categorical_summary)
        else:
            _write_placeholder(writer, "Categorical Summary",
                               "No categorical columns found in this dataset.")

        # =====================================================================
        # SHEET 6: REVENUE BY REGION
        # =====================================================================
        revenue_by_region = eda.get("revenue_by_region")
        if revenue_by_region is not None and not revenue_by_region.empty:
            revenue_by_region.to_excel(
                writer, sheet_name="Revenue by Region", index=False
            )
            _format_sheet(writer, "Revenue by Region", revenue_by_region)
        else:
            _write_placeholder(writer, "Revenue by Region",
                               "Requires 'Region' and 'Revenue' columns.")

        # =====================================================================
        # SHEET 7: REVENUE BY CATEGORY
        # =====================================================================
        revenue_by_category = eda.get("revenue_by_category")
        if revenue_by_category is not None and not revenue_by_category.empty:
            revenue_by_category.to_excel(
                writer, sheet_name="Revenue by Category", index=False
            )
            _format_sheet(writer, "Revenue by Category", revenue_by_category)
        else:
            _write_placeholder(writer, "Revenue by Category",
                               "Requires 'Product_Category' and 'Revenue' columns.")

        # =====================================================================
        # SHEET 8: PROFIT BY CATEGORY
        # =====================================================================
        profit_by_category = eda.get("profit_by_category")
        if profit_by_category is not None and not profit_by_category.empty:
            profit_by_category.to_excel(
                writer, sheet_name="Profit by Category", index=False
            )
            _format_sheet(writer, "Profit by Category", profit_by_category)
        else:
            _write_placeholder(writer, "Profit by Category",
                               "Requires 'Product_Category' and 'Profit' columns.")

        # =====================================================================
        # SHEET 9: MONTHLY REVENUE
        # =====================================================================
        monthly_revenue = eda.get("monthly_revenue")
        if monthly_revenue is not None and not monthly_revenue.empty:
            monthly_revenue.to_excel(
                writer, sheet_name="Monthly Revenue", index=False
            )
            _format_sheet(writer, "Monthly Revenue", monthly_revenue)
        else:
            _write_placeholder(writer, "Monthly Revenue",
                               "Requires 'Order_Date' and 'Revenue' columns.")

        # =====================================================================
        # SHEET 10: BUSINESS INSIGHTS
        # Convert the insights list into a clean DataFrame.
        # =====================================================================
        if insights:
            insights_df = pd.DataFrame([
                {
                    "Title":       item.get("title",       "N/A"),
                    "Category":    item.get("category",    "N/A"),
                    "Priority":    item.get("priority",    "N/A"),
                    "Description": item.get("description", "N/A")
                }
                for item in insights
            ])
            insights_df.to_excel(writer, sheet_name="Business Insights", index=False)
            _format_sheet(writer, "Business Insights", insights_df)
        else:
            _write_placeholder(writer, "Business Insights",
                               "No insights were generated for this dataset.")

        # =====================================================================
        # SHEET 11: RECOMMENDATIONS
        # Convert the recommendations list into a clean DataFrame.
        # =====================================================================
        if recommendations:
            recs_df = pd.DataFrame([
                {
                    "Title":    item.get("title",    "N/A"),
                    "Category": item.get("category", "N/A"),
                    "Priority": item.get("priority", "N/A"),
                    "Action":   item.get("action",   "N/A"),
                    "Reason":   item.get("reason",   "N/A")
                }
                for item in recommendations
            ])
            recs_df.to_excel(writer, sheet_name="Recommendations", index=False)
            _format_sheet(writer, "Recommendations", recs_df)
        else:
            _write_placeholder(writer, "Recommendations",
                               "No recommendations were generated for this dataset.")

    # -------------------------------------------------------------------------
    # Reset the buffer position to the start so Streamlit can read it.
    # Without this, the download would be empty.
    # -------------------------------------------------------------------------
    output.seek(0)

    return output


# =============================================================================
# PRIVATE HELPER: _format_sheet
# Applies consistent formatting to a worksheet:
#   - Freezes the top header row
#   - Bolds all header cells
#   - Auto-adjusts column widths based on content
# =============================================================================
def _format_sheet(writer, sheet_name, df):
    """
    Applies basic formatting to an Excel worksheet.

    Parameters:
        writer     (pd.ExcelWriter): The active ExcelWriter object.
        sheet_name (str):            Name of the sheet to format.
        df         (pd.DataFrame):   The DataFrame written to that sheet.
    """
    try:
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter

        worksheet = writer.sheets[sheet_name]

        # --- Freeze the top row so headers stay visible when scrolling ---
        worksheet.freeze_panes = "A2"

        # --- Bold and style the header row ---
        header_font   = Font(bold=True, color="FFFFFF")
        header_fill   = PatternFill(
            start_color="2E5090", end_color="2E5090", fill_type="solid"
        )
        header_align  = Alignment(horizontal="center", vertical="center", wrap_text=True)

        for cell in worksheet[1]:
            cell.font      = header_font
            cell.fill      = header_fill
            cell.alignment = header_align

        # --- Auto-adjust column widths based on the longest value in each column ---
        for col_idx, column in enumerate(df.columns, start=1):
            col_letter = get_column_letter(col_idx)

            # Start with the length of the header itself
            max_length = len(str(column))

            # Check each cell value in the column
            for cell in worksheet[col_letter]:
                try:
                    cell_length = len(str(cell.value)) if cell.value else 0
                    if cell_length > max_length:
                        max_length = cell_length
                except Exception:
                    pass

            # Cap column width at 60 characters to avoid excessively wide columns
            adjusted_width = min(max_length + 4, 60)
            worksheet.column_dimensions[col_letter].width = adjusted_width

        # --- Wrap text and set row height for data rows ---
        for row in worksheet.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")

    except Exception:
        # If formatting fails for any reason, skip it silently.
        # The data will still be written correctly — formatting is optional.
        pass


# =============================================================================
# PRIVATE HELPER: _write_placeholder
# Writes a simple one-cell message to a sheet when data is unavailable.
# This ensures every expected sheet always exists in the report.
# =============================================================================
def _write_placeholder(writer, sheet_name, message):
    """
    Writes a placeholder message to a sheet when no data is available.

    Parameters:
        writer     (pd.ExcelWriter): The active ExcelWriter object.
        sheet_name (str):            Name of the sheet to write to.
        message    (str):            The message to display in the sheet.
    """
    placeholder_df = pd.DataFrame({"Note": [message]})
    placeholder_df.to_excel(writer, sheet_name=sheet_name, index=False)