CREATE TABLE IF NOT EXISTS public.reconciliation_history (

    history_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    run_id UUID NOT NULL,

    order_id VARCHAR(30) NOT NULL,

    reconciliation_status VARCHAR(40) NOT NULL,

    recorded_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_history_run
        FOREIGN KEY (run_id)
        REFERENCES public.pipeline_audit(run_id),

    CONSTRAINT uq_history_run_order
        UNIQUE (run_id, order_id)

);


CREATE INDEX IF NOT EXISTS idx_history_order
ON public.reconciliation_history(order_id);


CREATE INDEX IF NOT EXISTS idx_history_run
ON public.reconciliation_history(run_id);


CREATE INDEX IF NOT EXISTS idx_history_status
ON public.reconciliation_history(reconciliation_status);


CREATE INDEX IF NOT EXISTS idx_history_recorded_at
ON public.reconciliation_history(recorded_at);