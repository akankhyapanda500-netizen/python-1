import os
import csv
import json
from .config import RAW_DIR
from .utils import logger

def discover_files():
    """Scans the raw directory for CSV and JSON files."""
    files = []
    if not os.path.exists(RAW_DIR):
        logger.warning(f"Raw directory {RAW_DIR} does not exist.")
        return files

    for file in os.listdir(RAW_DIR):
        if file.endswith((".csv", ".json")):
            files.append(os.path.join(RAW_DIR, file))
    return sorted(files)

def read_csv(file_path):
    """Reads a CSV file and returns a list of dictionaries representing rows."""
    records = []
    try:
        with open(file_path, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Remove whitespace from keys and values
                cleaned_row = {k.strip(): v.strip() if v else "" for k, v in row.items() if k}
                records.append(cleaned_row)
        logger.info(f"Ingested {len(records)} raw records from CSV: {os.path.basename(file_path)}")
    except Exception as e:
        logger.error(f"Failed to read CSV file {file_path}: {e}")
        raise
    return records

def read_json(file_path):
    """Reads a JSON file and returns a list of dictionaries."""
    try:
        with open(file_path, mode="r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                records = [data]
            elif isinstance(data, list):
                records = data
            else:
                raise ValueError("JSON content must be an object or an array of objects.")
        
        # Standardize record format (ensure string keys/values are stripped)
        standardized = []
        for item in records:
            if isinstance(item, dict):
                cleaned = {str(k).strip(): (v.strip() if isinstance(v, str) else v) for k, v in item.items()}
                standardized.append(cleaned)
        
        logger.info(f"Ingested {len(standardized)} raw records from JSON: {os.path.basename(file_path)}")
        return standardized
    except Exception as e:
        logger.error(f"Failed to read JSON file {file_path}: {e}")
        raise

def ingest_file(file_path):
    """Ingests a single file and returns records along with source metadata."""
    filename = os.path.basename(file_path)
    if file_path.endswith(".csv"):
        records = read_csv(file_path)
        file_type = "CSV"
    elif file_path.endswith(".json"):
        records = read_json(file_path)
        file_type = "JSON"
    else:
        raise ValueError(f"Unsupported file extension for: {filename}")
    
    return {
        "filename": filename,
        "filepath": file_path,
        "type": file_type,
        "records": records
    }
