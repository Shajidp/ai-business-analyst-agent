# =============================================================================
# AI Business Analyst Agent
# File: src/data_cleaner.py
# Purpose: Applies safe rule-based cleaning to messy business datasets.
# =============================================================================

"""
data_cleaner.py

This module creates a cleaned copy of an uploaded dataset.

Important:
- It does not overwrite the original dataset.
- It only applies safe, rule-based cleaning.
- It creates a cleaning log so users can see what was changed.
- It flags uncertain issues for manual business review.

The goal is not to magically fix every dataset. Real business data often needs
human judgement. This module focuses on safe cleanup steps such as removing exact
duplicates, standardising text, converting obvious numeric columns, parsing dates,
and flagging risky values.
"""

import pandas as pd
import numpy as np


def clean_data(df):
    """
    Clean a pandas DataFrame using safe rule-based cleaning rules.

    Parameters:
        df (pd.DataFrame): Original uploaded dataset.

    Returns:
        dict: A dictionary containing:
            - cleaned_df: cleaned copy of the dataset
            - cleaning_log: list of automatic cleaning actions
            - manual_review_items: list of issues that need human/business review
            - summary: before/after cleaning summary
    """

    # -------------------------------------------------------------------------
    # Make a copy so the original uploaded data is not changed.
    # -------------------------------------------------------------------------
    original_df = df.copy()
    cleaned_df = df.copy()

    cleaning_log = []
    manual_review_items = []

    # -------------------------------------------------------------------------
    # Helper function: add automatic cleaning action to log
    # -------------------------------------------------------------------------
    def add_log(action, column, details, rows_affected):
        cleaning_log.append({
            "Action": action,
            "Column": column,
            "Details": details,
            "Rows Affected": int(rows_affected)
        })

    # -------------------------------------------------------------------------
    # Helper function: add issue needing manual review
    # -------------------------------------------------------------------------
    def add_manual_review(issue, column, details, rows_affected):
        manual_review_items.append({
            "Issue": issue,
            "Column": column,
            "Details": details,
            "Rows Affected": int(rows_affected)
        })

    # -------------------------------------------------------------------------
    # Helper function: normalize column names for flexible matching
    # -------------------------------------------------------------------------
    def normalize_col_name(col_name):
        return (
            str(col_name)
            .lower()
            .replace(" ", "")
            .replace("_", "")
            .replace("-", "")
        )

    # -------------------------------------------------------------------------
    # Helper function: clean numeric text values
    # Handles values like "$1,200", "1,200", "15%", "(300)".
    # -------------------------------------------------------------------------
    def clean_numeric_series(series):
        cleaned = series.astype(str).str.strip()

        # Convert accounting-style negative values: (300) -> -300
        cleaned = cleaned.str.replace(r"^\((.*)\)$", r"-\1", regex=True)

        # Remove common symbols
        cleaned = cleaned.str.replace("$", "", regex=False)
        cleaned = cleaned.str.replace("€", "", regex=False)
        cleaned = cleaned.str.replace("£", "", regex=False)
        cleaned = cleaned.str.replace(",", "", regex=False)
        cleaned = cleaned.str.replace("%", "", regex=False)

        return pd.to_numeric(cleaned, errors="coerce")

    # -------------------------------------------------------------------------
    # Helper function: convert text ratings to numbers where safe
    # Examples:
    # "5 stars" -> 5
    # "one" -> 1
    # "two" -> 2
    # -------------------------------------------------------------------------
    def clean_rating_series(series):
        rating_words = {
            "one": "1",
            "two": "2",
            "three": "3",
            "four": "4",
            "five": "5"
        }

        cleaned = series.astype(str).str.strip().str.lower()

        # Replace word ratings
        cleaned = cleaned.replace(rating_words)

        # Extract first number from strings such as "5 stars"
        extracted = cleaned.str.extract(r"(\d+\.?\d*)", expand=False)

        return pd.to_numeric(extracted, errors="coerce")

    # -------------------------------------------------------------------------
    # Step 1: Replace common missing-like text values with real missing values.
    # -------------------------------------------------------------------------
    missing_like_values = [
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
    ]

    object_cols = cleaned_df.select_dtypes(include=["object"]).columns.tolist()

    for col in object_cols:
        before_missing = cleaned_df[col].isna().sum()

        cleaned_df[col] = cleaned_df[col].apply(
            lambda value: np.nan
            if str(value).strip().lower() in missing_like_values
            else value
        )

        after_missing = cleaned_df[col].isna().sum()
        newly_missing = after_missing - before_missing

        if newly_missing > 0:
            add_log(
                action="Converted missing-like text to missing values",
                column=col,
                details="Values such as None, Unknown, N/A, blanks, or '-' were converted to missing values.",
                rows_affected=newly_missing
            )

    # -------------------------------------------------------------------------
    # Step 2: Trim extra spaces in text columns.
    # -------------------------------------------------------------------------
    object_cols = cleaned_df.select_dtypes(include=["object"]).columns.tolist()

    for col in object_cols:
        before_values = cleaned_df[col].copy()

        cleaned_df[col] = cleaned_df[col].apply(
            lambda value: value.strip() if isinstance(value, str) else value
        )

        changed_mask = before_values.fillna("__MISSING__") != cleaned_df[col].fillna("__MISSING__")
        changed_count = int(changed_mask.sum())

        if changed_count > 0:
            add_log(
                action="Trimmed extra spaces",
                column=col,
                details="Leading and trailing spaces were removed from text values.",
                rows_affected=changed_count
            )

    # -------------------------------------------------------------------------
    # Step 3: Standardise text casing in selected categorical columns.
    # This helps values like mobile, MOBILE, and Mobile become consistent.
    # Country codes are uppercased, e.g. usa -> USA.
    # -------------------------------------------------------------------------
    object_cols = cleaned_df.select_dtypes(include=["object"]).columns.tolist()

    categorical_keywords = [
        "region",
        "country",
        "countrycode",
        "category",
        "segment",
        "device",
        "devicetype",
        "status",
        "activestatus"
    ]

    for col in object_cols:
        normalized_col = normalize_col_name(col)

        if any(keyword in normalized_col for keyword in categorical_keywords):
            before_values = cleaned_df[col].copy()

            if "countrycode" in normalized_col:
                cleaned_df[col] = cleaned_df[col].apply(
                    lambda value: str(value).strip().upper()
                    if pd.notna(value)
                    else value
                )
            else:
                cleaned_df[col] = cleaned_df[col].apply(
                    lambda value: str(value).strip().title()
                    if pd.notna(value)
                    else value
                )

            changed_mask = before_values.fillna("__MISSING__") != cleaned_df[col].fillna("__MISSING__")
            changed_count = int(changed_mask.sum())

            if changed_count > 0:
                add_log(
                    action="Standardised text casing",
                    column=col,
                    details="Text values were standardised for consistency.",
                    rows_affected=changed_count
                )

    # -------------------------------------------------------------------------
    # Step 4: Remove exact duplicate rows early.
    # This is safe because the entire row is repeated.
    # A second duplicate removal is also done later after transformations.
    # -------------------------------------------------------------------------
    rows_before_duplicates = len(cleaned_df)
    cleaned_df = cleaned_df.drop_duplicates()
    rows_after_duplicates = len(cleaned_df)

    duplicate_rows_removed = rows_before_duplicates - rows_after_duplicates

    if duplicate_rows_removed > 0:
        add_log(
            action="Removed exact duplicate rows",
            column="All columns",
            details="Rows that were exact duplicates across all columns were removed before transformations.",
            rows_affected=duplicate_rows_removed
        )

    # -------------------------------------------------------------------------
    # Step 5: Convert date/time columns where possible.
    # Columns containing date, time, or timestamp are parsed safely.
    # -------------------------------------------------------------------------
    for col in cleaned_df.columns:
        col_lower = str(col).lower()

        if "date" in col_lower or "time" in col_lower or "timestamp" in col_lower:
            non_missing_before = cleaned_df[col].notna().sum()

            try:
                converted_dates = pd.to_datetime(
                    cleaned_df[col],
                    errors="coerce",
                    format="mixed"
                )
            except TypeError:
                converted_dates = pd.to_datetime(
                    cleaned_df[col],
                    errors="coerce"
                )

            valid_dates = converted_dates.notna().sum()
            invalid_dates = non_missing_before - valid_dates

            cleaned_df[col] = converted_dates

            if valid_dates > 0:
                add_log(
                    action="Converted text to datetime",
                    column=col,
                    details="Date/time values were converted to datetime format where possible.",
                    rows_affected=valid_dates
                )

            if invalid_dates > 0:
                add_manual_review(
                    issue="Invalid date/time values",
                    column=col,
                    details="Some date/time values could not be parsed and were set to missing.",
                    rows_affected=invalid_dates
                )

    # -------------------------------------------------------------------------
    # Step 6: Convert numeric-looking text columns.
    # This catches columns like Purchase_Value or Rating that are stored as text.
    # -------------------------------------------------------------------------
    numeric_keywords = [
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
        "units",
        "duration",
        "rating",
        "score",
        "discount",
        "margin"
    ]

    object_cols = cleaned_df.select_dtypes(include=["object"]).columns.tolist()

    for col in object_cols:
        normalized_col = normalize_col_name(col)

        name_suggests_numeric = any(
            keyword in normalized_col
            for keyword in numeric_keywords
        )

        if not name_suggests_numeric:
            continue

        original_non_missing = cleaned_df[col].dropna()

        if len(original_non_missing) == 0:
            continue

        if "rating" in normalized_col:
            converted_numeric = clean_rating_series(cleaned_df[col])
        else:
            converted_numeric = clean_numeric_series(cleaned_df[col])

        valid_numeric_count = int(converted_numeric.notna().sum())
        non_missing_count = int(cleaned_df[col].notna().sum())

        if non_missing_count > 0:
            conversion_rate = valid_numeric_count / non_missing_count
        else:
            conversion_rate = 0

        # Convert if at least 60% of non-missing values are numeric.
        if conversion_rate >= 0.60:
            invalid_count = non_missing_count - valid_numeric_count

            invalid_examples = (
                cleaned_df.loc[
                    cleaned_df[col].notna() & converted_numeric.isna(),
                    col
                ]
                .astype(str)
                .drop_duplicates()
                .head(5)
                .tolist()
            )

            cleaned_df[col] = converted_numeric

            add_log(
                action="Converted numeric-looking text to numbers",
                column=col,
                details=(
                    f"Column was converted to numeric because {round(conversion_rate * 100, 2)}% "
                    "of non-missing values were numeric-like."
                ),
                rows_affected=valid_numeric_count
            )

            if invalid_count > 0:
                add_manual_review(
                    issue="Invalid non-numeric values in numeric column",
                    column=col,
                    details=(
                        "Some values could not be converted and became missing. "
                        f"Example invalid values: {invalid_examples}"
                    ),
                    rows_affected=invalid_count
                )

    # -------------------------------------------------------------------------
    # Step 7: Handle negative values in critical business/performance columns.
    # We do not guess the correct value. We set invalid negatives to missing.
    # -------------------------------------------------------------------------
    critical_non_negative_keywords = [
        "revenue",
        "sales",
        "purchasevalue",
        "amount",
        "price",
        "cost",
        "quantity",
        "qty",
        "units",
        "unitssold",
        "duration",
        "sessionduration",
        "rating"
    ]

    for col in cleaned_df.columns:
        normalized_col = normalize_col_name(col)

        should_be_non_negative = any(
            keyword in normalized_col
            for keyword in critical_non_negative_keywords
        )

        if should_be_non_negative and pd.api.types.is_numeric_dtype(cleaned_df[col]):
            negative_mask = cleaned_df[col] < 0
            negative_count = int(negative_mask.sum())

            if negative_count > 0:
                cleaned_df.loc[negative_mask, col] = np.nan

                add_log(
                    action="Set invalid negative values to missing",
                    column=col,
                    details="Negative values were treated as invalid for this business/performance field.",
                    rows_affected=negative_count
                )

                add_manual_review(
                    issue="Negative values removed",
                    column=col,
                    details="Negative values were set to missing because they are not valid for this field.",
                    rows_affected=negative_count
                )

    # -------------------------------------------------------------------------
    # Step 8: Flag repeated entity IDs for review.
    # We do not remove them because repeated users/customers may be normal.
    # -------------------------------------------------------------------------
    entity_id_keywords = [
        "userid",
        "customerid",
        "clientid",
        "accountid",
        "memberid"
    ]

    for col in cleaned_df.columns:
        normalized_col = normalize_col_name(col)

        if normalized_col in entity_id_keywords:
            repeated_count = int(cleaned_df[col].dropna().duplicated().sum())

            if repeated_count > 0:
                add_manual_review(
                    issue="Repeated entity IDs",
                    column=col,
                    details=(
                        "Repeated user/customer IDs may be normal in event-level data, "
                        "but should not be treated as duplicate transactions automatically."
                    ),
                    rows_affected=repeated_count
                )

    # -------------------------------------------------------------------------
    # Step 9: Final duplicate removal after transformations.
    # This is important because cleaning can turn rows into identical rows.
    # Example: invalid values become missing, then previously different rows
    # may become exact duplicates.
    # -------------------------------------------------------------------------
    rows_before_final_duplicates = len(cleaned_df)
    cleaned_df = cleaned_df.drop_duplicates()
    rows_after_final_duplicates = len(cleaned_df)

    final_duplicate_rows_removed = (
        rows_before_final_duplicates - rows_after_final_duplicates
    )

    if final_duplicate_rows_removed > 0:
        add_log(
            action="Removed duplicate rows after cleaning transformations",
            column="All columns",
            details=(
                "Additional duplicate rows were removed after conversions and invalid-value handling. "
                "This catches rows that became identical after cleaning."
            ),
            rows_affected=final_duplicate_rows_removed
        )

    # -------------------------------------------------------------------------
    # Build before/after summary.
    # -------------------------------------------------------------------------
    original_missing = int(original_df.isnull().sum().sum())
    cleaned_missing = int(cleaned_df.isnull().sum().sum())

    original_duplicates = int(original_df.duplicated().sum())
    cleaned_duplicates = int(cleaned_df.duplicated().sum())

    summary = {
        "original_rows": int(len(original_df)),
        "cleaned_rows": int(len(cleaned_df)),
        "rows_removed": int(len(original_df) - len(cleaned_df)),
        "original_columns": int(original_df.shape[1]),
        "cleaned_columns": int(cleaned_df.shape[1]),
        "original_missing_values": original_missing,
        "cleaned_missing_values": cleaned_missing,
        "missing_values_change": int(cleaned_missing - original_missing),
        "original_duplicate_rows": original_duplicates,
        "cleaned_duplicate_rows": cleaned_duplicates,
        "automatic_actions_count": len(cleaning_log),
        "manual_review_items_count": len(manual_review_items)
    }

    return {
        "cleaned_df": cleaned_df,
        "cleaning_log": cleaning_log,
        "manual_review_items": manual_review_items,
        "summary": summary
    }