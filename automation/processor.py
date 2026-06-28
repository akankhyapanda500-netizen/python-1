from collections import defaultdict
from .utils import logger

def process_records(all_valid_records):
    """
    Processes all valid records across all files to compute master business KPIs.
    """
    if not all_valid_records:
        logger.info("No valid records to process.")
        return {}

    total_revenue = 0.0
    total_items_sold = 0
    total_transactions = len(all_valid_records)

    category_summary = defaultdict(lambda: {"revenue": 0.0, "units_sold": 0, "transactions": 0})
    daily_summary = defaultdict(lambda: {"revenue": 0.0, "units_sold": 0, "transactions": 0})
    customer_summary = defaultdict(lambda: {"revenue": 0.0, "transactions": 0})
    
    high_value_transactions = []

    for record in all_valid_records:
        qty = record["quantity"]
        price = record["unit_price"]
        discount = record["discount"]
        
        # Calculate revenue for this transaction
        gross_amount = qty * price
        net_revenue = gross_amount * (1.0 - discount)
        
        total_revenue += net_revenue
        total_items_sold += qty

        # Category Aggregation
        cat = record["product_category"]
        category_summary[cat]["revenue"] += net_revenue
        category_summary[cat]["units_sold"] += qty
        category_summary[cat]["transactions"] += 1

        # Daily Aggregation
        date = record["date"]
        daily_summary[date]["revenue"] += net_revenue
        daily_summary[date]["units_sold"] += qty
        daily_summary[date]["transactions"] += 1

        # Customer Aggregation
        cust_id = record["customer_id"]
        customer_summary[cust_id]["revenue"] += net_revenue
        customer_summary[cust_id]["transactions"] += 1

        # Track transactions over $1000 net revenue as high-value
        if net_revenue >= 1000.0:
            high_value_transactions.append({
                "transaction_id": record["transaction_id"],
                "customer_id": cust_id,
                "date": date,
                "category": cat,
                "revenue": round(net_revenue, 2)
            })

    # Sort daily summary by date
    sorted_daily = sorted(
        [{"date": k, **v} for k, v in daily_summary.items()],
        key=lambda x: x["date"]
    )

    # Format Category Summary
    formatted_category = []
    for cat, metrics in category_summary.items():
        formatted_category.append({
            "category": cat,
            "revenue": round(metrics["revenue"], 2),
            "units_sold": metrics["units_sold"],
            "transactions": metrics["transactions"]
        })
    formatted_category.sort(key=lambda x: x["revenue"], reverse=True)

    # Format Customer Summary (Top 5)
    top_customers = []
    for cust_id, metrics in customer_summary.items():
        top_customers.append({
            "customer_id": cust_id,
            "revenue": round(metrics["revenue"], 2),
            "transactions": metrics["transactions"]
        })
    top_customers.sort(key=lambda x: x["revenue"], reverse=True)
    top_customers = top_customers[:5]

    # Sort high value transactions by revenue desc
    high_value_transactions.sort(key=lambda x: x["revenue"], reverse=True)

    kpis = {
        "summary": {
            "total_revenue": round(total_revenue, 2),
            "total_items_sold": total_items_sold,
            "total_transactions": total_transactions,
            "average_transaction_value": round(total_revenue / total_transactions, 2) if total_transactions > 0 else 0.0
        },
        "categories": formatted_category,
        "daily_trends": sorted_daily,
        "top_customers": top_customers,
        "high_value_transactions": high_value_transactions
    }

    logger.info(
        f"Processed {total_transactions} transactions. "
        f"Total revenue calculated: ${kpis['summary']['total_revenue']:.2f}"
    )
    return kpis
