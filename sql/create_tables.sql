
CREATE TABLE IF NOT EXISTS warehouse_orders (

    order_id VARCHAR(30) PRIMARY KEY,

    sku VARCHAR(30) NOT NULL,

    quantity INTEGER NOT NULL
        CHECK (quantity > 0),

    status VARCHAR(30) NOT NULL
        CHECK (status IN (
            'RECEIVED',
            'STORED',
            'PICKED',
            'PACKED',
            'DISPATCHED',
            'DAMAGED',
            'ON_HOLD',
            'RETURNED'
        )),

    location VARCHAR(30) NOT NULL
        CHECK (location IN (
            'INBOUND',
            'AUTOSTORE',
            'MEZZANINE',
            'OUTBOUND',
            'NON-CON',
            'RETURNS'
        )),

    quantity_category VARCHAR(10) NOT NULL
        CHECK (quantity_category IN (
            'LOW', 'MEDIUM', 'HIGH'
        )),

    source_system VARCHAR(20) NOT NULL,

    processed_at TIMESTAMPTZ NOT NULL

);


CREATE TABLE IF NOT EXISTS rejected_orders (

    rejection_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    order_id TEXT,

    sku TEXT,

    quantity TEXT,

    status TEXT,

    location TEXT,

    rejection_reason TEXT NOT NULL,

    rejected_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP

);


CREATE INDEX IF NOT EXISTS idx_orders_location
ON warehouse_orders(location);

CREATE INDEX IF NOT EXISTS idx_orders_status
ON warehouse_orders(status);

CREATE INDEX IF NOT EXISTS idx_orders_sku
ON warehouse_orders(sku);
