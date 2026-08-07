"""
Part 2: Data Cleaning
clean_orders(), clean_products(), validate_emails(), check_referential_integrity()
Outputs cleaned CSVs + a text issue report.
"""
import re
import pandas as pd
from datetime import datetime

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def clean_orders(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Fix date formats (DD-MM-YYYY -> YYYY-MM-DD HH:MM:SS), handle NULL customer_ids."""
    df = df.copy()
    issues = {"wrong_date_format": 0, "missing_customer_id": 0}

    def fix_date(val):
        val = str(val).strip()
        for fmt in ("%Y-%m-%d %H:%M:%S", "%d-%m-%Y %H:%M:%S"):
            try:
                parsed = datetime.strptime(val, fmt)
                if fmt == "%d-%m-%Y %H:%M:%S":
                    issues["wrong_date_format"] += 1
                return parsed.strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue
        return pd.NaT

    df["order_date"] = df["order_date"].apply(fix_date)

    missing_mask = df["customer_id"].isna() | (df["customer_id"].astype(str).str.strip() == "")
    issues["missing_customer_id"] = int(missing_mask.sum())
    df.loc[missing_mask, "customer_id"] = pd.NA
    df["customer_id"] = df["customer_id"].astype("Int64")

    return df, issues


def clean_products(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Normalize product names: trim spaces, title case."""
    df = df.copy()
    before = df["product_name"].copy()
    df["product_name"] = df["product_name"].str.strip().str.title()
    changed = int((before != df["product_name"]).sum())
    return df, {"product_names_normalized": changed}


def validate_emails(df: pd.DataFrame) -> list:
    """Return list of customer_ids with invalid emails."""
    invalid = df.loc[~df["email"].astype(str).str.match(EMAIL_RE), "customer_id"].tolist()
    return invalid


def check_referential_integrity(orders_df: pd.DataFrame, order_items_df: pd.DataFrame) -> pd.DataFrame:
    """Find order_items that reference non-existent orders."""
    valid_order_ids = set(orders_df["order_id"])
    orphans = order_items_df[~order_items_df["order_id"].isin(valid_order_ids)]
    return orphans


def main():
    orders = pd.read_csv("orders.csv", dtype={"customer_id": "object"})
    products = pd.read_csv("products.csv")
    customers = pd.read_csv("customers.csv")
    order_items = pd.read_csv("order_items.csv")

    orders_clean, order_issues = clean_orders(orders)
    products_clean, product_issues = clean_products(products)
    invalid_emails = validate_emails(customers)
    orphan_items = check_referential_integrity(orders_clean, order_items)

    orders_clean.to_csv("orders_clean.csv", index=False)
    products_clean.to_csv("products_clean.csv", index=False)
    customers.to_csv("customers_clean.csv", index=False)  # emails flagged, not altered
    order_items_clean = order_items[~order_items["item_id"].isin(orphan_items["item_id"])]
    order_items_clean.to_csv("order_items_clean.csv", index=False)

    report_lines = [
        "DATA QUALITY ISSUE REPORT",
        "=" * 40,
        f"Orders with wrong date format (fixed): {order_issues['wrong_date_format']}",
        f"Orders with missing customer_id: {order_issues['missing_customer_id']}",
        f"Product names normalized: {product_issues['product_names_normalized']}",
        f"Customers with invalid emails: {len(invalid_emails)}",
        f"  -> customer_ids: {invalid_emails}",
        f"Order_items with non-existent order_id (removed): {len(orphan_items)}",
        f"  -> item_ids: {orphan_items['item_id'].tolist()}",
    ]
    report = "\n".join(report_lines)
    with open("data_quality_report.txt", "w") as f:
        f.write(report)
    print(report)


if __name__ == "__main__":
    main()
