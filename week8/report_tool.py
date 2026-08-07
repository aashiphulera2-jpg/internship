"""
Part 4: Python + SQL Integration
CLI tool for generating summary reports from ecommerce.db.
No external libraries except sqlite3.
"""
import sqlite3
import sys
from datetime import datetime, timedelta

DB_PATH = "ecommerce.db"


def get_period_days(report_type: str) -> int:
    return {"daily": 1, "weekly": 7, "monthly": 30}[report_type]


def parse_date(s: str) -> datetime:
    return datetime.strptime(s.strip(), "%Y-%m-%d")


def fetch_summary(conn, start: str, end: str) -> dict:
    cur = conn.cursor()

    cur.execute("""
        SELECT COUNT(DISTINCT o.order_id), COUNT(DISTINCT o.customer_id),
               COALESCE(SUM(oi.quantity * oi.unit_price * (1 - oi.discount_percent / 100.0)), 0)
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.order_id
        WHERE date(o.order_date) BETWEEN ? AND ? AND oi.quantity > 0
    """, (start, end))
    total_orders, unique_customers, revenue = cur.fetchone()

    cur.execute("""
        SELECT p.product_name,
               SUM(oi.quantity * oi.unit_price * (1 - oi.discount_percent / 100.0)) AS rev
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.order_id
        JOIN products p ON p.product_id = oi.product_id
        WHERE date(o.order_date) BETWEEN ? AND ? AND oi.quantity > 0
        GROUP BY p.product_id
        ORDER BY rev DESC
        LIMIT 3
    """, (start, end))
    top_products = cur.fetchall()

    return {
        "total_orders": total_orders,
        "unique_customers": unique_customers,
        "revenue": revenue or 0,
        "top_products": top_products,
    }


def previous_period(start: str, end: str) -> tuple[str, str]:
    start_dt = parse_date(start)
    end_dt = parse_date(end)
    length = (end_dt - start_dt).days + 1
    prev_end = start_dt - timedelta(days=1)
    prev_start = prev_end - timedelta(days=length - 1)
    return prev_start.strftime("%Y-%m-%d"), prev_end.strftime("%Y-%m-%d")


def pct_change(current: float, previous: float):
    if previous == 0:
        return None
    return round((current - previous) * 100.0 / previous, 2)


def print_report(report_type: str, start: str, end: str, summary: dict, prev_summary: dict):
    print("=" * 50)
    print(f"{report_type.upper()} REPORT: {start} to {end}")
    print("=" * 50)
    print(f"Total Orders     : {summary['total_orders']}")
    print(f"Total Revenue    : {summary['revenue']:.2f}")
    print(f"Unique Customers : {summary['unique_customers']}")
    print("\nTop 3 Products:")
    if summary["top_products"]:
        for name, rev in summary["top_products"]:
            print(f"  - {name}: {rev:.2f}")
    else:
        print("  (no data)")

    print("\nComparison with Previous Period:")
    orders_change = pct_change(summary["total_orders"], prev_summary["total_orders"])
    revenue_change = pct_change(summary["revenue"], prev_summary["revenue"])
    customers_change = pct_change(summary["unique_customers"], prev_summary["unique_customers"])
    print(f"  Orders    : {fmt_change(orders_change)}")
    print(f"  Revenue   : {fmt_change(revenue_change)}")
    print(f"  Customers : {fmt_change(customers_change)}")
    print("=" * 50)


def fmt_change(value):
    if value is None:
        return "N/A (no previous period data)"
    sign = "+" if value >= 0 else ""
    return f"{sign}{value}%"


def run(report_type: str, start: str, end: str):
    conn = sqlite3.connect(DB_PATH)
    summary = fetch_summary(conn, start, end)
    prev_start, prev_end = previous_period(start, end)
    prev_summary = fetch_summary(conn, prev_start, prev_end)
    print_report(report_type, start, end, summary, prev_summary)
    conn.close()


def main():
    if len(sys.argv) == 4:
        # Non-interactive mode: report_tool.py <type> <start> <end>
        report_type, start, end = sys.argv[1], sys.argv[2], sys.argv[3]
    else:
        report_type = input("Report type (daily/weekly/monthly): ").strip().lower()
        while report_type not in ("daily", "weekly", "monthly"):
            report_type = input("Invalid. Enter daily/weekly/monthly: ").strip().lower()
        start = input("Start date (YYYY-MM-DD): ").strip()
        end = input("End date (YYYY-MM-DD): ").strip()

    try:
        parse_date(start)
        parse_date(end)
    except ValueError:
        print("Invalid date format. Use YYYY-MM-DD.")
        return

    run(report_type, start, end)


if __name__ == "__main__":
    main()
