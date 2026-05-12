# =============================================================================
# AI Business Analyst Agent
# File: src/schema_detector.py
# Purpose: Detects the business meaning of dataset columns using rule-based logic.
# =============================================================================

"""
schema_detector.py

This module helps the AI Business Analyst Agent understand different types of
business datasets.

The app originally worked best with sales-style columns such as:
- Revenue
- Region
- Product_Category
- Profit
- Order_Date

Real-world datasets may use different column names, such as:
- Purchase_Value
- Country_Code
- Device_Type
- Timestamp
- Session_Duration
- Rating
- Active_Status
- User_ID

This module uses rule-based logic to detect the likely business meaning of each
column. No paid APIs or external AI services are used.
"""

import pandas as pd


def detect_schema(df):
    """
    Detect likely business roles for columns in a DataFrame.

    Parameters:
        df (pd.DataFrame): Uploaded or cleaned dataset.

    Returns:
        dict: A schema dictionary containing detected business roles.
    """

    # -------------------------------------------------------------------------
    # Helper: normalise column names for flexible matching.
    # Example:
    # "Purchase Value", "purchase_value", and "Purchase-Value"
    # become "purchasevalue".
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
    # Helper: find the first matching column from a list of possible names.
    # -------------------------------------------------------------------------
    def find_column(possible_names):
        for name in possible_names:
            normalized_name = normalize_col_name(name)

            if normalized_name in normalized_columns:
                return normalized_columns[normalized_name]

        return None

    # -------------------------------------------------------------------------
    # Helper: find columns where the name contains one of several keywords.
    # -------------------------------------------------------------------------
    def find_column_by_keywords(keywords):
        for col in df.columns:
            normalized_col = normalize_col_name(col)

            for keyword in keywords:
                if keyword in normalized_col:
                    return col

        return None

    # -------------------------------------------------------------------------
    # Detect ID column
    # -------------------------------------------------------------------------
    id_col = find_column([
        "Order_ID",
        "Order ID",
        "Invoice_ID",
        "Invoice ID",
        "Transaction_ID",
        "Transaction ID",
        "User_ID",
        "User ID",
        "Customer_ID",
        "Customer ID",
        "Client_ID",
        "Client ID"
    ])

    if id_col is None:
        id_col = find_column_by_keywords([
            "id"
        ])

    # -------------------------------------------------------------------------
    # Detect date/time column
    # -------------------------------------------------------------------------
    date_col = find_column([
        "Order_Date",
        "Order Date",
        "Date",
        "Timestamp",
        "Created_Date",
        "Created Date",
        "Created_At",
        "Created At",
        "Event_Time",
        "Event Time"
    ])

    if date_col is None:
        date_col = find_column_by_keywords([
            "date",
            "time",
            "timestamp"
        ])

    # -------------------------------------------------------------------------
    # Detect value / revenue / purchase column
    # This is the main financial value metric.
    # -------------------------------------------------------------------------
    value_col = find_column([
        "Revenue",
        "Sales",
        "Sales_Amount",
        "Sales Amount",
        "Purchase_Value",
        "Purchase Value",
        "Order_Value",
        "Order Value",
        "Amount",
        "Transaction_Amount",
        "Transaction Amount",
        "Value"
    ])

    if value_col is None:
        value_col = find_column_by_keywords([
            "revenue",
            "sales",
            "purchase",
            "amount",
            "value"
        ])

    # -------------------------------------------------------------------------
    # Detect profit column
    # -------------------------------------------------------------------------
    profit_col = find_column([
        "Profit",
        "Margin",
        "Gross_Profit",
        "Gross Profit",
        "Net_Profit",
        "Net Profit"
    ])

    if profit_col is None:
        profit_col = find_column_by_keywords([
            "profit",
            "margin"
        ])

    # -------------------------------------------------------------------------
    # Detect location / region column
    # -------------------------------------------------------------------------
    location_col = find_column([
        "Region",
        "Country",
        "Country_Code",
        "Country Code",
        "Market",
        "Location",
        "City",
        "State"
    ])

    if location_col is None:
        location_col = find_column_by_keywords([
            "region",
            "country",
            "market",
            "location",
            "city",
            "state"
        ])

    # -------------------------------------------------------------------------
    # Detect product/category column
    # -------------------------------------------------------------------------
    category_col = find_column([
        "Product_Category",
        "Product Category",
        "Category",
        "Department",
        "Segment",
        "Customer_Segment",
        "Customer Segment"
    ])

    if category_col is None:
        category_col = find_column_by_keywords([
            "category",
            "segment",
            "department"
        ])

    # -------------------------------------------------------------------------
    # Detect product column
    # -------------------------------------------------------------------------
    product_col = find_column([
        "Product",
        "Product_Name",
        "Product Name",
        "Item",
        "Item_Name",
        "Item Name",
        "SKU"
    ])

    if product_col is None:
        product_col = find_column_by_keywords([
            "product",
            "item",
            "sku"
        ])

    # -------------------------------------------------------------------------
    # Detect device column
    # Useful for digital/session datasets.
    # -------------------------------------------------------------------------
    device_col = find_column([
        "Device_Type",
        "Device Type",
        "Device",
        "Platform",
        "Channel"
    ])

    if device_col is None:
        device_col = find_column_by_keywords([
            "device",
            "platform",
            "channel"
        ])

    # -------------------------------------------------------------------------
    # Detect status column
    # -------------------------------------------------------------------------
    status_col = find_column([
        "Active_Status",
        "Active Status",
        "Status",
        "Subscription_Status",
        "Subscription Status"
    ])

    if status_col is None:
        status_col = find_column_by_keywords([
            "status",
            "active"
        ])

    # -------------------------------------------------------------------------
    # Detect duration / engagement column
    # -------------------------------------------------------------------------
    duration_col = find_column([
        "Session_Duration",
        "Session Duration",
        "Duration",
        "Time_Spent",
        "Time Spent",
        "Engagement_Time",
        "Engagement Time"
    ])

    if duration_col is None:
        duration_col = find_column_by_keywords([
            "duration",
            "timespent",
            "engagement"
        ])

    # -------------------------------------------------------------------------
    # Detect rating / satisfaction column
    # -------------------------------------------------------------------------
    rating_col = find_column([
        "Rating",
        "Review_Score",
        "Review Score",
        "Score",
        "Satisfaction",
        "Customer_Satisfaction",
        "Customer Satisfaction"
    ])

    if rating_col is None:
        rating_col = find_column_by_keywords([
            "rating",
            "score",
            "satisfaction"
        ])

    # -------------------------------------------------------------------------
    # Detect discount column
    # -------------------------------------------------------------------------
    discount_col = find_column([
        "Discount",
        "Discount_Rate",
        "Discount Rate",
        "Discount_Percentage",
        "Discount Percentage"
    ])

    if discount_col is None:
        discount_col = find_column_by_keywords([
            "discount"
        ])

    # -------------------------------------------------------------------------
    # Detect quantity / units column
    # -------------------------------------------------------------------------
    quantity_col = find_column([
        "Units_Sold",
        "Units Sold",
        "Quantity",
        "Qty",
        "Order_Quantity",
        "Order Quantity"
    ])

    if quantity_col is None:
        quantity_col = find_column_by_keywords([
            "units",
            "quantity",
            "qty"
        ])

    # -------------------------------------------------------------------------
    # Build useful categorical columns list
    # These are text columns with a manageable number of unique values.
    # We exclude obvious ID columns because they are not useful for charts.
    # -------------------------------------------------------------------------
    categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    useful_categorical_cols = []

    for col in categorical_cols:
        normalized_col = normalize_col_name(col)

        if "id" in normalized_col:
            continue

        unique_count = df[col].nunique(dropna=True)

        # Keep only columns with enough categories to analyse but not too many.
        if 2 <= unique_count <= 50:
            useful_categorical_cols.append(col)

    # -------------------------------------------------------------------------
    # Build useful numeric columns list
    # -------------------------------------------------------------------------
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()

    useful_numeric_cols = []

    for col in numeric_cols:
        unique_count = df[col].nunique(dropna=True)

        # Exclude numeric columns with only one value.
        if unique_count > 1:
            useful_numeric_cols.append(col)

    # -------------------------------------------------------------------------
    # Guess dataset type based on detected columns.
    # -------------------------------------------------------------------------
    if value_col and product_col and category_col:
        dataset_type = "Sales / Commercial Dataset"
    elif value_col and device_col:
        dataset_type = "Digital Product / User Behaviour Dataset"
    elif duration_col and id_col:
        dataset_type = "Session / Engagement Dataset"
    elif rating_col:
        dataset_type = "Customer Feedback / Experience Dataset"
    else:
        dataset_type = "General Business Dataset"

    # -------------------------------------------------------------------------
    # Return schema result.
    # -------------------------------------------------------------------------
    schema = {
        "dataset_type": dataset_type,
        "id_col": id_col,
        "date_col": date_col,
        "value_col": value_col,
        "profit_col": profit_col,
        "location_col": location_col,
        "category_col": category_col,
        "product_col": product_col,
        "device_col": device_col,
        "status_col": status_col,
        "duration_col": duration_col,
        "rating_col": rating_col,
        "discount_col": discount_col,
        "quantity_col": quantity_col,
        "useful_categorical_cols": useful_categorical_cols,
        "useful_numeric_cols": useful_numeric_cols
    }

    return schema


