import os

# Base Directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

RAW_DIR = os.path.join(DATA_DIR, "raw")
ARCHIVE_DIR = os.path.join(DATA_DIR, "archive")
ERROR_DIR = os.path.join(DATA_DIR, "error")
REPORTS_DIR = os.path.join(DATA_DIR, "reports")

# Log Configuration
LOG_FILE = os.path.join(BASE_DIR, "automation.log")

# Validation Rules
VALID_CATEGORIES = {"Electronics", "Clothing", "Home & Kitchen", "Books", "Sports"}
REQUIRED_FIELDS = {"transaction_id", "date", "customer_id", "product_category", "quantity", "unit_price", "discount"}

# Schema Types
FIELD_TYPES = {
    "transaction_id": str,
    "date": str,
    "customer_id": str,
    "product_category": str,
    "quantity": int,
    "unit_price": float,
    "discount": float
}

def init_directories():
    """Ensure all required data directories exist."""
    for directory in [RAW_DIR, ARCHIVE_DIR, ERROR_DIR, REPORTS_DIR]:
        os.makedirs(directory, exist_ok=True)
