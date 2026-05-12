# =============================================================================
# AI Business Analyst Agent
# File: src/data_quality.py
# Purpose: Runs real-world data quality checks and returns a quality report.
# =============================================================================

"""
data_quality.py

This module checks the quality of uploaded business datasets.

It is designed for real-world business data, which may contain:
- missing values
- duplicate rows
- duplicate transaction IDs
- repeated entity IDs
- invalid dates
- negative values in important business columns
- missing values in key business fields
- numeric-looking columns stored as text
- invalid non-numeric values inside numeric-looking columns
- unusually high discounts
- empty columns
- columns with only one unique value

The module returns a data quality score, quality grade, and plain-language
warnings that can be displayed in the Streamlit app.
"""

import pandas as pd
import numpy as np


def check_data_quality(df):
    """
    Run real-world data quality checks on a pandas DataFrame.

    Parameters:
        df (pd.DataFrame): The uploaded dataset.

    Returns:
        dict: Data quality results, warnings, quality score, and quality grade.
    """

    # -------------------------------------------------------------------------
    # Helper: normalize column names for flexible matching
    # Example: "Order ID", "Order_ID", and "order id" become "orderid".
    # -------------------------------------------------------------------------
    def normalize_col_name(col_name):
        return (
            str(col_name)
            .lower()
            .replace(" ", "")
            .replace("_", "")
            .replace("-", "")
        )

    normalized_columns = {
        normalize_col_name(col): col
        for col in df.columns
    }

    # -------------------------------------------------------------------------
    # Helper: check if a value is text that should be treated as missing/invalid
    # -------------------------------------------------------------------------
    missing_like_values = {
        "",
        "none",
        "null",
        "nan",
        "na",
        "n/a",
        "missing",
        "unknown",
        "not available",
        "-"
    }

    def is_missing_like(value):
        if pd.isna(value):
            return True

        value_text = str(value).strip().lower()
        return value_text in missing_like_values

    # -------------------------------------------------------------------------
    # Helper: clean messy numeric text before conversion
    # Handles examples like:
    # "$1,200.50", "1,200", "15%", "(300)", " FREE "
    # -------------------------------------------------------------------------
    def clean_numeric_series(series):
        cleaned = series.astype(str).str.strip()

        # Convert accounting-style negatives: (300) -> -300
        cleaned = cleaned.str.replace(r"^\((.*)\)$", r"-\1", regex=True)

        # Remove common currency symbols and separators
        cleaned = cleaned.str.replace("$", "", regex=False)
        cleaned = cleaned.str.replace("€", "", regex=False)
        cleaned = cleaned.str.replace("£", "", regex=False)
        cleaned = cleaned.str.replace(",", "", regex=False)
        cleaned = cleaned.str.replace("%", "", regex=False)

        return pd.to_numeric(cleaned, errors="coerce")

    # -------------------------------------------------------------------------
    # Basic dataset size
    # -------------------------------------------------------------------------
    total_rows, total_cols = df.shape
    total_cells = total_rows * total_cols

    # -------------------------------------------------------------------------
    # Missing values
    # This uses pandas missing values. Text values such as "None" may already
    # be read as missing depending on the CSV format.
    # -------------------------------------------------------------------------
    total_missing = int(df.isnull().sum().sum())

    if total_cells > 0:
        missing_percentage = round((total_missing / total_cells) * 100, 2)
    else:
        missing_percentage = 0.0

    # -------------------------------------------------------------------------
    # Duplicate rows
    # -------------------------------------------------------------------------
    duplicate_count = int(df.duplicated().sum())

    if total_rows > 0:
        duplicate_percentage = round((duplicate_count / total_rows) * 100, 2)
    else:
        duplicate_percentage = 0.0

    # -------------------------------------------------------------------------
    # Empty columns
    # -------------------------------------------------------------------------
    empty_cols = [
        col for col in df.columns
        if df[col].isnull().all()
    ]

    # -------------------------------------------------------------------------
    # Single-value columns
    # These may not add useful analytical value.
    # -------------------------------------------------------------------------
    single_value_cols = [
        col for col in df.columns
        if df[col].nunique(dropna=True) == 1
    ]

    # -------------------------------------------------------------------------
    # Numeric columns with any negative values
    # -------------------------------------------------------------------------
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()

    negative_value_cols = [
        col for col in numeric_cols
        if (df[col] < 0).any()
    ]

    # -------------------------------------------------------------------------
    # High missing value columns: 30% or more missing
    # -------------------------------------------------------------------------
    high_missing_cols = []

    if total_rows > 0:
        for col in df.columns:
            col_missing_pct = (df[col].isnull().sum() / total_rows) * 100

            if col_missing_pct >= 30:
                high_missing_cols.append({
                    "column": col,
                    "missing_percentage": round(col_missing_pct, 2)
                })

    # -------------------------------------------------------------------------
    # Duplicate ID checks
    # Important distinction:
    # - Duplicate Order_ID / Invoice_ID / Transaction_ID is usually a data issue.
    # - Repeated User_ID / Customer_ID may be normal because one user can appear
    #   multiple times.
    # -------------------------------------------------------------------------
    transaction_id_columns = [
        "orderid",
        "invoiceid",
        "transactionid",
        "receiptid",
        "bookingid",
        "paymentid"
    ]

    entity_id_columns = [
        "userid",
        "customerid",
        "clientid",
        "accountid",
        "memberid"
    ]

    duplicate_id_count = 0
    duplicate_id_details = []

    repeated_entity_id_count = 0
    repeated_entity_id_details = []

    for id_key in transaction_id_columns:
        if id_key in normalized_columns:
            original_col = normalized_columns[id_key]
            non_missing_ids = df[original_col].dropna()
            duplicate_ids_in_col = int(non_missing_ids.duplicated().sum())

            if duplicate_ids_in_col > 0:
                duplicate_id_count += duplicate_ids_in_col
                duplicate_id_details.append({
                    "column": original_col,
                    "duplicate_count": duplicate_ids_in_col
                })

    for id_key in entity_id_columns:
        if id_key in normalized_columns:
            original_col = normalized_columns[id_key]
            non_missing_ids = df[original_col].dropna()
            repeated_ids_in_col = int(non_missing_ids.duplicated().sum())

            if repeated_ids_in_col > 0:
                repeated_entity_id_count += repeated_ids_in_col
                repeated_entity_id_details.append({
                    "column": original_col,
                    "repeated_count": repeated_ids_in_col
                })

    # -------------------------------------------------------------------------
    # Invalid date checks
    # Any column containing "date" or "time" is tested for invalid date values.
    # This catches columns such as Order_Date, Timestamp, Created_Time, etc.
    # -------------------------------------------------------------------------
    invalid_date_columns = []

    for col in df.columns:
        col_lower = str(col).lower()

        if "date" in col_lower or "time" in col_lower or "timestamp" in col_lower:
            original_non_missing = df[col].dropna()

            # Remove blank strings before checking dates
            original_non_missing = original_non_missing[
                original_non_missing.astype(str).str.strip() != ""
            ]

            if len(original_non_missing) > 0:
                try:
                    converted_dates = pd.to_datetime(
                        original_non_missing,
                        errors="coerce",
                        format="mixed"
                    )
                except TypeError:
                    converted_dates = pd.to_datetime(
                        original_non_missing,
                        errors="coerce"
                    )

                invalid_count = int(converted_dates.isna().sum())
                invalid_percentage = round(
                    (invalid_count / len(original_non_missing)) * 100,
                    2
                )

                if invalid_count > 0:
                    invalid_date_columns.append({
                        "column": col,
                        "invalid_count": invalid_count,
                        "invalid_percentage": invalid_percentage
                    })

    # -------------------------------------------------------------------------
    # Critical business columns with negative values
    # Negative values in these fields can seriously affect analysis.
    # -------------------------------------------------------------------------
    critical_business_columns = [
        "revenue",
        "sales",
        "salesamount",
        "purchasevalue",
        "ordervalue",
        "amount",
        "value",
        "profit",
        "margin",
        "unitssold",
        "quantity",
        "qty",
        "sessionduration",
        "duration",
        "unitprice",
        "price",
        "cost",
        "rating"
    ]

    critical_negative_columns = []

    for critical_key in critical_business_columns:
        if critical_key in normalized_columns:
            original_col = normalized_columns[critical_key]
            numeric_version = clean_numeric_series(df[original_col])
            negative_count = int((numeric_version < 0).sum())

            if negative_count > 0:
                critical_negative_columns.append({
                    "column": original_col,
                    "negative_count": negative_count
                })

    # -------------------------------------------------------------------------
    # Missing values in important business fields
    # These are key fields for business reporting and product analytics.
    # -------------------------------------------------------------------------
    important_business_columns = [
        "region",
        "country",
        "countrycode",
        "productcategory",
        "category",
        "device",
        "devicetype",
        "revenue",
        "sales",
        "purchasevalue",
        "profit",
        "orderdate",
        "timestamp",
        "customersegment",
        "segment",
        "userid",
        "customerid",
        "rating",
        "activestatus"
    ]

    missing_important_columns = []

    for important_key in important_business_columns:
        if important_key in normalized_columns:
            original_col = normalized_columns[important_key]
            missing_count = int(df[original_col].isnull().sum())

            if missing_count > 0 and total_rows > 0:
                missing_pct = round((missing_count / total_rows) * 100, 2)

                missing_important_columns.append({
                    "column": original_col,
                    "missing_count": missing_count,
                    "missing_percentage": missing_pct
                })

    # -------------------------------------------------------------------------
    # Numeric-looking text columns
    # This is important for real-world datasets where columns like Purchase_Value
    # or Rating are stored as text because they contain values such as FREE,
    # Unknown, None, commas, currency symbols, or other invalid entries.
    # -------------------------------------------------------------------------
    numeric_like_text_columns = []

    numeric_name_keywords = [
        "revenue",
        "sales",
        "purchase",
        "value",
        "amount",
        "profit",
        "price",
        "cost",
        "quantity",
        "qty",
        "unit",
        "duration",
        "rating",
        "score",
        "discount",
        "margin"
    ]

    object_cols = df.select_dtypes(include=["object"]).columns.tolist()

    for col in object_cols:
        normalized_col = normalize_col_name(col)

        # Remove missing-like text values before evaluating numeric conversion
        non_missing_values = df[col].dropna()
        non_missing_values = non_missing_values[
            ~non_missing_values.apply(is_missing_like)
        ]

        if len(non_missing_values) == 0:
            continue

        numeric_version = clean_numeric_series(non_missing_values)

        convertible_count = int(numeric_version.notna().sum())
        total_checked = len(non_missing_values)

        conversion_rate = round((convertible_count / total_checked) * 100, 2)
        invalid_count = total_checked - convertible_count
        invalid_percentage = round((invalid_count / total_checked) * 100, 2)

        name_suggests_numeric = any(
            keyword in normalized_col
            for keyword in numeric_name_keywords
        )

        # A column is suspicious if:
        # - its name suggests it should be numeric, OR
        # - most of its values can be converted to numbers,
        # but it is still stored as text/object.
        if name_suggests_numeric or conversion_rate >= 60:
            invalid_examples = (
                non_missing_values[numeric_version.isna()]
                .astype(str)
                .str.strip()
                .drop_duplicates()
                .head(5)
                .tolist()
            )

            numeric_like_text_columns.append({
                "column": col,
                "conversion_rate": conversion_rate,
                "invalid_count": invalid_count,
                "invalid_percentage": invalid_percentage,
                "invalid_examples": invalid_examples
            })

    # -------------------------------------------------------------------------
    # Discount checks
    # Flags very high discounts and high average discount levels.
    # Supports discount formats like 0.15 or 15.
    # -------------------------------------------------------------------------
    high_discount_count = 0
    high_discount_percentage = 0.0
    average_discount_percentage = 0.0
    has_high_average_discount = False

    if "discount" in normalized_columns:
        discount_col = normalized_columns["discount"]
        discount_values = clean_numeric_series(df[discount_col]).dropna()

        if len(discount_values) > 0:
            # If discounts are stored as decimals, e.g. 0.15 = 15%
            if discount_values.max() <= 1:
                discount_percentages = discount_values * 100
            else:
                discount_percentages = discount_values

            high_discount_count = int((discount_percentages > 30).sum())
            high_discount_percentage = round(
                (high_discount_count / len(discount_percentages)) * 100,
                2
            )

            average_discount_percentage = round(discount_percentages.mean(), 2)

            if average_discount_percentage > 10:
                has_high_average_discount = True

    # -------------------------------------------------------------------------
    # Quality score calculation
    # The score starts at 100 and loses points for data quality problems.
    # This version is stricter for real-world business data.
    # -------------------------------------------------------------------------
    score = 100.0

    # Missing values penalty
    if missing_percentage > 0:
        score -= min(25, missing_percentage * 2.2)

    # Duplicate rows penalty
    if duplicate_percentage > 0:
        score -= min(15, duplicate_percentage * 3)

    # Duplicate transaction/order/invoice ID penalty
    if duplicate_id_count > 0:
        score -= min(20, 10 + duplicate_id_count * 5)

    # Repeated User_ID / Customer_ID is not always bad, so penalty is smaller.
    # It is still useful to flag because it affects row-level interpretation.
    if repeated_entity_id_count > 0:
        score -= 3

    # Empty columns penalty
    score -= len(empty_cols) * 15

    # High missing columns penalty
    score -= len(high_missing_cols) * 12

    # Single-value columns penalty
    score -= len(single_value_cols) * 4

    # General negative numeric columns penalty
    score -= len(negative_value_cols) * 4

    # Critical negative business columns penalty
    score -= len(critical_negative_columns) * 10

    # Invalid date columns penalty
    for item in invalid_date_columns:
        score -= min(15, 5 + item["invalid_percentage"] * 0.5)

    # Missing values in important business columns penalty
    score -= len(missing_important_columns) * 5

    # Numeric-looking text columns penalty
    for item in numeric_like_text_columns:
        if item["invalid_count"] > 0:
            score -= min(15, 5 + item["invalid_percentage"] * 0.3)
        else:
            score -= 2

    # High discount penalty
    if high_discount_count > 0:
        score -= min(15, 5 + (high_discount_percentage / 2))

    # High average discount penalty
    if has_high_average_discount:
        score -= 5

    # Keep score between 0 and 100
    score = max(0, min(100, round(score)))

    # -------------------------------------------------------------------------
    # Quality grade
    # -------------------------------------------------------------------------
    if score >= 90:
        quality_grade = "Excellent"
    elif score >= 75:
        quality_grade = "Good"
    elif score >= 60:
        quality_grade = "Fair"
    elif score >= 40:
        quality_grade = "Poor"
    else:
        quality_grade = "Critical"

    # -------------------------------------------------------------------------
    # Plain-language warnings
    # -------------------------------------------------------------------------
    warnings = []

    if total_missing > 0:
        warnings.append(
            f"{total_missing} missing value(s) found "
            f"({missing_percentage}% of all data cells). "
            "Missing values can weaken analysis accuracy and should be reviewed."
        )

    if duplicate_count > 0:
        warnings.append(
            f"{duplicate_count} duplicate row(s) detected "
            f"({duplicate_percentage}% of all rows). "
            "Duplicate rows can inflate totals, averages, and KPIs."
        )

    if duplicate_id_count > 0:
        detail_text = ", ".join(
            [
                f"{item['column']} ({item['duplicate_count']} duplicate value(s))"
                for item in duplicate_id_details
            ]
        )

        warnings.append(
            f"Duplicate transaction/order ID values detected: {detail_text}. "
            "Repeated transaction-level IDs may indicate duplicated orders, invoices, or records."
        )

    if repeated_entity_id_count > 0:
        detail_text = ", ".join(
            [
                f"{item['column']} ({item['repeated_count']} repeated value(s))"
                for item in repeated_entity_id_details
            ]
        )

        warnings.append(
            f"Repeated entity ID values detected: {detail_text}. "
            "This may be normal for user/customer-level data, but it means the dataset likely "
            "contains multiple events, sessions, or transactions per entity."
        )

    if empty_cols:
        warnings.append(
            f"{len(empty_cols)} fully empty column(s) found: "
            f"{', '.join(empty_cols)}. These columns should be removed."
        )

    if high_missing_cols:
        col_names = [
            f"{item['column']} ({item['missing_percentage']}% missing)"
            for item in high_missing_cols
        ]

        warnings.append(
            "High missing value columns detected: "
            f"{', '.join(col_names)}. These columns may not be reliable for analysis."
        )

    if single_value_cols:
        warnings.append(
            f"{len(single_value_cols)} column(s) contain only one unique value: "
            f"{', '.join(single_value_cols)}. These columns may add limited analytical value."
        )

    if negative_value_cols:
        warnings.append(
            f"Negative values found in numeric column(s): "
            f"{', '.join(negative_value_cols)}. Check whether these values are valid."
        )

    if critical_negative_columns:
        detail_text = ", ".join(
            [
                f"{item['column']} ({item['negative_count']} negative value(s))"
                for item in critical_negative_columns
            ]
        )

        warnings.append(
            f"Critical business or performance columns contain negative values: {detail_text}. "
            "Negative revenue, sales, quantity, duration, price, cost, or rating values "
            "should be reviewed carefully."
        )

    if invalid_date_columns:
        detail_text = ", ".join(
            [
                f"{item['column']} ({item['invalid_count']} invalid value(s), "
                f"{item['invalid_percentage']}%)"
                for item in invalid_date_columns
            ]
        )

        warnings.append(
            f"Invalid date/time values detected: {detail_text}. "
            "Date issues can affect trend analysis, time-based grouping, and monthly reporting."
        )

    if missing_important_columns:
        detail_text = ", ".join(
            [
                f"{item['column']} ({item['missing_count']} missing, "
                f"{item['missing_percentage']}%)"
                for item in missing_important_columns
            ]
        )

        warnings.append(
            f"Missing values found in important business columns: {detail_text}. "
            "These fields are important for reliable business reporting."
        )

    if numeric_like_text_columns:
        for item in numeric_like_text_columns:
            if item["invalid_count"] > 0:
                examples = item["invalid_examples"]

                if examples:
                    example_text = ", ".join(examples)
                else:
                    example_text = "No examples available"

                warnings.append(
                    f"Column '{item['column']}' appears to be numeric but is stored as text. "
                    f"{item['conversion_rate']}% of checked values can be converted to numbers, "
                    f"but {item['invalid_count']} value(s) could not be converted "
                    f"({item['invalid_percentage']}%). Example invalid values: {example_text}. "
                    "This column should be cleaned before numeric analysis."
                )
            else:
                warnings.append(
                    f"Column '{item['column']}' appears to be numeric but is stored as text. "
                    "It should be converted to a numeric data type before analysis."
                )

    if high_discount_count > 0:
        warnings.append(
            f"{high_discount_count} high discount record(s) detected, "
            f"representing {high_discount_percentage}% of available discount values. "
            "Discounts above 30% may reduce profitability and should be reviewed."
        )

    if has_high_average_discount:
        warnings.append(
            f"The average discount is {average_discount_percentage}%, "
            "which is above the 10% review threshold. "
            "High average discounting may be reducing profit margins."
        )

    if not warnings:
        warnings.append(
            "No major data quality issues detected. The dataset looks clean."
        )

    # -------------------------------------------------------------------------
    # Return all results in one dictionary
    # Existing keys are kept so the Streamlit app does not break.
    # New keys are added for stronger real-world checks.
    # -------------------------------------------------------------------------
    quality_report = {
        "total_rows": total_rows,
        "total_cols": total_cols,
        "total_missing": total_missing,
        "missing_percentage": missing_percentage,
        "duplicate_count": duplicate_count,
        "duplicate_percentage": duplicate_percentage,
        "empty_cols": empty_cols,
        "single_value_cols": single_value_cols,
        "negative_value_cols": negative_value_cols,
        "high_missing_cols": high_missing_cols,
        "quality_score": score,
        "warnings": warnings,

        # Real-world quality checks
        "duplicate_id_count": duplicate_id_count,
        "invalid_date_columns": invalid_date_columns,
        "critical_negative_columns": critical_negative_columns,
        "missing_important_columns": missing_important_columns,
        "high_discount_count": high_discount_count,
        "quality_grade": quality_grade,
        "numeric_like_text_columns": numeric_like_text_columns,
        "repeated_entity_id_count": repeated_entity_id_count,
        "repeated_entity_id_details": repeated_entity_id_details
    }

    return quality_report