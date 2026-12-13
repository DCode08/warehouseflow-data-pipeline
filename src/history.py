
import logging
import pandas as pd

from sqlalchemy import text
from database import get_engine


def save_reconciliation_history(reconciled_df, run_id):
    """
    Store a historical snapshot of reconciliation results
    for a specific pipeline execution.
    """

    logging.info("Starting reconciliation history loading")

    required_columns = [
        "order_id",
        "reconciliation_status"
    ]

    # Validate required columns
    missing_columns = [
        column for column in required_columns
        if column not in reconciled_df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing history columns: {missing_columns}"
        )

    # Prepare historical dataset
    history_df = reconciled_df[required_columns].copy()

    if history_df[required_columns].isna().any().any():
        raise ValueError("History contains missing values")

    if history_df["order_id"].duplicated().any():
        raise ValueError("History contains duplicate order IDs")

    history_df["run_id"] = str(run_id)

    history_df["recorded_at"] = pd.Timestamp.now(tz="UTC")

    # Arrange columns
    history_df = history_df[
        [
            "run_id",
            "order_id",
            "reconciliation_status",
            "recorded_at"
        ]
    ]

    engine = get_engine()

    try:

        with engine.begin() as connection:

            # Insert historical records
            history_df.to_sql(
                name="reconciliation_history",
                con=connection,
                schema="public",
                if_exists="append",
                index=False,
                chunksize=500,
                method="multi"
            )

            # Verify inserted records
            record_count = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM public.reconciliation_history
                    WHERE run_id = CAST(:run_id AS UUID)
                """),
                {"run_id": str(run_id)}
            ).scalar_one()

            if record_count != len(history_df):
                raise RuntimeError(
                    "Historical record count mismatch"
                )

        logging.info(
            "Historical records saved: %s",
            record_count
        )

        logging.info(
            "History associated with run ID: %s",
            run_id
        )

        return record_count

    except Exception:

        logging.exception(
            "Reconciliation history loading failed"
        )

        raise

    finally:

        engine.dispose()
