
import pandas as pd
import logging

from config import VALID_LOCATIONS, VALID_STATUSES


def validate_data(df):

    logging.info("Starting data validation")

    df = df.copy()

    # Standardise text before validation
    for column in ["order_id", "sku", "status", "location"]:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .str.upper()
        )

    # Convert quantity to numeric
    df["quantity"] = pd.to_numeric(
        df["quantity"],
        errors="coerce"
    )

    # Create a rejection reason column
    df["rejection_reason"] = ""

    # Rule 1: Missing order ID
    missing_order = (
        df["order_id"].isna() |
        df["order_id"].eq("")
    )

    df.loc[
        missing_order,
        "rejection_reason"
    ] += "Missing order ID; "

    # Rule 2: Missing SKU
    missing_sku = (
        df["sku"].isna() |
        df["sku"].eq("")
    )

    df.loc[
        missing_sku,
        "rejection_reason"
    ] += "Missing SKU; "

    # Rule 3: Invalid quantity
    invalid_quantity = (
        df["quantity"].isna() |
        (df["quantity"] <= 0) |
        (df["quantity"] % 1 != 0)
    )

    df.loc[
        invalid_quantity,
        "rejection_reason"
    ] += "Invalid quantity; "

    # Rule 4: Duplicate order IDs
    duplicate_orders = df.duplicated(
        subset=["order_id"],
        keep=False
    )

    df.loc[
        duplicate_orders,
        "rejection_reason"
    ] += "Duplicate order ID; "

    # Rule 5: Invalid warehouse location
    invalid_location = ~df["location"].isin(
        VALID_LOCATIONS
    )

    df.loc[
        invalid_location,
        "rejection_reason"
    ] += "Invalid location; "

    # Rule 6: Invalid order status
    invalid_status = ~df["status"].isin(
        VALID_STATUSES
    )

    df.loc[
        invalid_status,
        "rejection_reason"
    ] += "Invalid status; "

    # Separate valid and rejected records
    valid_df = df[
        df["rejection_reason"] == ""
    ].copy()

    rejected_df = df[
        df["rejection_reason"] != ""
    ].copy()

    valid_df = valid_df.drop(
        columns=["rejection_reason"]
    )

    logging.info("Valid records: %s", len(valid_df))
    logging.info("Rejected records: %s", len(rejected_df))

    return valid_df, rejected_df
