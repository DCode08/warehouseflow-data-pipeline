
import pandas as pd
import logging


def transform_data(df):

    logging.info("Starting data transformation")

    df = df.copy()

    # Standardise text columns
    text_columns = [
        "order_id",
        "sku",
        "status",
        "location"
    ]

    for column in text_columns:

        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .str.upper()
        )

    # Convert quantity to integer
    df["quantity"] = df["quantity"].astype("int64")

    # Categorise order quantities
    df["quantity_category"] = pd.cut(
        df["quantity"],
        bins=[0, 25, 75, float("inf")],
        labels=["LOW", "MEDIUM", "HIGH"]
    )

    # Add source system
    df["source_system"] = "WMS"

    # Add processing timestamp
    df["processed_at"] = pd.Timestamp.now(tz="UTC")

    # Sort records
    df = df.sort_values(
        by="order_id"
    ).reset_index(drop=True)

    logging.info(
        "Transformed %s records successfully", len(df)
    )

    return df
