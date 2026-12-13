import logging

from sqlalchemy import text
from database import get_engine


def generate_alerts():

    logging.info("Starting discrepancy alert detection")

    engine = get_engine()

    query = text("""
        INSERT INTO public.discrepancy_alerts (

            order_id,
            episode_id,
            priority,
            first_detected_at,
            age_hours,
            detection_count,
            alert_message

        )

        SELECT

            order_id,
            episode_id,
            priority,
            first_detected_at,
            age_hours,
            detection_count,

            CONCAT(
                'Order ', order_id,
                ' has an unresolved discrepancy. ',
                'Priority: ', priority,
                '. Age: ', age_hours, ' hours. ',
                'Detection count: ', detection_count
            )

        FROM public.vw_discrepancy_ageing

        WHERE issue_status = 'OPEN'

        AND priority IN ('HIGH', 'CRITICAL')

        ON CONFLICT (
            order_id,
            episode_id,
            priority
        )

        DO NOTHING

        RETURNING alert_id;
    """)

    try:

        with engine.begin() as connection:

            result = connection.execute(query)

            new_alerts = len(result.fetchall())

        logging.info(
            "New discrepancy alerts generated: %s",
            new_alerts
        )

        return new_alerts

    except Exception:

        logging.exception(
            "Discrepancy alert generation failed"
        )

        raise


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(message)s"
        )
    )

    generate_alerts()