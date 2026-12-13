
import random
import pandas as pd
from pathlib import Path


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"


# Warehouse locations
warehouse_locations = [
    "INBOUND",
    "AUTOSTORE",
    "MEZZANINE",
    "OUTBOUND",
    "NON-CON"
]


# Function 1: Generate warehouse orders
def generate_orders(total_records):

    orders = []

    for i in range(1, total_records + 1):

        order = {
            "order_id": f"ORD{i:05d}",
            "sku": f"SKU{random.randint(1000, 9999)}",
            "quantity": random.randint(1, 100),
            "status": "RECEIVED",
            "location": random.choice(warehouse_locations)
        }

        orders.append(order)

    return pd.DataFrame(orders)


# Function 2: Profile the dataset
def profile_data(df):

    print("\nFirst five records:")
    print(df.head())

    print("\nTotal records:", len(df))

    print("\nDataset dimensions:")
    print(df.shape)

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nTotal ordered quantity:")
    print(df["quantity"].sum())

    print("\nRecords by warehouse location:")
    print(df["location"].value_counts())

    print("\nAverage quantity:")
    print(round(df["quantity"].mean(), 2))

    print("\nMinimum quantity:")
    print(df["quantity"].min())

    max_quantity = df["quantity"].max()

    print("\nMaximum quantity:")
    print(max_quantity)

    print("\nOrders with highest quantity:")
    print(df[df["quantity"] == max_quantity])

    # -----------------------------------
    # PANDAS FILTERING EXERCISES
    # -----------------------------------

    # Exercise 1: Filter inbound orders
    inbound_orders = df[df["location"] == "INBOUND"]

    print("\nInbound orders:")
    print(inbound_orders.head())

    # Add your remaining exercises here

    high_quantity_orders = df[df["quantity"] > 80]
    print("\nOrders with high quantity (> 80):")
    print(high_quantity_orders)

    # Count Non- Conforming orders

    non_conforming_orders = df[df["location"] == "NON-CON"]
    print("\nNon-Conforming orders:")  
    len_non_conforming = len(non_conforming_orders)
    print(len_non_conforming)


# Function 3: Save the dataset
def save_dataset(df):

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    file_path = RAW_DIR / "wms_orders.csv"

    df.to_csv(file_path, index=False)

    print("\nDataset saved successfully!")
    print("File location:", file_path)


# Main execution
if __name__ == "__main__":

    df = generate_orders(1000)

    profile_data(df)

    save_dataset(df)
