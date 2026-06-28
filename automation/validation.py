from datetime import datetime
from .config import REQUIRED_FIELDS, FIELD_TYPES, VALID_CATEGORIES
from .utils import logger

def validate_record(record):
    """
    Validates a single record against schema, type, and logical constraints.
    Returns (is_valid, cleaned_record_or_error_message)
    """
    # 1. Check for missing fields
    missing_fields = REQUIRED_FIELDS - set(record.keys())
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"

    cleaned = {}

    # 2. Type conversions and syntax checks
    try:
        cleaned["transaction_id"] = str(record["transaction_id"]).strip()
        if not cleaned["transaction_id"]:
            return False, "transaction_id cannot be empty"

        cleaned["customer_id"] = str(record["customer_id"]).strip()
        if not cleaned["customer_id"]:
            return False, "customer_id cannot be empty"

        # Validate Date format (YYYY-MM-DD)
        date_str = str(record["date"]).strip()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            cleaned["date"] = date_str
        except ValueError:
            return False, f"Invalid date format '{date_str}', expected YYYY-MM-DD"

        # Validate Product Category
        category = str(record["product_category"]).strip()
        if category not in VALID_CATEGORIES:
            return False, f"Invalid category '{category}'. Allowed: {', '.join(VALID_CATEGORIES)}"
        cleaned["product_category"] = category

        # Validate Quantity (must be positive integer)
        try:
            qty = int(record["quantity"])
            if qty <= 0:
                return False, f"Quantity must be greater than 0, got {qty}"
            cleaned["quantity"] = qty
        except (ValueError, TypeError):
            return False, f"Invalid quantity value '{record['quantity']}', must be integer"

        # Validate Unit Price (must be non-negative float)
        try:
            price = float(record["unit_price"])
            if price < 0:
                return False, f"Unit price must be non-negative, got {price}"
            cleaned["unit_price"] = price
        except (ValueError, TypeError):
            return False, f"Invalid unit price '{record['unit_price']}', must be numeric"

        # Validate Discount (must be between 0.0 and 1.0)
        try:
            discount = float(record["discount"])
            if not (0.0 <= discount <= 1.0):
                return False, f"Discount must be between 0.0 and 1.0, got {discount}"
            cleaned["discount"] = discount
        except (ValueError, TypeError):
            return False, f"Invalid discount '{record['discount']}', must be numeric"

    except Exception as e:
        return False, f"Unexpected validation error: {str(e)}"

    return True, cleaned

def validate_ingested_data(ingested_file_data):
    """
    Validates all records in an ingested file payload.
    Returns a dict with 'valid' records and 'invalid' records with reason details.
    """
    filename = ingested_file_data["filename"]
    records = ingested_file_data["records"]
    
    valid_records = []
    invalid_records = []

    for idx, record in enumerate(records):
        is_valid, result = validate_record(record)
        if is_valid:
            valid_records.append(result)
        else:
            invalid_records.append({
                "row_index": idx + 1,
                "record": record,
                "error_reason": result
            })
            
    if invalid_records:
        logger.warning(
            f"File '{filename}' validation summary: {len(valid_records)} valid, "
            f"{len(invalid_records)} invalid rows."
        )
    else:
        logger.info(f"File '{filename}' passed validation successfully with {len(valid_records)} records.")

    return {
        "filename": filename,
        "filepath": ingested_file_data["filepath"],
        "valid": valid_records,
        "invalid": invalid_records
    }
