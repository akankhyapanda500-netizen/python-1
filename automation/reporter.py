import os
import csv
from datetime import datetime
from .config import REPORTS_DIR
from .utils import logger

def generate_csv_report(kpis, timestamp_str):
    """Generates a CSV summary report of category performance."""
    report_path = os.path.join(REPORTS_DIR, f"category_summary_{timestamp_str}.csv")
    try:
        with open(report_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Category", "Revenue ($)", "Units Sold", "Transactions"])
            for cat in kpis.get("categories", []):
                writer.writerow([cat["category"], cat["revenue"], cat["units_sold"], cat["transactions"]])
        logger.info(f"Generated CSV category summary report: {os.path.basename(report_path)}")
        return report_path
    except Exception as e:
        logger.error(f"Failed to write CSV report: {e}")
        raise

def generate_html_report(kpis, validation_errors, timestamp_str):
    """Generates a premium, responsive HTML dashboard report."""
    report_path = os.path.join(REPORTS_DIR, f"dashboard_{timestamp_str}.html")
    
    summary = kpis.get("summary", {"total_revenue": 0.0, "total_items_sold": 0, "total_transactions": 0, "average_transaction_value": 0.0})
    categories = kpis.get("categories", [])
    daily_trends = kpis.get("daily_trends", [])
    top_customers = kpis.get("top_customers", [])
    high_value = kpis.get("high_value_transactions", [])
    
    # Render categories table rows
    cat_rows = ""
    for cat in categories:
        cat_rows += f"""
        <tr>
            <td>{cat['category']}</td>
            <td>${cat['revenue']:,.2f}</td>
            <td>{cat['units_sold']:,}</td>
            <td>{cat['transactions']:,}</td>
        </tr>
        """
        
    # Render daily trend rows
    daily_rows = ""
    for day in daily_trends:
        daily_rows += f"""
        <tr>
            <td>{day['date']}</td>
            <td>${day['revenue']:,.2f}</td>
            <td>{day['units_sold']:,}</td>
            <td>{day['transactions']:,}</td>
        </tr>
        """
        
    # Render top customers rows
    cust_rows = ""
    for cust in top_customers:
        cust_rows += f"""
        <tr>
            <td>{cust['customer_id']}</td>
            <td>${cust['revenue']:,.2f}</td>
            <td>{cust['transactions']:,}</td>
        </tr>
        """
        
    # Render validation errors warning alert if any
    error_section = ""
    if validation_errors:
        err_rows = ""
        for err in validation_errors:
            err_rows += f"""
            <tr>
                <td>{err['file']}</td>
                <td>Row {err['row_index']}</td>
                <td class="text-error">{err['reason']}</td>
            </tr>
            """
        error_section = f"""
        <div class="card card-alert" id="validation-errors-section">
            <h3 class="alert-title">⚠️ Validation Alerts (Skipped Records)</h3>
            <p>The following records contained validation errors and were skipped to protect data integrity:</p>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>File Name</th>
                            <th>Location</th>
                            <th>Validation Fault</th>
                        </tr>
                    </thead>
                    <tbody>
                        {err_rows}
                    </tbody>
                </table>
            </div>
        </div>
        """

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="Daily Business Operations Automation Report Dashboard.">
    <title>Business Operations Dashboard - {timestamp_str}</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-color: #0b0f19;
            --card-bg: #151d30;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --primary: #3b82f6;
            --primary-hover: #2563eb;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --border-color: #2e3b52;
            --shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-primary);
            padding: 2rem;
            line-height: 1.6;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}

        header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 2.5rem;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 1.5rem;
        }}

        h1 {{
            font-size: 2rem;
            font-weight: 700;
            background: linear-gradient(135deg, #60a5fa, #3b82f6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        .timestamp {{
            font-size: 0.9rem;
            color: var(--text-secondary);
            background: rgba(59, 130, 246, 0.1);
            padding: 0.4rem 0.8rem;
            border-radius: 20px;
            border: 1px solid rgba(59, 130, 246, 0.2);
        }}

        /* Grid Layout */
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }}

        .card {{
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 1.5rem;
            box-shadow: var(--shadow);
            transition: transform 0.2s, border-color 0.2s;
        }}

        .card:hover {{
            transform: translateY(-4px);
            border-color: var(--primary);
        }}

        .kpi-card .kpi-label {{
            font-size: 0.875rem;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.5rem;
        }}

        .kpi-card .kpi-value {{
            font-size: 1.8rem;
            font-weight: 700;
            color: var(--text-primary);
        }}

        .kpi-card.revenue .kpi-value {{
            color: #60a5fa;
        }}

        /* Dashboard Sections */
        .dashboard-sections {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2rem;
            margin-bottom: 2.5rem;
        }}

        @media (max-width: 900px) {{
            .dashboard-sections {{
                grid-template-columns: 1fr;
            }}
        }}

        .section-title {{
            font-size: 1.25rem;
            font-weight: 600;
            margin-bottom: 1.2rem;
            border-left: 4px solid var(--primary);
            padding-left: 0.75rem;
        }}

        /* Tables */
        .table-container {{
            width: 100%;
            overflow-x: auto;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            text-align: left;
            font-size: 0.95rem;
        }}

        th {{
            background-color: rgba(255, 255, 255, 0.02);
            color: var(--text-secondary);
            font-weight: 600;
            padding: 0.75rem 1rem;
            border-bottom: 1px solid var(--border-color);
        }}

        td {{
            padding: 0.75rem 1rem;
            border-bottom: 1px solid var(--border-color);
            color: var(--text-primary);
        }}

        tr:hover td {{
            background-color: rgba(255, 255, 255, 0.02);
        }}

        .text-error {{
            color: var(--danger);
            font-weight: 500;
        }}

        .card-alert {{
            border-color: rgba(239, 68, 68, 0.3);
            background-color: rgba(239, 68, 68, 0.05);
            grid-column: span 2;
            margin-top: 1rem;
        }}

        @media (max-width: 900px) {{
            .card-alert {{
                grid-column: span 1;
            }}
        }}

        .alert-title {{
            color: var(--danger);
            margin-bottom: 0.75rem;
            font-size: 1.1rem;
        }}
        
        .footer {{
            text-align: center;
            margin-top: 3rem;
            padding-top: 1.5rem;
            border-top: 1px solid var(--border-color);
            color: var(--text-secondary);
            font-size: 0.85rem;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1 id="main-title">Business Operations Dashboard</h1>
            <div class="timestamp" id="report-timestamp">Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</div>
        </header>

        <!-- KPI Summary Cards -->
        <div class="kpi-grid" id="kpi-summary-grid">
            <div class="card kpi-card revenue" id="kpi-revenue">
                <div class="kpi-label">Total Revenue</div>
                <div class="kpi-value">${summary['total_revenue']:,.2f}</div>
            </div>
            <div class="card kpi-card" id="kpi-transactions">
                <div class="kpi-label">Transactions</div>
                <div class="kpi-value">{summary['total_transactions']:,}</div>
            </div>
            <div class="card kpi-card" id="kpi-units">
                <div class="kpi-label">Items Sold</div>
                <div class="kpi-value">{summary['total_items_sold']:,}</div>
            </div>
            <div class="card kpi-card" id="kpi-avg-value">
                <div class="kpi-label">Avg Transaction Value</div>
                <div class="kpi-value">${summary['average_transaction_value']:,.2f}</div>
            </div>
        </div>

        <!-- Detailed Breakdown -->
        <div class="dashboard-sections">
            <!-- Category Performance -->
            <div class="card" id="category-performance-card">
                <h2 class="section-title">Category Performance</h2>
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>Category</th>
                                <th>Revenue</th>
                                <th>Units Sold</th>
                                <th>Transactions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {cat_rows if cat_rows else '<tr><td colspan="4" style="text-align:center;">No data available</td></tr>'}
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Top Customers -->
            <div class="card" id="top-customers-card">
                <h2 class="section-title">Top Customers (Revenue)</h2>
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>Customer ID</th>
                                <th>Total Revenue</th>
                                <th>Transactions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {cust_rows if cust_rows else '<tr><td colspan="3" style="text-align:center;">No data available</td></tr>'}
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Daily Trends -->
            <div class="card" style="grid-column: span 2;" id="daily-trends-card">
                <h2 class="section-title">Daily Sales Trends</h2>
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Revenue</th>
                                <th>Units Sold</th>
                                <th>Transactions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {daily_rows if daily_rows else '<tr><td colspan="4" style="text-align:center;">No data available</td></tr>'}
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Validation Errors Segment -->
            {error_section}
        </div>
        
        <div class="footer">
            Python Operations Automation System &bull; Active Monitoring &amp; Reporting Pipeline
        </div>
    </div>
</body>
</html>
"""

    try:
        with open(report_path, mode="w", encoding="utf-8") as f:
            f.write(html_content)
        logger.info(f"Generated Premium HTML Dashboard: {os.path.basename(report_path)}")
        return report_path
    except Exception as e:
        logger.error(f"Failed to write HTML dashboard report: {e}")
        raise
