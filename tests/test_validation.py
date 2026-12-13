
import sys
import pandas as pd
from pathlib import Path

# Allow imports from the src directory
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from validate import validate_data


def test_validation():

    # Create a controlled test dataset
    test_data = pd.DataFrame({

        "order_id": [
            "ORD001",
            "ORD002",
            "ORD003",
            "ORD004",
            "ORD005",
            "ORD006",
            "ORD006",
            "ORD007"
        ],

        "sku": [
            "SKU1001",
            None,
            "SKU1003",
            "SKU1004",
            "SKU1005",
            "SKU1006",
            "SKU1006",
            "SKU1007"
        ],

        "quantity": [
            25, 40, -10, 50, 30, 60, 60, 75
        ],

        "status": [
            "RECEIVED",
            "RECEIVED",
            "RECEIVED",
            "UNKNOWN",
            "RECEIVED",
            "RECEIVED",
            "RECEIVED",
            "PICKED"
        ],

        "location": [
            "INBOUND",
            "INBOUND",
            "AUTOSTORE",
            "OUTBOUND",
            "INVALID",
            "INBOUND",
            "INBOUND",
            "AUTOSTORE"
        ]
    })

    # Execute the validation engine
    valid_df, rejected_df = validate_data(test_data)

    # Display test results
    print("\nVALID RECORDS:")
    print(valid_df)

    print("\nREJECTED RECORDS:")
    print(rejected_df[
        ["order_id", "rejection_reason"]
    ])

    # Automated assertions
    assert len(valid_df) == 2, "Incorrect valid count"

    assert len(rejected_df) == 6, "Incorrect rejected count"

    assert len(valid_df) + len(rejected_df) == len(test_data), (
        "Records lost during validation"
    )

    assert set(valid_df["order_id"]) == {
        "ORD001", "ORD007"
    }, "Incorrect valid orders"

    assert rejected_df["rejection_reason"].str.contains(
        "Missing SKU"
    ).sum() == 1

    assert rejected_df["rejection_reason"].str.contains(
        "Invalid quantity"
    ).sum() == 1

    assert rejected_df["rejection_reason"].str.contains(
        "Invalid status"
    ).sum() == 1

    assert rejected_df["rejection_reason"].str.contains(
        "Invalid location"
    ).sum() == 1

    assert rejected_df["rejection_reason"].str.contains(
        "Duplicate order ID"
    ).sum() == 2

    print("\n" + "=" * 45)
    print("DATA QUALITY TEST RESULTS")
    print("=" * 45)

    print("Total test records:", len(test_data))
    print("Valid records:", len(valid_df))
    print("Rejected records:", len(rejected_df))
    print("All 9 assertions passed successfully!")


if __name__ == "__main__":

    test_validation()
