
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directories
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REJECTED_DIR = BASE_DIR / "data" / "rejected"
LOG_DIR = BASE_DIR / "logs"

# Source and output files
WMS_FILE = RAW_DIR / "wms_orders.csv"
PROCESSED_FILE = PROCESSED_DIR / "clean_orders.csv"
REJECTED_FILE = REJECTED_DIR / "rejected_orders.csv"

# Allowed warehouse locations
VALID_LOCATIONS = [
    "INBOUND",
    "AUTOSTORE",
    "MEZZANINE",
    "OUTBOUND",
    "NON-CON",
    "RETURNS"
]

# Allowed order statuses
VALID_STATUSES = [
    "RECEIVED",
    "STORED",
    "PICKED",
    "PACKED",
    "DISPATCHED",
    "DAMAGED",
    "ON_HOLD",
    "RETURNED"
]

# Required source columns
REQUIRED_COLUMNS = [
    "order_id",
    "sku",
    "quantity",
    "status",
    "location"
]

# Create directories if they do not exist
for directory in [
    RAW_DIR,
    PROCESSED_DIR,
    REJECTED_DIR,
    LOG_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)
