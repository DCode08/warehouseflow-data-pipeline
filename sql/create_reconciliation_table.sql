
CREATE TABLE IF NOT EXISTS public.order_reconciliation (

    order_id VARCHAR(30) PRIMARY KEY,

    sku_wms VARCHAR(30),
    sku_wcs VARCHAR(30),

    quantity_wms INTEGER,
    quantity_wcs INTEGER,

    status_wms VARCHAR(30),
    status_wcs VARCHAR(30),

    location_wms VARCHAR(30),
    location_wcs VARCHAR(30),

    merge_status VARCHAR(20) NOT NULL,

    quantity_difference INTEGER,

    reconciliation_status VARCHAR(40) NOT NULL,

    reconciled_at TIMESTAMPTZ NOT NULL,

    CHECK (
        reconciliation_status IN (
            'MATCHED',
            'QUANTITY_MISMATCH',
            'STATUS_MISMATCH',
            'LOCATION_MISMATCH',
            'SKU_MISMATCH',
            'MISSING_IN_WMS',
            'MISSING_IN_WCS'
        )
    )
);


CREATE INDEX IF NOT EXISTS idx_reconciliation_status
ON public.order_reconciliation(reconciliation_status);


CREATE INDEX IF NOT EXISTS idx_reconciled_at
ON public.order_reconciliation(reconciled_at);
