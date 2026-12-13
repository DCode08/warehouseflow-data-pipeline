
import logging
import uuid

from datetime import datetime, timezone
from sqlalchemy import text
from database import get_engine


# ==========================================
# START PIPELINE AUDIT
# ==========================================

def start_audit():

    run_id = str(uuid.uuid4())

    query = text("""
        INSERT INTO public.pipeline_audit (
            run_id,
            pipeline_name,
            started_at,
            pipeline_status
        )
        VALUES (
            :run_id,
            :pipeline_name,
            :started_at,
            'RUNNING'
        )
    """)

    engine = get_engine()

    with engine.begin() as connection:

        connection.execute(
            query,
            {
                "run_id": run_id,
                "pipeline_name": "WarehouseFlow",
                "started_at": datetime.now(timezone.utc)
            }
        )

    logging.info("Audit record created: %s", run_id)

    return run_id


# ==========================================
# COMPLETE PIPELINE AUDIT
# ==========================================

def complete_audit(run_id, metrics):

    query = text("""
        UPDATE public.pipeline_audit

        SET
            completed_at = :completed_at,
            execution_time_seconds = :execution_time,
            total_records = :total_records,
            valid_records = :valid_records,
            rejected_records = :rejected_records,
            data_quality_score = :quality_score,
            total_orders = :total_orders,
            matched_orders = :matched_orders,
            discrepancies = :discrepancies,
            match_rate = :match_rate,
            pipeline_status = 'SUCCESS'

        WHERE run_id = :run_id
    """)

    parameters = {
        "run_id": run_id,
        "completed_at": datetime.now(timezone.utc),
        "execution_time": round(metrics["execution_time"], 3),
        "total_records": int(metrics["total_records"]),
        "valid_records": int(metrics["valid_records"]),
        "rejected_records": int(metrics["rejected_records"]),
        "quality_score": round(metrics["quality_score"], 2),
        "total_orders": int(metrics["total_orders"]),
        "matched_orders": int(metrics["matched_orders"]),
        "discrepancies": int(metrics["discrepancies"]),
        "match_rate": round(metrics["match_rate"], 2)
    }

    engine = get_engine()

    with engine.begin() as connection:

        connection.execute(query, parameters)

    logging.info("Audit record updated: SUCCESS")


# ==========================================
# RECORD PIPELINE FAILURE
# ==========================================

def fail_audit(run_id, error_message, execution_time):

    query = text("""
        UPDATE public.pipeline_audit

        SET
            completed_at = :completed_at,
            execution_time_seconds = :execution_time,
            pipeline_status = 'FAILED',
            error_message = :error_message

        WHERE run_id = :run_id
    """)

    engine = get_engine()

    with engine.begin() as connection:

        connection.execute(
            query,
            {
                "run_id": run_id,
                "completed_at": datetime.now(timezone.utc),
                "execution_time": round(execution_time, 3),
                "error_message": str(error_message)
            }
        )

    logging.info("Audit record updated: FAILED")
