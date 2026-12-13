
CREATE TABLE IF NOT EXISTS public.pipeline_audit (

    run_id UUID PRIMARY KEY,

    pipeline_name VARCHAR(100) NOT NULL,

    started_at TIMESTAMPTZ NOT NULL,

    completed_at TIMESTAMPTZ,

    execution_time_seconds NUMERIC(12,3),

    total_records INTEGER,

    valid_records INTEGER,

    rejected_records INTEGER,

    data_quality_score NUMERIC(5,2),

    total_orders INTEGER,

    matched_orders INTEGER,

    discrepancies INTEGER,

    match_rate NUMERIC(5,2),

    pipeline_status VARCHAR(20) NOT NULL
        CHECK (
            pipeline_status IN (
                'RUNNING',
                'SUCCESS',
                'FAILED'
            )
        ),

    error_message TEXT,

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);


CREATE INDEX IF NOT EXISTS idx_audit_started_at
ON public.pipeline_audit(started_at);


CREATE INDEX IF NOT EXISTS idx_audit_status
ON public.pipeline_audit(pipeline_status);
