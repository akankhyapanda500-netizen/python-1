import os
import argparse
from datetime import datetime
from automation.config import RAW_DIR
from automation.utils import logger
from automation.ingestion import discover_files, ingest_file
from automation.validation import validate_ingested_data
from automation.processor import process_records
from automation.reporter import generate_csv_report, generate_html_report
from automation.archiver import archive_file

def run_pipeline():
    """Executes a single run of the automation pipeline."""
    logger.info("Starting Business Operations Automation pipeline pass...")
    
    files = discover_files()
    if not files:
        logger.info("No files found in the raw data directory to process.")
        return False

    logger.info(f"Found {len(files)} files to process.")
    
    all_valid_records = []
    all_validation_errors = []
    processed_files_count = 0
    failed_files_count = 0
    
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")

    for file_path in files:
        filename = os.path.basename(file_path)
        try:
            # 1. Ingest file
            ingested_data = ingest_file(file_path)
            
            # 2. Validate data
            validation_results = validate_ingested_data(ingested_data)
            
            # Save valid records
            all_valid_records.extend(validation_results["valid"])
            
            # Save validation errors with source file context
            for err in validation_results["invalid"]:
                all_validation_errors.append({
                    "file": filename,
                    "row_index": err["row_index"],
                    "reason": err["error_reason"]
                })
            
            # 3. Archive successfully processed file
            archive_file(file_path, success=True)
            processed_files_count += 1
            
        except Exception as e:
            logger.error(f"Pipeline failed to process file {filename}: {e}")
            # Move to error folder if ingestion/processing crashed completely
            try:
                archive_file(file_path, success=False)
            except Exception as archive_err:
                logger.error(f"Failed to move crashed file to error folder: {archive_err}")
            failed_files_count += 1

    # 4. Process all gathered valid records and compile KPIs
    if all_valid_records:
        kpis = process_records(all_valid_records)
        
        # 5. Generate Reports
        csv_path = generate_csv_report(kpis, timestamp_str)
        html_path = generate_html_report(kpis, all_validation_errors, timestamp_str)
        
        logger.info("==================================================")
        logger.info("AUTOMATION PIPELINE RUN COMPLETED SUCCESSFULLY")
        logger.info(f"Files Processed: {processed_files_count}")
        logger.info(f"Files Failed: {failed_files_count}")
        logger.info(f"Total Valid Transactions Processed: {len(all_valid_records)}")
        logger.info(f"Total Validation Anomalies Skipped: {len(all_validation_errors)}")
        logger.info(f"CSV Report: {os.path.basename(csv_path)}")
        logger.info(f"HTML Dashboard: {os.path.basename(html_path)}")
        logger.info("==================================================")
        return True
    else:
        logger.warning("Pipeline finished but no valid transaction records were found to report.")
        if all_validation_errors:
            # If there are only validation errors, we can generate a blank dashboard with error section
            kpis = process_records([])
            html_path = generate_html_report(kpis, all_validation_errors, timestamp_str)
            logger.info(f"Generated validation alert dashboard: {os.path.basename(html_path)}")
        return False

def generate_mock_data():
    """Generates synthetic business data (CSV and JSON) in the raw directory for testing."""
    import csv
    import json
    
    os.makedirs(RAW_DIR, exist_ok=True)
    
    # 1. Write a valid and partially invalid CSV sales dataset
    csv_path = os.path.join(RAW_DIR, "regional_sales_north.csv")
    csv_data = [
        # Headers
        ["transaction_id", "date", "customer_id", "product_category", "quantity", "unit_price", "discount"],
        # Valid
        ["TXN10001", "2026-06-25", "CUST901", "Electronics", "2", "499.99", "0.10"],
        ["TXN10002", "2026-06-25", "CUST902", "Clothing", "5", "29.99", "0.0"],
        ["TXN10003", "2026-06-26", "CUST903", "Home & Kitchen", "1", "120.00", "0.15"],
        ["TXN10004", "2026-06-26", "CUST901", "Books", "3", "15.50", "0.05"],
        # Invalid (Invalid Category)
        ["TXN10005", "2026-06-26", "CUST904", "Groceries", "10", "5.99", "0.0"],
        # Invalid (Negative Price)
        ["TXN10006", "2026-06-26", "CUST905", "Sports", "1", "-50.00", "0.0"],
        # Invalid (Missing values)
        ["TXN10007", "2026-06-26", "", "Electronics", "1", "200.00", "0.0"]
    ]
    
    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(csv_data)
    logger.info(f"Generated mock sales CSV at: {csv_path}")

    # 2. Write a valid and partially invalid JSON sales dataset
    json_path = os.path.join(RAW_DIR, "regional_sales_south.json")
    json_data = [
        # Valid
        {
            "transaction_id": "TXN20001",
            "date": "2026-06-25",
            "customer_id": "CUST906",
            "product_category": "Sports",
            "quantity": 3,
            "unit_price": 75.00,
            "discount": 0.20
        },
        # Valid (High-value transaction)
        {
            "transaction_id": "TXN20002",
            "date": "2026-06-26",
            "customer_id": "CUST907",
            "product_category": "Electronics",
            "quantity": 1,
            "unit_price": 1200.00,
            "discount": 0.05
        },
        # Invalid (Incorrect date format)
        {
            "transaction_id": "TXN20003",
            "date": "26-06-2026",
            "customer_id": "CUST908",
            "product_category": "Books",
            "quantity": 2,
            "unit_price": 19.99,
            "discount": 0.0
        },
        # Invalid (Discount out of range)
        {
            "transaction_id": "TXN20004",
            "date": "2026-06-26",
            "customer_id": "CUST909",
            "product_category": "Clothing",
            "quantity": 1,
            "unit_price": 45.00,
            "discount": 1.5
        }
    ]
    
    with open(json_path, mode="w", encoding="utf-8") as f:
        json.dump(json_data, f, indent=4)
    logger.info(f"Generated mock sales JSON at: {json_path}")

    # 3. Write a completely corrupted file (to test error folder routing)
    corrupted_path = os.path.join(RAW_DIR, "regional_sales_west_corrupt.json")
    with open(corrupted_path, mode="w", encoding="utf-8") as f:
        f.write("{ invalid json content: [missing quotes, bad format] }")
    logger.info(f"Generated completely malformed file at: {corrupted_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Business Operations Automation System CLI")
    parser.add_argument("--run", action="store_true", help="Execute the automation pipeline")
    parser.add_argument("--generate-mock", action="store_true", help="Generate mock dataset files in raw directory for testing")
    
    args = parser.parse_args()
    
    if args.generate_mock:
        generate_mock_data()
    elif args.run:
        run_pipeline()
    else:
        parser.print_help()
