
import logging
import pandas as pd

from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert

from config import PROCESSED_FILE, REJECTED_FILE
from database import get_engine


# Function 1: Insert or update existing orders
def upsert_orders(pd_table, connection, keys, data_iter):

    records = [
        dict(zip(keys, row))
        for row in data_iter
    ]

    if not records:
        return 0

    statement = insert(pd_table.table).values(records)

    update_columns = {
        column: statement.excluded[column]
        for column in keys
        if column != "order_id"
    }

    statement = statement.on_conflict_do_update(
        index_elements=["order_id"],
        set_=update_columns
    )

    result = connection.execute(statement)

    return result.rowcount


# Function 2: Save CSV files
def save_csv(processed_df, rejected_df):

    PROCESSED_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    REJECTED_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    processed_df.to_csv(
        PROCESSED_FILE,
        index=False
    )

    rejected_df.to_csv(
        REJECTED_FILE,
        index=False
    )

    logging.info("Processed CSV saved successfully")
    logging.info("Rejected CSV saved successfully")


# Function 3: Load data into PostgreSQL
def load_to_database(processed_df, rejected_df):

    processed_df = processed_df.copy()

    # Convert timestamp to UTC datetime
    processed_df["processed_at"] = pd.to_datetime(
        processed_df["processed_at"],
        utc=True,
        errors="raise"
    )

    engine = get_engine()

    try:

        with engine.begin() as connection:

            # Load valid records
            if not processed_df.empty:

                processed_df.to_sql(
                    name="warehouse_orders",
                    con=connection,
                    schema="public",
                    if_exists="append",
                    index=False,
                    chunksize=500,
                    method=upsert_orders
                )

            logging.info(
                "Processed %s valid records in PostgreSQL",
                len(processed_df)
            )

            # Refresh rejected records
            connection.execute(
                text("DELETE FROM public.rejected_orders")
            )

            if not rejected_df.empty:

                rejected_db = rejected_df[
                    [
                        "order_id",
                        "sku",
                        "quantity",
                        "status",
                        "location",
                        "rejection_reason"
                    ]
                ].copy()

                rejected_db["quantity"] = (
                    rejected_db["quantity"].astype("string")
                )

                rejected_db.to_sql(
                    name="rejected_orders",
                    con=connection,
                    schema="public",
                    if_exists="append",
                    index=False,
                    chunksize=500
                )

            logging.info(
                "Loaded %s rejected records into PostgreSQL",
                len(rejected_df)
            )

        logging.info("Database transaction committed")

    except Exception:

        logging.exception("Database loading failed")
        raise

    finally:

        engine.dispose()


# Function 4: Main loading function
def load_data(processed_df, rejected_df):

    logging.info("Starting data loading")

    save_csv(processed_df, rejected_df)

    load_to_database(processed_df, rejected_df)

    logging.info("Data loading completed successfully")
