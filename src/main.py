
import logging
import time

from config import LOG_DIR
from extract import extract_wms_data
from validate import validate_data
from transform import transform_data
from load import load_data
from reconcile import run_reconciliation
from load_reconciliation import load_reconciliation_data
from history import save_reconciliation_history
from alerts import generate_alerts

from audit import (
    start_audit,
    complete_audit,
    fail_audit
)


# ==========================================
# LOGGING CONFIGURATION
# ==========================================

LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "pipeline.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)


# ==========================================
# WMS ETL PIPELINE
# ==========================================

def run_pipeline():

    start_time = time.perf_counter()

    logging.info("=" * 60)
    logging.info("WAREHOUSEFLOW ETL PIPELINE")
    logging.info("=" * 60)

    # Step 1: Extract
    logging.info("Starting data extraction")

    raw_df = extract_wms_data()

    # Step 2: Validate
    logging.info("Starting data validation")

    valid_df, rejected_df = validate_data(raw_df)

    # Step 3: Transform
    logging.info("Starting data transformation")

    processed_df = transform_data(valid_df)

    # Step 4: Load
    logging.info("Starting data loading")

    load_data(processed_df, rejected_df)

    # Calculate ETL metrics
    total_records = len(raw_df)
    valid_records = len(valid_df)
    rejected_records = len(rejected_df)

    quality_score = (
        valid_records / total_records * 100
        if total_records > 0 else 0
    )

    execution_time = time.perf_counter() - start_time

    logging.info("=" * 60)
    logging.info("ETL EXECUTION SUMMARY")
    logging.info("=" * 60)

    logging.info("Total records: %s", total_records)
    logging.info("Valid records: %s", valid_records)
    logging.info("Rejected records: %s", rejected_records)
    logging.info("Transformed records: %s", len(processed_df))
    logging.info("Data quality score: %.2f%%", quality_score)
    logging.info("ETL execution time: %.3f seconds", execution_time)

    return {
        "total_records": total_records,
        "valid_records": valid_records,
        "rejected_records": rejected_records,
        "quality_score": quality_score
    }


# ==========================================
# END-TO-END PIPELINE
# ==========================================

def run_end_to_end_pipeline():

    start_time = time.perf_counter()

    run_id = None

    logging.info("=" * 60)
    logging.info("WAREHOUSEFLOW END-TO-END PIPELINE")
    logging.info("=" * 60)

    try:

        # Create audit record
        run_id = start_audit()

        logging.info("Pipeline run ID: %s", run_id)

        # ==================================
        # STAGE 1: WMS ETL
        # ==================================

        logging.info("STAGE 1: Starting WMS ETL")

        metrics = run_pipeline()

        logging.info("STAGE 1: Completed successfully")

        # ==================================
        # STAGE 2: RECONCILIATION
        # ==================================

        logging.info("STAGE 2: Starting reconciliation")

        reconciled_df = run_reconciliation()

        logging.info("STAGE 2: Completed successfully")

        # ==================================
        # STAGE 3: POSTGRESQL LOADING
        # ==================================

        logging.info("STAGE 3: Loading reconciliation data")

        load_reconciliation_data(reconciled_df)

        logging.info("STAGE 3: Completed successfully")

        # ==================================
        # STAGE 4: HISTORICAL RECONCILIATION
        # ==================================

        logging.info("STAGE 4: Saving reconciliation history")

        historical_records = save_reconciliation_history(
            reconciled_df,
            run_id
        )

        logging.info(
            "Historical records loaded: %s",
            historical_records
        )

        logging.info("STAGE 4: Completed successfully")

        # ==================================
        # STAGE 5: DISCREPANCY ALERTS
        # ==================================

        logging.info("STAGE 5: Starting alert generation")

        new_alerts = generate_alerts()

        logging.info(
            "New discrepancy alerts: %s",
            new_alerts
        )

        logging.info("STAGE 5: Completed successfully")

        # ==================================
        # CALCULATE RECONCILIATION METRICS
        # ==================================

        total_orders = len(reconciled_df)

        matched_orders = int(
            (
                reconciled_df["reconciliation_status"]
                == "MATCHED"
            ).sum()
        )

        discrepancies = total_orders - matched_orders

        match_rate = (
            matched_orders / total_orders * 100
            if total_orders > 0 else 0
        )

        execution_time = time.perf_counter() - start_time

        metrics.update({
            "total_orders": total_orders,
            "matched_orders": matched_orders,
            "discrepancies": discrepancies,
            "match_rate": match_rate,
            "execution_time": execution_time
        })

        # ==================================
        # STAGE 6: UPDATE AUDIT RECORD
        # ==================================

        logging.info("STAGE 6: Updating pipeline audit")

        complete_audit(run_id, metrics)

        logging.info("STAGE 6: Completed successfully")

        # ==================================
        # FINAL PIPELINE SUMMARY
        # ==================================

        logging.info("=" * 60)
        logging.info("FINAL PIPELINE SUMMARY")
        logging.info("=" * 60)

        logging.info("Run ID: %s", run_id)

        logging.info(
            "Total WMS records: %s",
            metrics["total_records"]
        )

        logging.info(
            "Valid records: %s",
            metrics["valid_records"]
        )

        logging.info(
            "Rejected records: %s",
            metrics["rejected_records"]
        )

        logging.info(
            "Data quality score: %.2f%%",
            metrics["quality_score"]
        )

        logging.info("Total reconciled records: %s", total_orders)
        logging.info("Matched orders: %s", matched_orders)
        logging.info("Discrepancies: %s", discrepancies)
        logging.info("Match rate: %.2f%%", match_rate)

        logging.info(
            "Historical records loaded: %s",
            historical_records
        )

        logging.info(
            "New discrepancy alerts: %s",
            new_alerts
        )

        logging.info("-" * 60)
        logging.info("RECONCILIATION BREAKDOWN")
        logging.info("-" * 60)

        breakdown = reconciled_df[
            "reconciliation_status"
        ].value_counts()

        for status, count in breakdown.items():

            logging.info("%s: %s", status, count)

        logging.info("-" * 60)

        logging.info(
            "Total execution time: %.3f seconds",
            time.perf_counter() - start_time
        )

        logging.info("Pipeline status: SUCCESS")
        logging.info("=" * 60)

    except Exception as error:

        execution_time = time.perf_counter() - start_time

        logging.exception("Pipeline status: FAILED")

        if run_id is not None:

            try:

                fail_audit(
                    run_id,
                    str(error),
                    execution_time
                )

            except Exception:

                logging.exception(
                    "Unable to update pipeline audit"
                )

        raise


# ==========================================
# MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    run_end_to_end_pipeline()
