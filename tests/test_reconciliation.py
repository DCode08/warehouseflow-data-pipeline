
import sys
import pandas as pd
from pathlib import Path

# Add src directory to Python import path
BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(BASE_DIR / "src"))

from reconcile import reconcile_orders, extract_source_data


def test_reconciliation():

    # Extract source datasets
    wms_df, wcs_df = extract_source_data()

    # Execute reconciliation
    result = reconcile_orders(wms_df, wcs_df)

    # Calculate category counts
    counts = result["reconciliation_status"].value_counts()

    total_orders = len(result)

    matched_orders = counts.get("MATCHED", 0)

    discrepancies = total_orders - matched_orders

    match_rate = round(
        matched_orders / total_orders * 100, 2
    )

    # Test 1: Total unique orders
    assert total_orders == 1010

    # Test 2: Matched orders
    assert matched_orders == 950

    # Test 3: Total discrepancies
    assert discrepancies == 60

    # Test 4: Quantity mismatches
    assert counts.get("QUANTITY_MISMATCH", 0) == 20

    # Test 5: Status mismatches
    assert counts.get("STATUS_MISMATCH", 0) == 10

    # Test 6: Missing in WCS
    assert counts.get("MISSING_IN_WCS", 0) == 20

    # Test 7: Missing in WMS
    assert counts.get("MISSING_IN_WMS", 0) == 10

    # Test 8: Match rate
    assert round(match_rate, 2) == 94.06

    # Test 9: No duplicate order IDs
    assert result["order_id"].is_unique

    # Test 10: No missing classifications
    assert result["reconciliation_status"].notna().all()

    # Test 11: Quantity differences are correct
    quantity_errors = result[
        result["reconciliation_status"]
        == "QUANTITY_MISMATCH"
    ]

    assert (
        quantity_errors["quantity_difference"] == -5
    ).all()

    print("\n" + "=" * 50)
    print("RECONCILIATION TEST RESULTS")
    print("=" * 50)

    print("Total orders:", total_orders)
    print("Matched orders:", matched_orders)
    print("Discrepancies:", discrepancies)
    print(f"Match rate: {match_rate}%")

    print("\nAll 11 reconciliation assertions passed!")


if __name__ == "__main__":

    test_reconciliation()
