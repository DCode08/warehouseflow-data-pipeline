
import logging
import pandas as pd

from sqlalchemy import text
from database import get_engine


# ==========================================
# LOAD RECONCILIATION DATA INTO POSTGRESQL
# ==========================================

def load_reconciliation_data(reconciled_df):

    logging.info("Preparing reconciliation data for PostgreSQL")

    df = reconciled_df.copy()

    # Rename Pandas merge indicator
    df = df.rename(
        columns={"_merge": "merge_status"}
    )

    if "merge_status" in df.columns:

        df["merge_status"] = df["merge_status"].astype("string")

    # Prevent accidental deletion of existing data
    if df.empty:

        raise ValueError("Reconciliation dataset is empty")

    # Validate required columns
    required_columns = [
        "order_id",
        "reconciliation_status"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:

        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Check for duplicate order IDs
    if df["order_id"].duplicated().any():

        raise ValueError(
            "Duplicate order IDs found in reconciliation data"
        )

    if df["order_id"].isna().any():

        raise ValueError("Missing order IDs found")

    # Create database engine
    engine = get_engine()

    try:

        # Begin database transaction
        with engine.begin() as connection:

            # Retrieve existing PostgreSQL table columns
            result = connection.execute(
                text("""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'public'
                    AND table_name = 'order_reconciliation'
                    ORDER BY ordinal_position
                """)
            )

            table_columns = [
                row[0] for row in result
            ]

            if not table_columns:

                raise RuntimeError(
                    "Table public.order_reconciliation does not exist"
                )

            # Ensure essential columns exist in PostgreSQL
            for column in required_columns:

                if column not in table_columns:

                    raise ValueError(
                        f"Database column missing: {column}"
                    )

            # Identify matching DataFrame and database columns
            matching_columns = [
                column for column in table_columns
                if column in df.columns
            ]

            extra_columns = [
                column for column in df.columns
                if column not in table_columns
            ]

            if extra_columns:

                logging.warning(
                    "Columns not present in database: %s",
                    extra_columns
                )

            df = df[matching_columns].copy()

            # Convert missing values to SQL NULL
            df = df.astype(object).where(
                pd.notna(df),
                None
            )

            # Remove previous reconciliation snapshot
            connection.execute(
                text("""
                    DELETE FROM public.order_reconciliation
                """)
            )

            # Insert latest reconciliation records
            df.to_sql(
                name="order_reconciliation",
                con=connection,
                schema="public",
                if_exists="append",
                index=False,
                method="multi",
                chunksize=500
            )

            # Verify inserted records
            result = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM public.order_reconciliation
                """)
            )

            database_count = result.scalar_one()

            if database_count != len(df):

                raise RuntimeError(
                    "Database record count does not match "
                    "reconciliation record count"
                )

        logging.info(
            "Reconciliation records loaded: %s",
            database_count
        )

        logging.info(
            "PostgreSQL reconciliation loading completed successfully"
        )

        return database_count

    except Exception:

        logging.exception(
            "Failed to load reconciliation data into PostgreSQL"
        )

        raise

    finally:

        engine.dispose()


# ==========================================
# INDEPENDENT EXECUTION
# ==========================================

if __name__ == "__main__":

    from reconcile import run_reconciliation

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    reconciled_df = run_reconciliation()

    load_reconciliation_data(reconciled_df)
