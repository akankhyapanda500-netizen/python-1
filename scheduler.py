import time
import sys
import os
from automation.utils import logger
from automation.config import RAW_DIR
from main import run_pipeline, discover_files

def run_scheduler(interval_seconds=10):
    """
    Continuous watchdog scheduler.
    Scans the raw data folder every `interval_seconds` and triggers
    the pipeline if new files are detected.
    """
    logger.info("==================================================")
    logger.info(f"Starting Folder Watchdog Scheduler...")
    logger.info(f"Monitoring folder: {RAW_DIR}")
    logger.info(f"Scan frequency: Every {interval_seconds} seconds")
    logger.info("Press Ctrl+C to stop the scheduler safely.")
    logger.info("==================================================")

    try:
        while True:
            # Check for files
            files = discover_files()
            if files:
                logger.info(f"Watchdog detected {len(files)} file(s) in the raw directory. Triggering pipeline...")
                try:
                    run_pipeline()
                except Exception as e:
                    logger.error(f"Error during scheduled pipeline run: {e}")
            else:
                # No files found, sleep and try again
                pass
            
            time.sleep(interval_seconds)
            
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user request. Exiting gracefully...")
        sys.exit(0)

if __name__ == "__main__":
    # Can configure interval via command line or default to 10 seconds
    interval = 10
    if len(sys.argv) > 1:
        try:
            interval = int(sys.argv[1])
        except ValueError:
            print("Usage: python scheduler.py [interval_seconds]")
            sys.exit(1)
            
    run_scheduler(interval)
