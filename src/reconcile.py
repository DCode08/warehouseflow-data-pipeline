
import pandas as pd
import numpy as np
from pathlib import Path


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

WMS_FILE = RAW_DIR / "wms_orders.csv"
WCS_FILE = RAW_DIR / "wcs_orders.csv"

RECONCILIATION_FILE = (
    PROCESSED_DIR / "reconciliation_report.csv"
)

DISCREPANCY_FILE = (
    PROCESSED_DIR / "discrepancy_report.csv"
)


# Function 1: Extract source datasets
def extract_source_data():

    wms_df = pd.read_csv(WMS_FILE)
    wcs_df = pd.read_csv(WCS_FILE)

    print("WMS records:", len(wms_df))
    print("WCS records:", len(wcs_df))

    return wms_df, wcs_df


# Function 2: Reconcile both systems
def reconcile_orders(wms_df, wcs_df):

    # Validate required columns and values
    required_columns = [
        "order_id",
        "sku",
        "quantity",
        "status",
        "location"
    ]

    for name, df in [
        ("WMS", wms_df),
        ("WCS", wcs_df)
    ]:

        if not set(required_columns).issubset(df.columns):
            raise ValueError(
                f"{name}: Missing required columns"
            )

        if df[required_columns].isna().any().any():
            raise ValueError(
                f"{name}: Missing required values"
            )

    # FULL OUTER JOIN
    merged_df = pd.merge(
        wms_df,
        wcs_df,
        on="order_id",
        how="outer",
        suffixes=("_wms", "_wcs"),
        indicator=True,
        validate="one_to_one"
    )

    # Identify orders present in both systems
    both = merged_df["_merge"] == "both"

    # Calculate quantity difference
    merged_df["quantity_difference"] = (
        merged_df["quantity_wms"]
        - merged_df["quantity_wcs"]
    )

    # Define discrepancy conditions
    conditions = [

        merged_df["_merge"] == "left_only",

        merged_df["_merge"] == "right_only",

        both & (
            merged_df["sku_wms"]
            != merged_df["sku_wcs"]
        ),

        both & (
            merged_df["quantity_wms"]
            != merged_df["quantity_wcs"]
        ),

        both & (
            merged_df["status_wms"]
            != merged_df["status_wcs"]
        ),

        both & (
            merged_df["location_wms"]
            != merged_df["location_wcs"]
        )
    ]

    # Corresponding classifications
    classifications = [
        "MISSING_IN_WCS",
        "MISSING_IN_WMS",
        "SKU_MISMATCH",
        "QUANTITY_MISMATCH",
        "STATUS_MISMATCH",
        "LOCATION_MISMATCH"
    ]

    # Assign reconciliation status
    merged_df["reconciliation_status"] = np.select(
        conditions,
        classifications,
        default="MATCHED"
    )

    # Add reconciliation timestamp
    merged_df["reconciled_at"] = pd.Timestamp.now(
        tz="UTC"
    )

    return merged_df


# Function 3: Generate reconciliation summary
def generate_summary(reconciled_df):

    total_orders = len(reconciled_df)

    matched_orders = (
        reconciled_df["reconciliation_status"]
        == "MATCHED"
    ).sum()

    discrepancies = total_orders - matched_orders

    match_rate = (
        matched_orders / total_orders * 100
        if total_orders > 0
        else 0
    )

    print("\n" + "=" * 50)
    print("WAREHOUSEFLOW RECONCILIATION SUMMARY")
    print("=" * 50)

    print("Total unique orders:", total_orders)
    print("Matched orders:", matched_orders)
    print("Discrepancies:", discrepancies)
    print(f"Match rate: {match_rate:.2f}%")

    print("\nDiscrepancy breakdown:")

    print(
        reconciled_df[
            "reconciliation_status"
        ].value_counts()
    )


# Function 4: Save reconciliation reports
def save_reports(reconciled_df):

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    discrepancies_df = reconciled_df[
        reconciled_df["reconciliation_status"]
        != "MATCHED"
    ].copy()

    reconciled_df.to_csv(
        RECONCILIATION_FILE,
        index=False
    )

    discrepancies_df.to_csv(
        DISCREPANCY_FILE,
        index=False
    )

    print("\nReports saved successfully!")
    print("Reconciliation report:", RECONCILIATION_FILE)
    print("Discrepancy report:", DISCREPANCY_FILE)


# Main execution
def run_reconciliation():

    wms_df, wcs_df = extract_source_data()

    reconciled_df = reconcile_orders(
        wms_df,
        wcs_df
    )

    generate_summary(reconciled_df)

    save_reports(reconciled_df)

    return reconciled_df


if __name__ == "__main__":

    run_reconciliation()
