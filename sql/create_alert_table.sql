CREATE TABLE IF NOT EXISTS public.discrepancy_alerts (

    alert_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    order_id VARCHAR(30) NOT NULL,

    episode_id BIGINT NOT NULL,

    priority VARCHAR(20) NOT NULL,

    first_detected_at TIMESTAMPTZ NOT NULL,

    age_hours NUMERIC(12, 4) NOT NULL,

    detection_count BIGINT NOT NULL,

    alert_message TEXT NOT NULL,

    alert_status VARCHAR(20) NOT NULL
        DEFAULT 'PENDING',

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    sent_at TIMESTAMPTZ,

    error_message TEXT,

    CONSTRAINT chk_alert_priority
        CHECK (priority IN ('HIGH', 'CRITICAL')),

    CONSTRAINT chk_alert_status
        CHECK (
            alert_status IN (
                'PENDING',
                'SENT',
                'FAILED',
                'CANCELLED'
            )
        ),

    CONSTRAINT uq_discrepancy_alert
        UNIQUE (order_id, episode_id, priority)

);

CREATE INDEX IF NOT EXISTS idx_alert_status
ON public.discrepancy_alerts (alert_status);

CREATE INDEX IF NOT EXISTS idx_alert_created_at
ON public.discrepancy_alerts (created_at);