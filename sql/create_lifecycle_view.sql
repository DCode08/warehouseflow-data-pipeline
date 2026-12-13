CREATE OR REPLACE VIEW public.vw_discrepancy_lifecycle AS

WITH order_history AS (

    SELECT
        run_id,
        order_id,
        recorded_at,

        reconciliation_status AS current_status,

        LAG(reconciliation_status) OVER (
            PARTITION BY order_id
            ORDER BY recorded_at, run_id
        ) AS previous_status

    FROM public.reconciliation_history

)

SELECT
    run_id,
    order_id,
    recorded_at,
    previous_status,
    current_status,

    CASE

        WHEN previous_status IS NULL
             AND current_status = 'MATCHED'
        THEN 'FIRST_SEEN_MATCHED'

        WHEN previous_status IS NULL
             AND current_status <> 'MATCHED'
        THEN 'NEW_DISCREPANCY'

        WHEN previous_status = 'MATCHED'
             AND current_status <> 'MATCHED'
        THEN 'NEW_DISCREPANCY'

        WHEN previous_status <> 'MATCHED'
             AND current_status = 'MATCHED'
        THEN 'RESOLVED'

        WHEN previous_status <> 'MATCHED'
             AND current_status <> 'MATCHED'
        THEN 'PERSISTENT'

        WHEN previous_status = 'MATCHED'
             AND current_status = 'MATCHED'
        THEN 'STABLE'

        ELSE 'UNKNOWN'

    END AS lifecycle_status

FROM order_history;