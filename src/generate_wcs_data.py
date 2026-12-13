
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

WMS_FILE = RAW_DIR / "wms_orders.csv"
WCS_FILE = RAW_DIR / "wcs_orders.csv"


def generate_wcs_data():

    # Read existing WMS records
    wms_df = pd.read_csv(WMS_FILE)

    # Create a simulated WCS dataset
    wcs_df = wms_df.copy()

    # Select 70 different records
    selected = wcs_df.sample(
        n=70,
        random_state=42
    ).index

    # Introduce 30 quantity discrepancies
    quantity_indices = selected[:30]

    wcs_df.loc[
        quantity_indices, "quantity"
    ] += 5

    # Introduce 20 status discrepancies
    status_indices = selected[30:50]

    wcs_df.loc[
        status_indices, "status"
    ] = "PICKED"

    # Remove 20 orders from WCS
    missing_indices = selected[50:70]

    wcs_df = wcs_df.drop(
        index=missing_indices
    )

    # Add 10 orders that do not exist in WMS
    extra_orders = []

    for i in range(1, 11):

        extra_orders.append({
            "order_id": f"WCS{i:05d}",
            "sku": f"SKU{9000 + i}",
            "quantity": 25,
            "status": "RECEIVED",
            "location": "AUTOSTORE"
        })

    extra_df = pd.DataFrame(extra_orders)

    wcs_df = pd.concat(
        [wcs_df, extra_df],
        ignore_index=True
    )

    # Save simulated WCS data
    wcs_df.to_csv(
        WCS_FILE,
        index=False
    )

    print("=" * 50)
    print("WCS DATA GENERATION SUMMARY")
    print("=" * 50)

    print("WMS records:", len(wms_df))
    print("WCS records:", len(wcs_df))
    print("Quantity mismatches: 30")
    print("Status mismatches: 20")
    print("Missing in WCS: 20")
    print("Missing in WMS: 10")
    print("File saved:", WCS_FILE)


if __name__ == "__main__":

    generate_wcs_data()
