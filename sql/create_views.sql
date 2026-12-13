CREATE OR REPLACE VIEW public.vw_reconciliation_summary AS

SELECT
    reconciliation_status,
    COUNT(*) AS total_orders,

    ROUND(
        COUNT(*) * 100.0 /
        NULLIF(SUM(COUNT(*)) OVER (), 0),
        2
    ) AS percentage

FROM public.order_reconciliation

GROUP BY reconciliation_status;