from pathlib import Path
import shutil
import pandas as pd


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

WMS_FILE = BASE_DIR / "data" / "processed" / "clean_orders.csv"

WCS_FILE = BASE_DIR / "data" / "raw" / "wcs_orders.csv"

REPORT_FILE = (
    BASE_DIR / "data" / "processed" / "reconciliation_report.csv"
)

BACKUP_FILE = WCS_FILE.with_suffix(".csv.bak")


def simulate_resolution():

    # Load existing datasets
    wms_df = pd.read_csv(WMS_FILE)
    wcs_df = pd.read_csv(WCS_FILE)
    report_df = pd.read_csv(REPORT_FILE)

    # Select 10 quantity mismatches
    quantity_ids = report_df.loc[
        report_df["reconciliation_status"] == "QUANTITY_MISMATCH",
        "order_id"
    ].head(10).tolist()

    # Select 10 status mismatches
    status_ids = report_df.loc[
        report_df["reconciliation_status"] == "STATUS_MISMATCH",
        "order_id"
    ].head(10).tolist()

    # Ensure enough discrepancies are available
    if len(quantity_ids) != 10 or len(status_ids) != 10:
        raise ValueError("Insufficient discrepancies for simulation")

    # Prevent accidental duplicate order updates
    if not wms_df["order_id"].is_unique:
        raise ValueError("Duplicate WMS order IDs")

    if not wcs_df["order_id"].is_unique:
        raise ValueError("Duplicate WCS order IDs")

    # Index datasets by order ID
    wms_df = wms_df.set_index("order_id")
    wcs_df = wcs_df.set_index("order_id")

    # Correct quantity mismatches
    for order_id in quantity_ids:

        wcs_df.loc[order_id, "quantity"] = (
            wms_df.loc[order_id, "quantity"]
        )

    # Correct status mismatches
    for order_id in status_ids:

        wcs_df.loc[order_id, "status"] = (
            wms_df.loc[order_id, "status"]
        )

    # Preserve the original WCS file
    if not BACKUP_FILE.exists():
        shutil.copy2(WCS_FILE, BACKUP_FILE)

    # Save corrected WCS data
    wcs_df.reset_index().to_csv(
        WCS_FILE,
        index=False
    )

    # Display simulation summary
    print("=" * 55)
    print("DISCREPANCY RESOLUTION SIMULATION")
    print("=" * 55)

    print(f"Quantity corrections: {len(quantity_ids)}")
    print(f"Status corrections: {len(status_ids)}")

    print(
        f"Total corrections: "
        f"{len(quantity_ids) + len(status_ids)}"
    )

    print(f"Backup saved: {BACKUP_FILE}")
    print("WCS dataset updated successfully")
    print("=" * 55)


if __name__ == "__main__":

    simulate_resolution()