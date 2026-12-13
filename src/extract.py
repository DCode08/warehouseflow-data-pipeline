
import pandas as pd
import logging

from config import WMS_FILE, REQUIRED_COLUMNS


def extract_wms_data():

    logging.info("Starting WMS data extraction")

    if not WMS_FILE.exists():
        raise FileNotFoundError(
            f"Source file not found: {WMS_FILE}"
        )

    df = pd.read_csv(
        WMS_FILE,
        dtype={
            "order_id": "string",
            "sku": "string",
            "status": "string",
            "location": "string"
        }
    )

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    logging.info(
        "Extracted %s records successfully", len(df)
    )

    return df
