CREATE OR REPLACE VIEW public.vw_discrepancy_ageing AS

WITH issue_episodes AS (

    SELECT
        run_id,
        order_id,
        recorded_at,
        previous_status,
        current_status,
        lifecycle_status,

        SUM(
            CASE
                WHEN lifecycle_status = 'NEW_DISCREPANCY'
                THEN 1
                ELSE 0
            END
        ) OVER (
            PARTITION BY order_id
            ORDER BY recorded_at, run_id
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS episode_id

    FROM public.vw_discrepancy_lifecycle

),

issue_summary AS (

    SELECT
        order_id,
        episode_id,

        MIN(recorded_at) AS first_detected_at,

        MAX(recorded_at) AS last_observed_at,

        MIN(recorded_at) FILTER (
            WHERE lifecycle_status = 'RESOLVED'
        ) AS resolved_at,

        COUNT(*) FILTER (
            WHERE current_status <> 'MATCHED'
        ) AS detection_count

    FROM issue_episodes

    WHERE episode_id > 0

      AND lifecycle_status IN (
          'NEW_DISCREPANCY',
          'PERSISTENT',
          'RESOLVED'
      )

    GROUP BY
        order_id,
        episode_id

),

ageing_metrics AS (

    SELECT
        *,

        CASE
            WHEN resolved_at IS NOT NULL
            THEN 'RESOLVED'
            ELSE 'OPEN'
        END AS issue_status,

        ROUND(
            (
                EXTRACT(
                    EPOCH FROM (
                        COALESCE(resolved_at, NOW())
                        - first_detected_at
                    )
                ) / 3600
            )::NUMERIC,
            4
        ) AS age_hours

    FROM issue_summary

)

SELECT
    order_id,
    episode_id,
    first_detected_at,
    last_observed_at,
    resolved_at,
    detection_count,
    issue_status,
    age_hours,

    CASE
        WHEN issue_status = 'RESOLVED'
        THEN 'CLOSED'

        WHEN age_hours >= 24
        THEN 'CRITICAL'

        WHEN age_hours >= 12
        THEN 'HIGH'

        WHEN age_hours >= 4
        THEN 'MEDIUM'

        ELSE 'LOW'

    END AS priority

FROM ageing_metrics;