def schema_summary_to_dataframe(schema):
    """
    Converts the detected schema dictionary into a DataFrame for display.

    Parameters:
        schema (dict): Output from detect_schema(df).

    Returns:
        pd.DataFrame: A clean table showing detected business roles.
    """

    rows = [
        {
            "Business Role": "Dataset Type",
            "Detected Column": schema.get("dataset_type")
        },
        {
            "Business Role": "ID Column",
            "Detected Column": schema.get("id_col")
        },
        {
            "Business Role": "Date / Time Column",
            "Detected Column": schema.get("date_col")
        },
        {
            "Business Role": "Value / Revenue Column",
            "Detected Column": schema.get("value_col")
        },
        {
            "Business Role": "Profit Column",
            "Detected Column": schema.get("profit_col")
        },
        {
            "Business Role": "Location / Region Column",
            "Detected Column": schema.get("location_col")
        },
        {
            "Business Role": "Category Column",
            "Detected Column": schema.get("category_col")
        },
        {
            "Business Role": "Product Column",
            "Detected Column": schema.get("product_col")
        },
        {
            "Business Role": "Device / Channel Column",
            "Detected Column": schema.get("device_col")
        },
        {
            "Business Role": "Status Column",
            "Detected Column": schema.get("status_col")
        },
        {
            "Business Role": "Duration / Engagement Column",
            "Detected Column": schema.get("duration_col")
        },
        {
            "Business Role": "Rating / Satisfaction Column",
            "Detected Column": schema.get("rating_col")
        },
        {
            "Business Role": "Discount Column",
            "Detected Column": schema.get("discount_col")
        },
        {
            "Business Role": "Quantity / Units Column",
            "Detected Column": schema.get("quantity_col")
        },
        {
            "Business Role": "Useful Categorical Columns",
            "Detected Column": ", ".join(schema.get("useful_categorical_cols", []))
        },
        {
            "Business Role": "Useful Numeric Columns",
            "Detected Column": ", ".join(schema.get("useful_numeric_cols", []))
        }
    ]

    summary_df = pd.DataFrame(rows)

    summary_df["Detected Column"] = summary_df["Detected Column"].fillna("Not detected")

    return summary_df