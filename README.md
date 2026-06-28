# Industry-Oriented Python Automation System for Business Operations

An industry-grade, robust, and highly configurable Python automation system that handles ingestion, validation, processing, report generation, and archiving of transactional and sales data.

## Features
- **Data Ingestion**: Scans and parses CSV and JSON raw files from regional branches.
- **Data Validation & Cleaning**: Validates data schemas, types, and logic (e.g., date formats, non-negative pricing, valid categories, discount ranges) to prevent bad data from corrupting reports.
- **KPI Analysis Engine**: Calculates net revenue, items sold, transaction counts, category performance, customer value, and tracks high-value transactions.
- **Premium Reporting Dashboard**: Automatically generates beautiful, responsive HTML dashboards (featuring styled cards, dark theme, and structured tables) and CSV summary files.
- **Automated Archiving & Error Routing**: Automatically moves successfully processed files to an `archive/` folder (renamed with timestamps to prevent naming collisions) and isolates corrupted files in the `error/` folder.
- **Dual-Destination Logging**: Logs all actions, warnings, and errors to both the console and a persistent log file (`automation.log`).
- **Flexible Execution Modes**: Run as an on-demand CLI process or as a continuous watchdog scheduler that monitors folder changes.

---

## Installation & Requirements

This project relies entirely on the **Python Standard Library** (no external packages required), making it extremely portable and easy to deploy in enterprise environments.

1. Clone or copy the repository to your local machine.
2. Ensure you have Python 3.6+ installed.

---

## How to Run

All operations are managed through the central `main.py` entry point and the `scheduler.py` runner.

### 1. Generate Mock Test Data
To create a set of sample files (containing valid rows, invalid rows, and a completely corrupted file) inside the `data/raw` folder, run:
```bash
python main.py --generate-mock
```

### 2. Run the Pipeline On-Demand (Single Pass)
To run a single pass of the automation pipeline to process any files currently in `data/raw`:
```bash
python main.py --run
```

### 3. Run the Folder Watchdog & Scheduler
To start a continuous scheduler that monitors the `data/raw` folder every 10 seconds and automatically processes new files as they arrive:
```bash
python scheduler.py
```
*(You can customize the scan interval by passing a number of seconds, e.g., `python scheduler.py 30`)*

---

## Project Structure
- `automation/`: Core package containing configuration, ingestion, validation, processing, reporting, and archiving modules.
- `data/`: Auto-generated directories for pipeline storage:
  - `raw/`: Folder where new transactional logs should be placed.
  - `archive/`: Storage for successfully processed data logs.
  - `error/`: Storage for files that failed to read or parse.
  - `reports/`: Target folder for the generated HTML dashboards and CSV summaries.
- `main.py`: Command Line Interface entry point.
- `scheduler.py`: Watchdog daemon for folder monitoring.
- `automation.log`: Automated event audit trail.
